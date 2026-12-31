#!/usr/bin/env python3
"""Schedule an OWNER-APPROVED post in Postiz (self-hosted, decision D-20). The only sender of posts; Python, never an agent.

  python3 postiz_publish.py --account A channels                        Postiz channels: id, platform, name
  python3 postiz_publish.py --account A channels --save instagram=<id>  store the channel id in accounts/A/postiz.json
  python3 postiz_publish.py --account A send --file <post.md> [--platform <id>] [--niche <pack id>] [--dry-run]
  python3 postiz_publish.py --account A reconcile [--offline FROM/TO]   ask Postiz what happened to our posts (JSON lines);
                                                                         posts missed while the PC was off are taken back (D-24)
  python3 postiz_publish.py --account A cancel                          OWNER ONLY (PAUSE): delete our future posts in Postiz
  python3 postiz_publish.py --account A withdraw                        delete versions the owner said no to / edited (board/postiz_withdraw.csv)
  python3 postiz_publish.py --account A health                          one API call: is Postiz up and is the key good (exit 0/1/3)

Keys: POSTIZ_API_URL (e.g. http://localhost:4007/api/public/v1) and POSTIZ_API_KEY live only in accounts/A/.env
(01_Main_Manager/setup/set_secret.py); never printed. Postiz public API (docs.postiz.com/public-api): header
`Authorization: <key>` (no "Bearer"), POST /upload (multipart "file"), POST /posts, GET /posts, GET /integrations,
GET /find-slot/{id}, DELETE /posts/{id}. Create-post calls are rate limited per hour (API_LIMIT on the Postiz server).

Safety (constitution C1, C2; D-14, D-16, D-20, D-21):
- refused inside an agent run (SMM_AGENT_RUN / HIVE_AGENT_RUN): agents never get Postiz access;
- smm.publisher.prepare must say READY: checker pass, a valid owner yes for this exact file version (full sha256),
  media in the edited inbox unchanged since the yes, media spec check, slot not passed;
- refused while board/PAUSE exists (every entry point: prepare checks it);
- board/postiz_log.csv: a version already in Postiz is never sent twice. Our idempotency key is (channel id, our slot):
  the slot is written to the log BEFORE the create call and we never give one slot of a channel to two posts. A send that
  stopped mid-call is looked up in Postiz by that key (and the caption, HTML removed) at the next tick: found = recorded,
  never sent again; nothing at our slot = Postiz did not make it, so it is sent again (counted in the retry cap);
- media: regular files of an allowed type inside the edited inbox (no symlinks), strict spec check, and the bytes uploaded
  must still have the sha256 of the owner's yes; for Instagram the uploaded media URL must be public (not localhost);
- media files are uploaded once (board/postiz_media.csv, by file sha256) and reused on a retry;
- --dry-run runs every check and prints the request it would send: no network, nothing written.
Exit 0 = done (last line is JSON); 2 = refused (never retried); 3 = NEED (setup missing); 1 = Postiz error (retried next tick);
4 = this post failed for another reason (a crash, a bad file): a JSON {"status": "error"} line; retried, counted per post.
Instagram settings sent: only the documented __type, post_type and collaborators. The undocumented made_with_ai and
image thumbnailTimestamp go only with POSTIZ_IG_EXTRA_SETTINGS=1 in accounts/A/.env (verify on install against your Postiz
version's InstagramDto, then turn it on). A platform with a platform.json `postiz_settings` hook builds its own settings
(YouTube: title, type, selfDeclaredMadeForKids, thumbnail, tags; the post text is the description). --platform defaults to
the active platform (SMM_PLATFORM).
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))       # 02_Common_Teams/engine
from smm_core import platforms  # noqa: E402

TEAM = platforms.active().folder
from smm_core import approval, checker, fileio, journal, lost_answer, profile, publisher  # noqa: E402  (the one ledger, the one set of guards)

LOG_FIELDS = ["time", "file", "sha256", "platform", "channel", "postiz_post_id", "scheduled_at", "mode", "note"]
MEDIA_FIELDS = ["time", "name", "media_sha256", "postiz_id", "path"]
PULL_PLATFORMS = {"instagram", "tiktok", "threads"}     # fallback when a platform.json has no postiz.pull_media


def _postiz_cfg(platform: str) -> dict:
    """The team's platform.json "postiz" block (provider, pull_media), or {} for a platform with no team folder."""
    try:
        pf = platforms.discover().get(platform)
    except (OSError, ValueError):
        return {}
    return dict((pf.raw.get("postiz") or {}) if pf else {})


def provider(platform: str) -> str:
    """The Postiz provider identifier of a platform (platform.json postiz.provider; default: the platform id)."""
    return str(_postiz_cfg(platform).get("provider") or platform)


def pulls_media(platform: str) -> bool:
    """True when the platform downloads the media from Postiz's URL itself (so it must be public): platform.json
    postiz.pull_media (Instagram), else the fallback list."""
    v = _postiz_cfg(platform).get("pull_media")
    return bool(v) if v is not None else platform in PULL_PLATFORMS


class Refused(Exception):
    pass


class PostizError(Exception):
    def __init__(self, msg: str, code: int = 0):
        super().__init__(msg)
        self.code = code


# ---------- files ----------

def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or os.environ.get("HIVE_ROOT") or TEAM.parent)     # the repo root, from any folder


def env(root: Path, acct: str) -> dict:
    return fileio.read_env(root / "accounts" / acct / ".env")


def board(root: Path, acct: str, platform: str | None = None) -> Path:
    pf = platforms.discover().get(platform or platforms.active_id())
    return root / "accounts" / acct / (pf.data_dir if pf else (platform or platforms.active_id())) / "board"


def read_csv(p: Path) -> list[dict]:
    return fileio.read_rows(p)


def append_csv(p: Path, fields: list[str], row: dict) -> None:
    """Durable append; signed in the owner journal (the owner's withdraw/cancel can run while an AI job runs)."""
    fileio.append_row(p, fields, row)
    parts = Path(p).resolve().parts
    if "accounts" in parts:
        i = len(parts) - 1 - parts[::-1].index("accounts")
        if i + 1 < len(parts):
            journal.note(Path(*parts[: i + 2]), p)


def _taken_back(root: Path, acct: str, platform: str, sha: str, why: str) -> None:
    """The system itself took a post back from Postiz (D-24 missed slot, pause/cancel): its earlier create is undone, so
    the attempt ledger opens again for one new create while the yes is valid (V3 R5)."""
    lost_answer.record(board(root, acct, platform).parent, lost_answer.post_key(sha), "postiz", "taken_back", why)


def latest_by_sha(rows: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rows:
        if r.get("sha256"):
            out[r["sha256"]] = r
    return out


def cfg_path(root: Path, acct: str) -> Path:
    return root / "accounts" / acct / "postiz.json"


def channel(root: Path, acct: str, platform: str, key: str | None = None) -> tuple[str, str]:
    """(channel id, settings __type) for a platform from accounts/<a>/postiz.json. key: the channel key of one post when
    the platform has several Postiz providers (D-37, LinkedIn: 'linkedin' for the host, 'linkedin-page' for the Page;
    the postiz_settings hook channel_key(prep)); no fallback to another author's channel, ever."""
    k = key or platform
    c = (publisher.postiz_cfg(root / "accounts" / acct / platform).get("channels") or {}).get(k)
    if isinstance(c, dict):
        return str(c.get("id", "")), str(c.get("identifier") or (k if key else provider(platform)))
    return (str(c) if c else ""), (k if key else provider(platform))


def channel_key(platform: str, prep: dict) -> str | None:
    """The post's own channel key from the platform's postiz_settings hook (channel_key(prep)), or None (one channel)."""
    pf = platforms.discover().get(platform)
    if pf and pf.hooks.get("postiz_settings"):
        fn = getattr(platforms._import(pf, pf.hooks["postiz_settings"]), "channel_key", None)
        if fn is not None:
            return str(fn(prep) or "") or None
    return None


NOW: datetime | None = None                     # --now (the runner's clock; tests)


def now_utc() -> datetime:
    return (NOW or fileio.utcnow()).astimezone(timezone.utc)


def stamp() -> str:
    return (NOW or fileio.utcnow()).astimezone(publisher.TZ).isoformat(timespec="minutes")     # --now (runner clock)


def utc_z(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


# ---------- HTTP ----------

class _Multipart(io.RawIOBase):
    """head + file bytes + tail, read in chunks (big reels are not loaded into memory). close() closes the file even
    when the upload stops halfway."""
    def __init__(self, head: bytes, path: Path, tail: bytes):
        self.parts = [io.BytesIO(head), open(path, "rb"), io.BytesIO(tail)]
        self.size = len(head) + path.stat().st_size + len(tail)

    def close(self) -> None:
        for p in self.parts:
            try:
                p.close()
            except OSError:
                pass
        self.parts = []
        super().close()

    def __len__(self) -> int:
        return self.size

    def readable(self) -> bool:
        return True

    def read(self, n: int = -1) -> bytes:
        out = b""
        while self.parts and (n < 0 or len(out) < n):
            chunk = self.parts[0].read(-1 if n < 0 else n - len(out))
            if not chunk:
                self.parts.pop(0).close()
                continue
            out += chunk
        return out


def norm_text(v: str) -> str:
    """Caption as Postiz may store it (HTML paragraphs, entities): tags removed, unescaped, whitespace collapsed."""
    v = re.sub(r"<br\s*/?>|</p>", "\n", v or "", flags=re.I)
    v = html.unescape(re.sub(r"<[^>]+>", "", v))
    return re.sub(r"\s+", " ", v).strip()


def same_minute(a: str, b: str) -> bool:
    x, y = fileio.parse_time(a, timezone.utc), fileio.parse_time(b, timezone.utc)
    return bool(x and y) and abs((x - y).total_seconds()) < 60


def content_key(text: str) -> str:
    import hashlib
    return hashlib.sha256(norm_text(text or "").encode("utf-8")).hexdigest()[:24]


def our_post(p: dict, cid: str, slot: str, caption: str | None) -> bool:
    """Idempotency key: same channel and our slot (we never give one slot to two posts); the caption must not differ."""
    if (p.get("integration") or {}).get("id") != cid or not same_minute(p.get("publishDate", ""), slot):
        return False
    return caption is None or not p.get("content") or norm_text(p["content"]) == norm_text(caption)


class Client:
    def __init__(self, base: str, key: str, timeout: int = 120):
        self.base, self.key, self.timeout = base.rstrip("/"), key, timeout

    def _req(self, method: str, path: str, body=None, ctype: str = "application/json", query: dict | None = None, length: int | None = None):
        url = self.base + path + ("?" + urllib.parse.urlencode(query) if query else "")
        stop = fileio.net_refused(url, NOW)          # round 8: a time override never reaches a real Postiz
        if stop:
            raise PostizError(stop)
        req = urllib.request.Request(url, data=body, method=method, headers={"Authorization": self.key, "Accept": "application/json"})
        if body is not None:
            req.add_header("Content-Type", ctype)
            if length is not None:
                req.add_header("Content-Length", str(length))
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read()
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = json.loads(e.read() or b"{}").get("message", "")
            except Exception:
                pass
            hint = {401: "API key wrong or missing", 403: "key does not own this channel", 404: "not found (URL or id)",
                    413: "file too large for Postiz", 429: "Postiz hourly limit reached (API_LIMIT); retried next tick"}.get(e.code, "")
            raise PostizError(f"Postiz HTTP {e.code}" + (f": {hint}" if hint else "") + (f" ({str(detail)[:120]})" if detail else ""), e.code) from None
        except urllib.error.URLError as e:
            raise PostizError(f"Postiz not reachable at {self.base} ({e.reason.__class__.__name__ if hasattr(e, 'reason') else 'URLError'}); "
                              "is the stack up? python3 -m smm.postiz_stack status") from None
        except (TimeoutError, OSError) as e:
            raise PostizError(f"Postiz call failed: network timed out ({e.__class__.__name__})") from None
        finally:
            if body is not None and hasattr(body, "close"):
                body.close()
        try:
            return json.loads(raw or b"null")
        except json.JSONDecodeError:
            raise PostizError("Postiz answered with something that is not JSON (wrong POSTIZ_API_URL? it ends in /api/public/v1)") from None

    def integrations(self) -> list[dict]:
        r = self._req("GET", "/integrations")
        return r if isinstance(r, list) else (r or {}).get("integrations", [])

    def find_slot(self, cid: str) -> datetime:
        r = self._req("GET", f"/find-slot/{urllib.parse.quote(cid)}")
        if isinstance(r, list):
            r = r[0] if r and isinstance(r[0], dict) else {}
        d = fileio.parse_time((r or {}).get("date", "") if isinstance(r, dict) else "", timezone.utc)
        if d is None:
            raise PostizError("Postiz find-slot gave no date")
        return d

    def upload(self, path: Path) -> dict:
        boundary = "----smm" + uuid.uuid4().hex
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        safe = re.sub(r'[^A-Za-z0-9._-]', "_", path.name)[:120] or "media"          # never a quote or CR/LF in the header
        head = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{safe}\"\r\n"
                f"Content-Type: {ctype}\r\n\r\n").encode()
        tail = f"\r\n--{boundary}--\r\n".encode()
        body = _Multipart(head, path, tail)                      # streamed from disk, never read into memory whole
        r = self._req("POST", "/upload", body, ctype=f"multipart/form-data; boundary={boundary}", length=len(body))
        if not isinstance(r, dict) or not r.get("id") or not r.get("path"):
            raise PostizError("Postiz upload gave no id/path")
        return r

    def create(self, payload: dict) -> list[dict]:
        r = self._req("POST", "/posts", json.dumps(payload).encode())
        if not isinstance(r, list) or not r or not r[0].get("postId"):
            raise PostizError("Postiz create-post gave no postId")
        return r

    def posts(self, start: datetime, end: datetime) -> list[dict]:
        r = self._req("GET", "/posts", query={"startDate": utc_z(start), "endDate": utc_z(end)})
        return (r or {}).get("posts", []) if isinstance(r, dict) else (r or [])

    def delete(self, pid: str) -> None:
        try:
            self._req("DELETE", f"/posts/{urllib.parse.quote(pid)}")
        except PostizError as e:
            if e.code != 404:                   # 404 = already deleted
                raise


def client(root: Path, acct: str) -> Client:
    e = env(root, acct)
    base, key = e.get("POSTIZ_API_URL", ""), e.get("POSTIZ_API_KEY", "")
    if not base or not key:
        print("NEED POSTIZ: POSTIZ_API_URL and POSTIZ_API_KEY are not set (python3 install.py "
              f"{acct} or cd {TEAM.name} && python3 -m smm.setup_tools --account {acct}; the key is made in Postiz: Settings > Public API)")
        sys.exit(3)
    host = urllib.parse.urlparse(base).hostname or ""
    if not (base.startswith("https://") or host in ("localhost", "127.0.0.1", "::1")):
        print("NEED POSTIZ_HTTPS: POSTIZ_API_URL must be https:// (or http://localhost); the key is never sent in clear text")
        sys.exit(3)
    return Client(base, key)


# ---------- send ----------

def build_payload(prep: dict, cid: str, ptype: str, media: list[dict], when: datetime, platform: str) -> dict:
    pf = platforms.discover().get(platform)
    if pf and pf.hooks.get("postiz_settings"):               # the platform's own Postiz settings (YouTube: title, type, tags, thumbnail)
        ps = platforms._import(pf, pf.hooks["postiz_settings"])
        settings, images = ps.settings(prep, media)
        settings["__type"] = ptype or settings.get("__type", platform)
        values = [{"content": ps.caption(prep), "image": images}]
        if hasattr(ps, "thread"):                            # D-37: e.g. LinkedIn's one first comment by the same author
            values += [{"content": str(t), "image": []} for t in (ps.thread(prep) or []) if str(t).strip()]
        return {"type": "schedule", "date": utc_z(when), "shortLink": False, "tags": [],
                "posts": [{"integration": {"id": cid}, "value": values, "settings": settings}]}
    alt = prep.get("alt_text", "")[:1000]
    images = [{"id": m["id"], "path": m["path"], **({"alt": alt} if alt and prep["media_kind"] == "images" else {})} for m in media]
    if images and prep["media_kind"] == "video" and prep.get("cover_frame_ms") is not None:
        images[0]["thumbnailTimestamp"] = prep["cover_frame_ms"]
    extra = os.environ.get("POSTIZ_IG_EXTRA_SETTINGS") == "1" or prep.get("extra_settings")
    if not extra:
        for im in images:
            im.pop("thumbnailTimestamp", None)
    settings: dict = {"__type": ptype}
    if platform == "instagram":
        settings.update(post_type="post", collaborators=[])          # the documented InstagramDto fields
        if extra:
            settings["made_with_ai"] = bool(prep.get("ai_media"))
    return {"type": "schedule", "date": utc_z(when), "shortLink": False, "tags": [],
            "posts": [{"integration": {"id": cid}, "value": [{"content": prep["caption"], "image": images}], "settings": settings}]}


def file_sha(f: Path) -> str:
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def upload_media(cl: Client, mlog: Path, files: list[Path], approved: str = "") -> list[dict]:
    """Upload each file once. approved: the yes's media sha256 ("name:sha;..."): the bytes must still match it."""
    want = dict(x.split(":", 1) for x in approved.split(";") if ":" in x)
    have = {r["media_sha256"]: r for r in read_csv(mlog) if r.get("postiz_id")}
    out = []
    for f in files:
        sha = file_sha(f)
        if want and want.get(f.name) != sha:
            raise Refused(f"media {f.name} changed after the owner's yes (sha256 differs): needs a new yes")
        if sha in have:
            out.append({"id": have[sha]["postiz_id"], "path": have[sha]["path"]})
            continue
        r = cl.upload(f)
        append_csv(mlog, MEDIA_FIELDS, {"time": stamp(), "name": f.name, "media_sha256": sha, "postiz_id": r["id"], "path": r["path"]})
        out.append({"id": r["id"], "path": r["path"]})
    return out


def find_in_postiz(cl: Client, cid: str, caption: str | None, slot: str) -> dict | None:
    """Our post already in Postiz, by our idempotency key (channel + our slot; caption compared without HTML)."""
    t = fileio.parse_time(slot)
    if t is None:
        return None
    return next((p for p in cl.posts(t - timedelta(hours=1), t + timedelta(hours=1)) if our_post(p, cid, slot, caption)), None)


def _known_media(mlog: Path, files: list[Path]) -> set[str]:
    """Postiz paths of media we uploaded before (board/postiz_media.csv, by file sha256); empty when that log is lost."""
    have = {r["media_sha256"]: r.get("path", "") for r in read_csv(mlog) if r.get("postiz_id")}
    out = set()
    for f in files:
        try:
            sha = file_sha(f)
        except OSError:
            continue
        if have.get(sha):
            out.add(have[sha])
    return out


def find_by_caption(cl: Client, cid: str, caption: str | None, media: set[str] | None = None,
                    others: set[str] | None = None, has_media: bool = False) -> dict | None:
    """H2: our post already in Postiz at ANY slot (a lost log row, a session that stopped before its push, a restored
    backup): same channel and the same caption (HTML removed), not deleted, from 2 days back to the look-ahead. One GET."""
    if not caption or not norm_text(caption):
        return None
    if has_media and not media:
        return None                                      # round 3 B R3-M1: this version never uploaded its media, so no
    t = now_utc()                                        # post in Postiz can be ours, whatever its caption
    want = norm_text(caption)
    for p in cl.posts(t - timedelta(days=2), t + timedelta(days=publisher.LOOKAHEAD_DAYS + 2)):
        if p.get("id") in (others or set()):
            continue                                         # our log gives this Postiz post to another version
        if (p.get("integration") or {}).get("id") == cid and not p.get("deletedAt") and norm_text(p.get("content", "")) == want:
            imgs = {i.get("path", "") for v in ((p.get("request") or {}).get("posts") or [{}])[:1] for i in (v.get("value") or [{}])[0].get("image", [])} \
                | {i.get("path", "") for i in (p.get("image") or []) if isinstance(i, dict)}
            if media and imgs and not (media & imgs):
                continue                                     # same caption, other media: another post
            return p
    return None


def send(root: Path, acct: str, rel: str, platform: str, niche: str | None, dry: bool, now: datetime | None = None) -> int:
    """One post. Any unexpected error (a Drive file gone offline, a bad answer) is THIS post's failure: a JSON status
    line and exit 4, so the runner counts it against this post and goes on with the others."""
    try:
        return _send(root, acct, rel, platform, niche, dry, now)
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps({"status": "error", "file": rel, "error": f"{type(e).__name__}: {str(e)[:150]}"}))
        return 4


def _send(root: Path, acct: str, rel: str, platform: str, niche: str | None, dry: bool, now: datetime | None = None) -> int:
    if os.environ.get("POSTIZ_IG_EXTRA_SETTINGS") is None and env(root, acct).get("POSTIZ_IG_EXTRA_SETTINGS") == "1":
        os.environ["POSTIZ_IG_EXTRA_SETTINGS"] = "1"
    ig = board(root, acct, platform).parent              # the platform's data folder (data_dir, R6-5)
    post = root / rel
    if not post.is_file():
        print(f"REFUSED: no file {rel}")
        return 2
    try:
        post.resolve().relative_to(ig.resolve())
    except ValueError:
        print(f"REFUSED: {rel} is not inside accounts/{acct}/{platform}")
        return 2
    sha = approval.file_hash(post)
    log = board(root, acct, platform) / "postiz_log.csv"
    last = latest_by_sha(read_csv(log)).get(sha)
    if last and last.get("mode") == "lost":
        print(json.dumps({"status": "lost", "note": "an earlier create got no answer and could not be confirmed: held for the owner "
                                                   "(PQ-send question: posted, resend or drop); never sent again by itself"}))
        return 1
    if last and last.get("mode") in ("queue", "published", "error"):
        print(json.dumps({"status": "already", "post_id": last.get("postiz_post_id", ""), "scheduled_at": last.get("scheduled_at", ""),
                          "note": "this exact version is already in Postiz (board/postiz_log.csv): never sent twice"}))
        return 0
    prep = publisher.prepare(ig, post, niche, now or NOW, check_sent=False, strict_media=not dry)
    if not prep.ok:
        print(f"REFUSED: {prep.reason}")
        return 3 if prep.reason.startswith("NEED") else 2
    p = prep.payload
    ckey = channel_key(platform, p)
    cid, ptype = channel(root, acct, platform, ckey)
    if not cid and not dry:
        print(f"NEED POSTIZ_CHANNEL: no {ckey or platform} channel id in accounts/{acct}/postiz.json "
              f"(python3 {TEAM.name}/tools/postiz_publish.py --account {acct} channels, then --save {ckey or platform}=<id>)")
        return 3
    files = [Path(f) for f in p["media_files"]]
    if dry:
        when = p["scheduled_at"] or "(Postiz find-slot)"
        fake = [{"id": f"<upload {f.name}>", "path": f"<postiz path of {f.name}>"} for f in files]
        body = build_payload(p, cid or "<channel id>", ptype, fake, fileio.parse_time(p["scheduled_at"]) if p["scheduled_at"] else now_utc(), platform)
        if not p["scheduled_at"]:
            body["date"] = when
        print("DRY RUN: would upload " + ", ".join(f.name for f in files) + " and POST /posts:")
        print(json.dumps(body, ensure_ascii=False)[:1500])
        print(json.dumps({"status": "dry-run", "scheduled_at": p["scheduled_at"], "slot_from": p["slot_from"]}))
        return 0
    cl = client(root, acct)
    try:
        if last and last.get("mode") == "sending":       # an earlier send stopped mid-call: look before sending again
            found = find_in_postiz(cl, cid, p["caption"], last.get("scheduled_at", ""))
            if found:
                lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "sent", "found " + str(found.get("id", "")))
                append_csv(log, LOG_FIELDS, {**last, "time": stamp(), "postiz_post_id": found.get("id", ""), "mode": "queue",
                                             "note": "found in Postiz after a stopped send"})
                print(json.dumps({"status": "queued", "post_id": found.get("id", ""), "scheduled_at": last.get("scheduled_at", ""),
                                  "note": "found in Postiz after a stopped send"}))
                return 0
            append_csv(log, LOG_FIELDS, {**last, "time": stamp(), "mode": "lost",
                                         "note": "earlier create got no answer and Postiz shows nothing at our slot: held for the owner (V3 R5)"})
            lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "lost", "not found after a stopped send")
            print(json.dumps({"status": "lost", "note": "no clear answer and not found in Postiz: held for the owner; never sent again by itself"}))
            return 1
        others = {r.get("postiz_post_id") for r in read_csv(log) if r.get("sha256") != sha and r.get("postiz_post_id")}
        tried = any(r.get("event") == "start" for r in lost_answer.ledger(ig, lost_answer.post_key(sha)))
        found = find_by_caption(cl, cid, p["caption"], _known_media(board(root, acct, platform) / "postiz_media.csv", files), others,
                                has_media=bool(files) and not tried)
        # ^ round 3 B R3-M1: a version with media that never even STARTED a create cannot be a Postiz post (a caption
        #   match there is another post); one that started may have lost its media log (H2): the caption still counts   # H2: before EVERY create, never only after a 'sending' row
        if found:
            at = fileio.parse_time(found.get("publishDate", "")) or now_utc()
            st = (found.get("state") or "").upper()
            mode = {"PUBLISHED": "published", "ERROR": "error"}.get(st, "queue")
            row = {"time": stamp(), "file": rel, "sha256": sha, "platform": platform, "channel": cid, "postiz_post_id": found.get("id", ""),
                   "scheduled_at": at.astimezone(publisher.TZ).isoformat(timespec="minutes"), "mode": mode,
                   "note": "already in Postiz (same channel and caption): recorded, not sent again"}
            lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "sent", "found " + str(found.get("id", "")))
            append_csv(log, LOG_FIELDS, row)
            print(json.dumps({"status": "already", "post_id": row["postiz_post_id"], "scheduled_at": row["scheduled_at"], "note": row["note"]}))
            return 0
        led = lost_answer.ledger_state(ig, lost_answer.post_key(sha))    # V3 R5-M1: the attempt ledger, if the logs were lost
        if led in ("sent", "dropped"):
            print(json.dumps({"status": "already", "post_id": "", "scheduled_at": "", "note": f"the attempt ledger says {led}: never sent again"}))
            return 0
        if led == "unknown":
            append_csv(log, LOG_FIELDS, {"time": stamp(), "file": rel, "sha256": sha, "platform": platform, "channel": cid, "postiz_post_id": "",
                                         "scheduled_at": "", "mode": "lost", "note": "the attempt ledger has a create with no result: held for the owner"})
            print(json.dumps({"status": "lost", "note": "a create with no known result (logs missing or cut): held for the owner"}))
            return 1
        when = fileio.parse_time(p["scheduled_at"]) if p["scheduled_at"] else cl.find_slot(cid)
        if when < now_utc() + timedelta(minutes=5):
            print(f"REFUSED: slot {when.isoformat()} is in the past")
            return 2
        media = upload_media(cl, board(root, acct, platform) / "postiz_media.csv", files, p.get("media_sha256", ""))
        if pulls_media(platform) and not os.environ.get("SMM_POSTIZ_ALLOW_LOCAL_MEDIA"):
            bad = [m["path"] for m in media if (urllib.parse.urlparse(m["path"]).hostname or "") in ("localhost", "127.0.0.1", "::1", "")]
            if bad:
                print(f"NEED POSTIZ_PUBLIC_URL: Postiz gave a local media URL ({bad[0][:60]}); {platform} downloads the media from it and "
                      "cannot reach localhost. Set the public HTTPS address (python3 -m smm.postiz_stack set-url https://...; up) or R2 storage.")
                return 3
        body = build_payload(p, cid, ptype, media, when, platform)
        row = {"time": stamp(), "file": rel, "sha256": sha, "platform": platform, "channel": cid, "postiz_post_id": "",
               "scheduled_at": when.astimezone(publisher.TZ).isoformat(timespec="minutes"), "mode": "sending",
               "note": "content:" + content_key(p["caption"])}      # round 3 B R3-H2: what was SENT, for the lookup
        append_csv(log, LOG_FIELDS, row)
        lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "start", platform)
        try:
            res = cl.create(body)
        except PostizError as e:
            if e.code and e.code < 500:                  # Postiz said no: nothing was created
                lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "refused", str(e)[:100])
                append_csv(log, LOG_FIELDS, {**row, "time": stamp(), "mode": "failed", "note": str(e)[:150]})
            else:
                lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "lost", str(e)[:100])
            raise                                        # 5xx / no answer: stays 'sending', looked up before the next try
    except Refused as e:
        print(f"REFUSED: {e}")
        return 2
    except PostizError as e:
        print(f"Postiz failed: {e}")
        return 1
    pid = res[0]["postId"]
    lost_answer.record(ig, lost_answer.post_key(sha), "postiz", "sent", pid)
    append_csv(log, LOG_FIELDS, {**row, "time": stamp(), "postiz_post_id": pid, "mode": "queue"})
    pf = platforms.discover().get(platform)
    if pf and pf.hooks.get("postiz_settings"):
        after = getattr(platforms._import(pf, pf.hooks["postiz_settings"]), "after_send", None)
        if after:
            try:
                after(root / "accounts" / acct / pf.data_dir, p, now_utc())     # e.g. YouTube: count the upload in the quota ledger
            except Exception as e:                                        # never fails a send that Postiz already took
                print(f"note: after-send hook: {type(e).__name__}: {str(e)[:120]}", file=sys.stderr)
    print(json.dumps({"status": "queued", "post_id": pid, "scheduled_at": row["scheduled_at"], "slot_from": p["slot_from"],
                      "warnings": p.get("warnings", [])[:3]}))
    return 0


# ---------- reconcile and cancel ----------

MISSED_GRACE = timedelta(minutes=20)        # a slot inside a recorded off gap (the PC, and Postiz on it, was off)


def _in_gaps(t: datetime | None, gaps: list[tuple[datetime, datetime]]) -> bool:
    return bool(t) and any(a <= t <= b for a, b in gaps)


def parse_gaps(values: list[str] | None) -> list[tuple[datetime, datetime]]:
    out = []
    for v in values or []:
        a, _, b = v.partition("/")
        ta, tb = fileio.parse_time(a), fileio.parse_time(b)
        if ta and tb and ta < tb:
            out.append((ta, tb))
    return out


def reconcile(root: Path, acct: str, platform: str, gaps: list[tuple[datetime, datetime]] | None = None) -> int:
    """For every version whose last state is 'sending' or 'queue' (slot passed): ask Postiz. One GET /posts call.
    Prints one JSON line per version: {"sha256", "state": queued|published|error|not_sent|missed, "post_id", "url", "error"}.
    D-24 (Postiz runs on the owner's PC): gaps = the times the PC was off (from the runner, --offline FROM/TO). A post
    still waiting in Postiz whose slot fell inside a gap and passed MISSED_GRACE ago was missed: it is deleted in Postiz
    (never two) and reported as 'missed'; the runner then gives it the next free slot inside the posting window, only
    while its yes is still valid."""
    log = board(root, acct, platform) / "postiz_log.csv"
    last = latest_by_sha(read_csv(log))
    cut = now_utc()
    old = cut - timedelta(days=7)

    def t(r):
        return fileio.parse_time(r.get("scheduled_at", ""))
    todo = [r for r in last.values() if (r.get("mode") == "sending" and (t(r) is None or t(r) > old)) or
            (r.get("mode") == "queue" and t(r) and old < t(r) <= cut)]        # older than 7 days: history, never asked again
    if not todo:
        print(json.dumps({"reconciled": 0}))
        return 0
    cl = client(root, acct)
    times = [t(r) for r in todo if t(r)] or [cut]
    try:
        posts = cl.posts(min(times) - timedelta(days=2), max(times) + timedelta(days=2))
    except PostizError as e:
        print(f"Postiz failed: {e}")
        return 1
    by_id = {p.get("id"): p for p in posts}
    n = 0
    for r in todo:
        p = by_id.get(r.get("postiz_post_id")) if r.get("postiz_post_id") else None
        if p is None and r.get("mode") == "sending":
            ck = str(r.get("note", ""))[8:] if str(r.get("note", "")).startswith("content:") else ""
            p = next((x for x in posts if our_post(x, r.get("channel", ""), r.get("scheduled_at", ""), None)
                      and (not ck or not x.get("content") or content_key(x.get("content", "")) == ck)), None)
            # ^ R3-H2: matched on the text that was SENT (caption + hashtags / link), stored with the 'sending' row; an
            #   older row without it matches on channel + slot (one slot is never given to two posts)
        if p is None:
            state = "not_sent" if r.get("mode") == "sending" else "missing"
            if state == "not_sent":                      # V3 R5: a clean, empty lookup is no proof: held for the owner
                append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "mode": "lost", "note": "no answer and nothing at our slot in Postiz: held for the owner"})
            else:                                       # deleted by hand in Postiz: recorded once, never asked again
                append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "mode": "withdrawn", "note": "not in Postiz any more (deleted there?)"})
            print(json.dumps({"sha256": r["sha256"], "file": r["file"], "state": state, "post_id": r.get("postiz_post_id", "")}))
            n += 1
            continue
        st = (p.get("state") or "").upper()
        mode = {"PUBLISHED": "published", "ERROR": "error"}.get(st, "queue")
        overdue = t(r) and t(r) <= cut - MISSED_GRACE and _in_gaps(t(r), gaps or [])
        if mode == "queue" and r.get("mode") == "queue" and overdue:
            try:
                cl.delete(p.get("id", ""))
            except PostizError as e:
                print(f"Postiz failed: {e}")
                return 1
            _taken_back(root, acct, platform, r["sha256"], "missed (PC off): deleted in Postiz")
            append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "postiz_post_id": p.get("id", ""), "mode": "missed",
                                         "note": "slot passed while the PC was off: deleted in Postiz, rescheduled"})
            print(json.dumps({"sha256": r["sha256"], "file": r["file"], "state": "missed", "post_id": p.get("id", ""),
                              "scheduled_at": r.get("scheduled_at", "")}))
            n += 1
            continue
        if mode != r.get("mode") or not r.get("postiz_post_id"):
            append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "postiz_post_id": p.get("id", ""), "mode": mode,
                                         "note": (p.get("error") or p.get("releaseURL") or "")[:150]})
        # late = Postiz fired it after the PC woke: its slot is more than an hour into a gap (a tick was missed before it,
        # so the PC was off then); a slot in the gap's first hour may simply have been posted on time before the PC slept
        late = mode == "published" and _in_gaps(t(r), [(a + timedelta(minutes=60), b) for a, b in (gaps or [])])
        print(json.dumps({"sha256": r["sha256"], "file": r["file"], "state": {"queue": "queued"}.get(mode, mode), "post_id": p.get("id", ""),
                          "late": late,
                          "url": p.get("releaseURL") or "", "error": (p.get("error") or "")[:150],
                          "scheduled_at": r.get("scheduled_at", "")}))
        n += 1
    return 0


def cancel(root: Path, acct: str, platform: str, mode: str = "cancelled", why: str = "on PAUSE") -> int:
    """PAUSE (owner): delete our posts still waiting in Postiz; the log marks them 'cancelled' (a valid yes may resend them).
    mode 'held' (D-31, before the PC sleeps): the same, and the next tick hands them over again while the yes is valid."""
    log = board(root, acct, platform) / "postiz_log.csv"
    cut = now_utc()
    todo = [r for r in latest_by_sha(read_csv(log)).values() if r.get("mode") == "queue" and r.get("postiz_post_id")
            and r.get("scheduled_at") and (fileio.parse_time(r["scheduled_at"]) or cut) > cut]
    if not todo:
        _update_to_cancel(root, acct, platform)
        print("nothing waiting in Postiz")
        return 0
    cl = client(root, acct)
    bad = 0
    for r in todo:
        try:
            cl.delete(r["postiz_post_id"])
            _taken_back(root, acct, platform, r["sha256"], f"{mode}: deleted from Postiz")
            append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "mode": mode, "note": f"deleted from Postiz {why}"})
            _mark_pub(root, acct, platform, r, mode, f"deleted {why}")   # may be sent again while the yes is valid
            print(f"{mode} {r['file']} (slot {r['scheduled_at']})")
        except PostizError as e:
            bad += 1
            print(f"not {mode} {r['file']}: {e}")
    _update_to_cancel(root, acct, platform)
    return 1 if bad else 0


def _update_to_cancel(root: Path, acct: str, platform: str) -> None:
    """L1: board/postiz_to_cancel.csv keeps only the posts that are still waiting in Postiz (gone when none is left)."""
    b = board(root, acct, platform)
    f = b / "postiz_to_cancel.csv"
    if not f.exists():
        return
    last = latest_by_sha(read_csv(b / "postiz_log.csv"))
    live = {r.get("postiz_post_id") for r in last.values() if r.get("mode") == "queue" and r.get("postiz_post_id")}
    rows = read_csv(f)
    keep = [r for r in rows if r.get("postiz_post_id") in live]
    if not keep:
        f.unlink(missing_ok=True)
    elif len(keep) != len(rows):
        fileio.write_rows(f, list(rows[0].keys()), keep)


def _mark_pub(root: Path, acct: str, platform: str, r: dict, mode: str, note: str) -> None:
    """Mirror a state into the runner's board/published.csv (same header)."""
    pub = board(root, acct, platform) / "published.csv"
    head = ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"]
    pre = f"accounts/{acct}/{platform}/"
    path = r["file"][len(pre):] if r.get("file", "").startswith(pre) else r.get("file", r.get("path", ""))
    append_csv(pub, head, {"time": stamp(), "path": path, "sha256": r["sha256"], "mode": mode,
                           "scheduled_at": r.get("scheduled_at", ""), "postiz_post_id": r.get("postiz_post_id", ""), "note": note})


def withdraw(root: Path, acct: str, platform: str) -> int:
    """Delete from Postiz the versions the owner said no to or replaced (board/postiz_withdraw.csv, written by smm.approve).
    One post per version, never two live: the new version of an edited post waits until this is done."""
    ig = board(root, acct, platform).parent
    todo = approval.pending_withdraws(ig)
    if not todo:
        print(json.dumps({"withdrawn": 0}))
        return 0
    log = board(root, acct, platform) / "postiz_log.csv"
    wlog = board(root, acct, platform) / "postiz_withdraw.csv"
    last = latest_by_sha(read_csv(log))
    cl = None
    bad = 0
    for w in todo:
        r = last.get(w["sha256"])
        status, note = "done", "not in Postiz"
        try:
            if r and r.get("mode") in ("queue", "sending"):
                cl = cl or client(root, acct)
                pid = r.get("postiz_post_id", "")
                if not pid:
                    found = find_in_postiz(cl, r.get("channel", ""), None, r.get("scheduled_at", ""))
                    pid = (found or {}).get("id", "")
                if pid:
                    slot = fileio.parse_time(r.get("scheduled_at", "")) or now_utc()
                    if slot <= now_utc():
                        status, note = "too_late", f"its slot has passed: it may be live; delete it in {platform.title()} by hand if needed"
                    else:
                        cl.delete(pid)
                        append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "postiz_post_id": pid, "mode": "withdrawn", "note": w.get("why", "")[:100]})
                        _mark_pub(root, acct, platform, {**r, "postiz_post_id": pid}, "withdrawn", w.get("why", "")[:100])
                        note = f"deleted from Postiz ({pid})"
                elif r.get("mode") == "sending":
                    status, note = "pending", "send in progress: retried next tick"
                else:
                    append_csv(log, LOG_FIELDS, {**r, "time": stamp(), "mode": "withdrawn", "note": "not found in Postiz"})
                    _mark_pub(root, acct, platform, r, "withdrawn", "not found in Postiz")
        except PostizError as e:
            status, note, bad = "pending", f"Postiz: {e}"[:150], bad + 1
        if status != "pending" or note != w.get("note"):
            append_csv(wlog, approval.WITHDRAW_FIELDS, {**w, "time": stamp(), "status": status, "note": note})
        print(json.dumps({"sha256": w["sha256"], "path": w["path"], "status": status, "note": note}))
    return 1 if bad else 0


def health(root: Path, acct: str) -> int:
    cl = client(root, acct)
    try:
        n = len(cl.integrations())
    except PostizError as e:
        print(f"Postiz failed: {e}")
        return 3 if e.code in (401, 403) else 1
    print(json.dumps({"ok": True, "channels": n}))
    return 0


def channels(root: Path, acct: str, save: str | None) -> int:
    cl = client(root, acct)
    try:
        items = cl.integrations()
    except PostizError as e:
        print(f"Postiz failed: {e}")
        return 1
    for it in items:
        flag = "  (DISABLED: reconnect in Postiz)" if it.get("disabled") else ("  (reconnect suggested)" if it.get("reconnectSuggested") else "")
        print(f"{it.get('id')}  {it.get('identifier') or it.get('providerIdentifier', '?')}  {it.get('name', '')}{flag}")
    if save:
        plat, _, cid = save.partition("=")
        hit = next((i for i in items if str(i.get("id")) == cid), None)
        if not plat or not hit:
            print(f"not saved: no channel with id {cid!r} in Postiz")
            return 1
        p = cfg_path(root, acct)
        cfg = fileio.load_json(p, {})
        cfg.setdefault("channels", {})[plat] = {"id": cid, "identifier": hit.get("identifier") or hit.get("providerIdentifier") or plat,
                                               "name": hit.get("name", "")}
        fileio.atomic_write_json(p, cfg)
        print(f"saved {plat} channel {cid} in accounts/{acct}/postiz.json")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--now", help="ISO time with offset (the runner passes its clock)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("channels"); c.add_argument("--save")
    s = sub.add_parser("send"); s.add_argument("--file", required=True); s.add_argument("--platform", default=platforms.active_id())
    s.add_argument("--niche", default=None, help="niche pack id; default: the account profile's niche_pack"); s.add_argument("--dry-run", action="store_true")
    r = sub.add_parser("reconcile"); r.add_argument("--platform", default=platforms.active_id())
    r.add_argument("--offline", action="append", help="FROM/TO (ISO): a time the PC was off (D-24); repeatable")
    x = sub.add_parser("cancel"); x.add_argument("--platform", default=platforms.active_id())
    hd = sub.add_parser("hold"); hd.add_argument("--platform", default=platforms.active_id())   # D-31: before the PC sleeps
    w = sub.add_parser("withdraw"); w.add_argument("--platform", default=platforms.active_id())
    sub.add_parser("health")
    a = ap.parse_args(argv)
    if not fileio.ACCOUNT_RE.match(a.account):
        ap.error("bad account name")
    if (os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN")) and not (a.cmd == "send" and a.dry_run):
        print("REFUSED: agents never use Postiz; only the publisher step (the team's publisher skill, IG-29 / YT-29, after the owner's yes) schedules a post (C-43, D-14, D-20).")
        return 2
    if a.cmd in ("send", "cancel") and not (a.cmd == "send" and a.dry_run):
        from smm_core import sendguard
        if sendguard.refused(f"postiz_publish {a.cmd}"):
            return 2
    from smm_core import clockgate
    if clockgate.refused(a.now, "postiz_publish --now", a.account):   # round 8: a send uses the real clock only
        return 2
    global NOW
    if a.now:
        NOW = fileio.parse_time(a.now)
    root = root_dir()
    profile.activate(root / "accounts" / a.account)               # the account's timezone and niche pack (D-27)
    if a.cmd == "channels":
        return channels(root, a.account, a.save)
    if a.cmd == "send":
        return send(root, a.account, Path(a.file).as_posix(), a.platform, checker.ACTIVE if a.niche is None else (a.niche or None), a.dry_run)
    if a.cmd == "reconcile":
        return reconcile(root, a.account, a.platform, parse_gaps(a.offline))
    if a.cmd == "withdraw":
        return withdraw(root, a.account, a.platform)
    if a.cmd == "health":
        return health(root, a.account)
    if a.cmd == "hold":
        return cancel(root, a.account, a.platform, mode="held", why="before the PC slept (D-31)")
    return cancel(root, a.account, a.platform)


if __name__ == "__main__":
    sys.exit(main())
