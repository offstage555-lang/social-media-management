"""The approval ledger: the one record of the owner's yes and no (constitution C1, decision D-17).

One file, one format, used by every sender: the publisher (schedules posts in Postiz, D-20), tools/postiz_publish.py and
tools/community_send.py (comment and DM replies).

    accounts/<a>/<platform data_dir>/board/approvals.csv (<P> = the platform prefix: IG, YT)
    columns: at, id, kind, path, sha256, media_sha256, decision, by, expires_at, why

- kind: post (pack/<week>/post_<n>.md or pack/<week>/<date>/post_<n>.md), plan (plans/<P>_plan_<date>.md),
  pillars (plans/<P>_pillars_<date>.md), reply (one draft block in community/<P>_*-drafts_*.md; path "<file>#<item id>").
- id: <P|W|M|R>-<first 12 hex of the sha256>. 12 hex digits: no collision in millions of items; a short id that matches
  two live items is refused as ambiguous (never "the other one").
- path is relative to accounts/<a>/<data_dir> (so the ledger works on any machine).
- sha256 is the hash of the exact version the owner saw: the file for post/plan/pillars, "<kind>|<target>|<text>" for a reply.
- media_sha256: for a post, the hashes of its media files in the edited inbox (D-16), joined with ";".
- decision: yes or no. A later "no" for the same sha revokes an earlier yes.
- expires_at: a yes for a post or reply is valid for 48 h; a weekly plan yes lasts until the next Sunday 10:00 account time (at
  least 24 h) and counts only for that plan file (plan_pass); pillars 35 days. Times are stored in UTC with the offset.

Scale: the ledger is read once and indexed by sha256 (Ledger, cached by file size and mtime), so 10,000+ rows stay
fast. It is append-only; compact() moves decisions older than 60 days into board/approvals_archive/approvals_YYYYMM.csv.

Packs (volume, 15-17 posts a day): `pack_items(ig, key)` lists every ready item of a day (posts whose `Publish at:` is that
date, or pack/<week>/<date>/) or a week (pack/<week>/), with a pack id that carries the digest of exactly those versions
(PK-<key>-<8 hex>). decide_pack(ig, pack_id, ...) records one yes PER ITEM, each with its own sha256; it is refused when
any item changed since the owner saw the list. Single items can still get their own yes, no or edit.

Only Python writes this file, and only from the owner's own decision (smm.approve, run by CUE after the owner's words
in chat, or later a Telegram bot through decide()). The runner reverts any change an AI job makes to it.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio, journal


def _pfx() -> str:
    """The active platform's file prefix (IG, YT, ...): plans/<P>_plan_*, checks/<P>_pack_*, community/<P>_*-drafts_* (D-27)."""
    from smm_core import platforms
    return platforms.active().prefix

FIELDS = ["at", "id", "kind", "path", "sha256", "media_sha256", "decision", "by", "expires_at", "why"]
VALID_FOR = {"post": timedelta(hours=48), "reply": timedelta(hours=48), "pillars": timedelta(days=35)}
PENDING_EXPIRES = timedelta(hours=48)          # an item nobody answered for 48 h expires (APPROVALS.md, D-06)
PREFIX = {"post": "P", "plan": "W", "pillars": "M", "reply": "R"}
ID_HEX = 12
PACK_WEEKS = 3                                 # pack weeks listed as items (older posts are history)
DRAFT_DAYS = 8                                 # reply draft files listed (Meta's windows close after 7 days)
KEEP_DAYS = 60                                 # compact(): older decisions go to the archive
QUEUE_KEEP = timedelta(days=14)
REVIEW_FAIL = re.compile(r"PREDICTED BAD|^\s*\**verdict\**\s*:\s*\**\s*(fail|reject)|:\s*\**REJECT\b", re.I | re.M)


def _now(now: datetime | None) -> datetime:
    return (now or datetime.now(timezone.utc)).astimezone(timezone.utc)


def _t(v: str) -> datetime | None:
    return fileio.parse_time(v, timezone.utc)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_id(kind: str, sha: str) -> str:
    return f"{PREFIX.get(kind, 'X')}-{sha[:ID_HEX]}"


def ledger_path(ig: Path) -> Path:
    return Path(ig) / "board" / "approvals.csv"


# ---------- the indexed ledger ----------

class Ledger:
    """All rows of approvals.csv read once, with the newest row per sha256 and the rows per path."""

    def __init__(self, rows: list[dict]):
        self.rows = rows
        self.last: dict[str, dict] = {}
        self.by_path: dict[str, list[int]] = {}
        for i, r in enumerate(rows):
            self._index(i, r)

    def _index(self, i: int, r: dict) -> None:
        self.last[r["sha256"]] = r
        self.by_path.setdefault(r.get("path", ""), []).append(i)

    def add(self, r: dict) -> None:
        self.rows.append(r)
        self._index(len(self.rows) - 1, r)

    def latest(self, sha: str) -> dict | None:
        return self.last.get(sha)

    def valid_yes(self, sha: str, now: datetime | None = None) -> dict | None:
        r = self.last.get(sha)
        if not r or r["decision"] != "yes":
            return None
        exp = _t(r.get("expires_at", ""))
        if exp and exp <= _now(now):
            return None
        return r


_CACHE: dict[str, tuple[tuple[int, int], Ledger]] = {}


def _stat_key(p: Path) -> tuple[int, int]:
    try:
        st = p.stat()
        return st.st_mtime_ns, st.st_size
    except OSError:
        return 0, -1


def ledger(ig: Path) -> Ledger:
    """The ledger, read and indexed once; re-read only when the file changed (size or mtime)."""
    p = ledger_path(ig)
    k = str(p.resolve()) if p.exists() else str(p)
    sk = _stat_key(p)
    hit = _CACHE.get(k)
    if hit and hit[0] == sk:
        return hit[1]
    led = Ledger(fileio.read_rows(p, need="sha256"))
    _CACHE[k] = (sk, led)
    return led


def rows(ig: Path) -> list[dict]:
    return list(ledger(ig).rows)


def _write(ig: Path, row: dict) -> None:
    p = ledger_path(ig)
    led = ledger(ig)
    r = {k: row.get(k, "") for k in FIELDS}
    fileio.append_row(p, FIELDS, r)
    led.add(r)
    _CACHE[str(p.resolve())] = (_stat_key(p), led)
    journal.note(Path(ig).parent, p)


def latest(ig: Path, sha: str) -> dict | None:
    """The newest decision row for this exact version, or None."""
    return ledger(ig).latest(sha)


def valid_yes(ig: Path, sha: str, now: datetime | None = None) -> dict | None:
    """The yes row for this exact version if it is the newest decision and not expired."""
    return ledger(ig).valid_yes(sha, now)


def compact(ig: Path, now: datetime | None = None, keep_days: int = KEEP_DAYS) -> int:
    """Move every sha whose newest decision is older than keep_days into board/approvals_archive/approvals_YYYYMM.csv.
    A sha with a still-valid yes always stays. Returns the number of rows moved. Atomic; the archive is append-only."""
    led = ledger(ig)
    t = _now(now)
    cut = t - timedelta(days=keep_days)
    old_shas = {sha for sha, r in led.last.items()
                if (_t(r["at"]) or t) < cut and not led.valid_yes(sha, t)}
    if not old_shas:
        return 0
    keep = [r for r in led.rows if r["sha256"] not in old_shas]
    moved = [r for r in led.rows if r["sha256"] in old_shas]
    arch = Path(ig) / "board" / "approvals_archive"
    for r in moved:
        fileio.append_row(arch / f"approvals_{(r['at'] or '0000-00')[:7].replace('-', '')}.csv", FIELDS, r)
    p = ledger_path(ig)
    fileio.write_rows(p, FIELDS, keep)
    _CACHE.pop(str(p.resolve()), None)
    journal.note(Path(ig).parent, p)
    return len(moved)


# ---------- items waiting for the owner ----------

def _cfg(ig: Path) -> dict:
    return fileio.load_config(Path(ig))              # inbox paths resolved for this checkout (M4)


def media_names(text: str) -> list[str]:
    """Media files a post pack names in its HEADER (the same parser the publisher uses): 'Media: a.mp4' (comma separated
    for carousels) and 'Cover: x.jpg'."""
    from smm_core import checker
    out = []
    for key in ("Media", "Cover", *_extra_media_fields()):
        v = checker.field(text, key)
        if v and v.strip().lower() not in ("none", "-", "<file>"):
            out += [x.strip() for x in v.split(",") if x.strip()]
    return out


MEDIA_TYPES = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png"}
SIDE_TYPES = {".srt", ".vtt", ".sbv"}      # caption files: hashed into the yes only for a platform that names them (YouTube Captions:)


def _extra_media_fields() -> tuple:
    """Header fields beyond Media/Cover whose files belong to the yes (post_check.extra_media_fields; YouTube: Captions)."""
    from smm_core import platforms
    p = platforms.active()
    if not p.hooks.get("post_check"):
        return ()
    return tuple(getattr(platforms._import(p, p.hooks["post_check"]), "extra_media_fields", ()) or ())


def _extra_media_types() -> set:
    """Extra media suffixes the active platform sends (post_check.extra_media_types; LinkedIn: .pdf documents, D-37)."""
    from smm_core import platforms
    p = platforms.active()
    if not p.hooks.get("post_check"):
        return set()
    return {str(x).lower() for x in (getattr(platforms._import(p, p.hooks["post_check"]), "extra_media_types", ()) or ())}


def media_file(inbox: Path | str, name: str, ig: Path | None = None) -> tuple[Path | None, str]:
    """(path, "") for a media file that may be sent, else (None, why). It must be a plain name of an allowed type, a
    regular readable file directly inside the edited inbox (or, for rendered slides, 'designs/<folder>/slide_NN.png' of
    this account), and not a symlink (D-16: nothing from outside)."""
    from smm_core.checker import safe_name, safe_design_ref
    if ig is not None and safe_design_ref(name):
        f = Path(ig) / name
        base = (Path(ig) / "designs").resolve()
        if f.is_symlink():
            return None, "a symlink (refused)"
        if not f.is_file():
            return None, "missing"
        if not fileio.inside(f, base):
            return None, "outside designs/"
        return f, ""
    if not inbox or not Path(inbox).is_dir():
        return None, "no edited inbox"
    if not safe_name(name):
        return None, "not a plain file name"
    if Path(name).suffix.lower() not in MEDIA_TYPES | _extra_media_types() and not (Path(name).suffix.lower() in SIDE_TYPES and _extra_media_fields()):
        return None, f"type {Path(name).suffix or '?'} not allowed (mp4, mov, m4v, jpg, jpeg, png)"
    f = Path(inbox) / name
    if f.is_symlink():
        return None, "a symlink (refused)"
    if not f.is_file():
        return None, "missing"
    if f.resolve().parent != Path(inbox).resolve():
        return None, "outside the edited inbox"
    if not os.access(f, os.R_OK):
        return None, "not readable"
    return f, ""


def media_state(ig: Path, text: str) -> tuple[list[str], str]:
    """(missing or refused file names, joined sha256 of the good ones) for a post's media (D-16)."""
    from smm_core import media_cache
    names = media_names(text)
    inbox = _cfg(ig).get("edited_inbox", "")
    missing, shas = [], []
    for n in names:
        f, why = media_file(inbox, n, ig)
        if f is None:
            missing.append(n if why == "missing" else f"{n} ({why})")
        else:
            shas.append(f"{n}:{media_cache.sha(ig, f)}")
    return missing, ";".join(shas)


WITHDRAW_FIELDS = ["time", "path", "sha256", "why", "status", "note"]


def _in_postiz(ig: Path, sha: str) -> bool:
    """True when this version is (or may be) waiting in Postiz: its last board/postiz_log.csv row is queue or sending."""
    last = ""
    for r in fileio.read_rows(Path(ig) / "board" / "postiz_log.csv"):
        if r.get("sha256") == sha:
            last = r.get("mode", "")
    return last in ("queue", "sending")


def request_withdraw(ig: Path, path: str, sha: str, why: str, t: datetime) -> bool:
    """The owner said no to, or edited, a version that is already in Postiz: list it in board/postiz_withdraw.csv.
    tools/postiz_publish.py withdraw deletes it from Postiz (smm.approve runs it at once; every tick retries)."""
    if not _in_postiz(ig, sha):
        return False
    p = Path(ig) / "board" / "postiz_withdraw.csv"
    fileio.append_row(p, WITHDRAW_FIELDS, {"time": fileio.ist_stamp(t), "path": path, "sha256": sha, "why": why,
                                           "status": "pending", "note": ""})
    journal.note(Path(ig).parent, p)
    return True


def pending_withdraws(ig: Path) -> list[dict]:
    """Latest row per sha in board/postiz_withdraw.csv whose status is pending."""
    last: dict[str, dict] = {}
    for r in fileio.read_rows(Path(ig) / "board" / "postiz_withdraw.csv"):
        last[r["sha256"]] = r
    return [r for r in last.values() if r.get("status") == "pending"]


def _verdict(line: str) -> str:
    return "fail" if re.search(r"\b(REJECT|FAIL)\b", line, re.I) else "pass" if re.search(r"\bPASS\b", line, re.I) else ""


def review_map(ig: Path) -> dict[str, list[tuple[float, str]]]:
    """Every pack review read once: {"<week>/<post>.md" (or "<week>/<date>/<post>.md"): [(review mtime, pass|fail), ...]}
    newest first. A review line names the post at its start: '- 2026-W52/post_1.md: PASS ...'."""
    out: dict[str, list[tuple[float, str]]] = {}
    pat = re.compile(r"^\s*[-*]?\s*\**\s*((?:[\w-]+/){1,2}post_\d+\.md)\s*\**\s*[:\-\u2013\u2014|]\s*(.*)$")
    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_pack_*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
    for f in files[:30]:
        mt = f.stat().st_mtime
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = pat.match(line)
            if m:
                v = _verdict(m.group(2))
                if v:
                    out.setdefault(m.group(1), []).append((mt, v))
    return out


def _review_for(rmap: dict, key: str, newer_than: float) -> str:
    for mt, v in rmap.get(key, []):
        if mt + 1 >= newer_than:
            return v
        break
    return ""


def _plan_review(ig: Path, newer_than: float) -> str:
    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_plan_review_*.md"), key=lambda f: f.stat().st_mtime)
    for f in reversed(files):
        if f.stat().st_mtime + 1 < newer_than:
            break
        t = f.read_text(encoding="utf-8", errors="ignore")
        return "fail" if REVIEW_FAIL.search(t) else "pass" if re.search(r"verdict\**\s*:\s*\**\s*pass", t, re.I) else ""
    return ""


def _recent_weeks(ig: Path, n: int = PACK_WEEKS) -> list[Path]:
    weeks = sorted(d for d in (Path(ig) / "pack").glob("*") if d.is_dir())
    return weeks[-n:]


def post_files(ig: Path) -> list[Path]:
    out = []
    for w in _recent_weeks(ig):
        out += sorted(w.glob("post_*.md")) + sorted(w.glob("*/post_*.md"))
    return out


def _sig(ig: Path, niche: str | None) -> tuple:
    files = post_files(ig) + sorted(Path(ig).glob(f"plans/{_pfx()}_p*_*.md"))[-4:] + sorted((Path(ig) / "checks").glob(f"{_pfx()}_p*_*.md"))[-30:]
    files += sorted((Path(ig) / "community").glob(f"{_pfx()}_*-drafts_*.md"))[-200:]
    files += [Path(ig) / "community" / n for n in ("items_seen.csv", "comments_new.csv", "dms_new.csv")]
    files.append(Path(ig) / "config.json")
    inbox = _cfg(ig).get("edited_inbox", "")
    if inbox:
        files.append(Path(inbox))                              # a folder's mtime changes when a media file arrives
    files += sorted((Path(ig) / "designs").glob("*"))[-60:]
    return (niche, tuple((str(f), *_stat_key(f)) for f in files))


_ITEMS: dict[str, tuple[tuple, list[dict]]] = {}


def items(ig: Path, niche: str | None = None) -> list[dict]:
    """Every item the owner could answer now (posts of the last PACK_WEEKS pack weeks, plan, pillars, reply drafts of the
    last DRAFT_DAYS days) at its current version. Cached until one of those files changes."""
    from smm_core import checker
    from smm_core.platforms import hook
    community = hook("community")
    ig = Path(ig)
    key = str(ig.resolve())
    sig = _sig(ig, niche)
    hit = _ITEMS.get(key)
    if hit and hit[0] == sig:
        return [dict(i) for i in hit[1]]
    out: list[dict] = []
    rmap = review_map(ig)
    for post in post_files(ig):
        text = post.read_text(encoding="utf-8")
        sha = file_hash(post)
        rel = _rel(ig, post)
        problems = checker.check(text, regulated=niche)
        week_rel = rel[len("pack/"):] if rel.startswith("pack/") else "/".join(post.parts[-2:])
        review = _review_for(rmap, week_rel, post.stat().st_mtime)
        missing, _ = media_state(ig, text)
        title = (text.splitlines() or [""])[0].lstrip("# ").strip()
        out.append({"id": make_id("post", sha), "kind": "post", "path": rel, "sha256": sha, "title": title, "text": text,
                    "problems": problems, "review": review, "missing_media": missing, "pack": pack_keys(rel, text),
                    "ready": not problems and review == "pass"})
    _one_post_per_media(ig, out)
    plans = sorted(ig.glob(f"plans/{_pfx()}_plan_*.md"))
    if plans:
        plan = plans[-1]
        sha = file_hash(plan)
        review = _plan_review(ig, plan.stat().st_mtime)
        out.append({"id": make_id("plan", sha), "kind": "plan", "path": _rel(ig, plan), "sha256": sha,
                    "title": f"Weekly plan {plan.stem[8:]}", "text": plan.read_text(encoding="utf-8"), "pack": [],
                    "problems": [], "review": review, "missing_media": [], "ready": review == "pass"})
    pillars = sorted(ig.glob(f"plans/{_pfx()}_pillars_*.md"))
    if pillars:
        p = pillars[-1]
        sha = file_hash(p)
        out.append({"id": make_id("pillars", sha), "kind": "pillars", "path": _rel(ig, p), "sha256": sha,
                    "title": f"Monthly pillars {p.stem[11:]}", "pack": [],
                    "text": p.read_text(encoding="utf-8"), "problems": [], "review": "", "missing_media": [], "ready": True})
    srcs = community.sources(ig)
    cut = datetime.now().timestamp() - DRAFT_DAYS * 86400
    for f in sorted(ig.glob(f"community/{_pfx()}_*-drafts_*.md")):
        if f.stat().st_mtime < cut:
            continue
        for d in community.parse_drafts(f.read_text(encoding="utf-8")):
            if not d.get("draft"):
                continue
            sha = community.item_sha(d)
            src = srcs.get(d["item"])
            problems = community.check_item(d, niche=niche) + community.check_source(d, src)
            out.append({"id": make_id("reply", sha), "kind": "reply", "path": f"{_rel(ig, f)}#{d['item']}", "sha256": sha,
                        "title": f"{d.get('kind')}: {community.recipient(src, d, snippet=False)} ({d.get('label', '')})", "text": d["draft"], "draft": d,
                        "source": src, "recipient": community.recipient(src, d), "pack": [],
                        "recipient_short": community.recipient(src, d, snippet=False),
                        "problems": problems, "review": "", "missing_media": [], "ready": not problems})
    _ITEMS[key] = (sig, out)
    return [dict(i) for i in out]


def _rel(ig: Path, path: Path | str) -> str:
    p = Path(path)
    try:
        return p.resolve().relative_to(Path(ig).resolve()).as_posix()
    except ValueError:
        return p.as_posix()


# ---------- the 48 h clock (board/approval_queue.json, keyed by full sha256) ----------

def _queue_file(ig: Path) -> Path:
    return Path(ig) / "board" / "approval_queue.json"


def _load_seen(ig: Path) -> dict:
    """{sha256: {"first_seen": iso, "id": id}}. A corrupt file starts empty (and is rewritten atomically); old files
    keyed by short id are converted by the caller."""
    d = fileio.load_json(_queue_file(ig), {})
    return d if isinstance(d, dict) else {}


def _save_seen(ig: Path, seen: dict) -> None:
    fileio.atomic_write_json(_queue_file(ig), seen)
    journal.note(Path(ig).parent, _queue_file(ig))


def _first_seen(ig: Path, ready: list[dict], now: datetime, all_items: list[dict] | None = None) -> dict:
    seen = _load_seen(ig)
    changed = False
    live = {i["sha256"] for i in (all_items or ready)}
    for k in [k for k in seen if not re.fullmatch(r"[0-9a-f]{64}", k)]:     # old format: short id -> time
        v = seen.pop(k)
        hit = next((i for i in (all_items or ready) if i["id"].split("-", 1)[-1].startswith(k.split("-", 1)[-1].lower())), None)
        if hit and isinstance(v, str):
            seen.setdefault(hit["sha256"], {"first_seen": v, "id": hit["id"]})
        changed = True
    for i in ready:
        if i["sha256"] not in seen:
            seen[i["sha256"]] = {"first_seen": now.isoformat(timespec="seconds"), "id": i["id"]}
            changed = True
    for k in list(seen):                                                    # prune: decided or gone, older than 14 days
        v = seen[k]
        ft = _t(v.get("first_seen", "") if isinstance(v, dict) else "")
        if k not in live and (ft is None or now - ft > QUEUE_KEEP):
            del seen[k]
            changed = True
    if changed:
        _save_seen(ig, seen)
    return seen


def _stale_yes(ig: Path, led, item: dict, t: datetime) -> bool:
    """VERIFY_PC bug 1: a post whose yes ran out before it ever reached the platform (never sent, missed while the PC was off,
    failed, cancelled) is waiting for the owner again, so list/relist/yes --pack cover it like any other post."""
    r = led.last.get(item["sha256"])
    if not r or item["kind"] != "post" or r["decision"] != "yes" or led.valid_yes(item["sha256"], t):
        return False
    from smm_core import publisher
    return publisher.send_state(ig, item["sha256"]) not in ("queued", "error", "stuck")


def _main_media(ig: Path, text: str) -> str:
    """'name:sha256' of a post's main video/image file as it is now in the edited inbox ('' when none or missing).
    By content, not name: the owner's model may reuse a file name for a new clip."""
    from smm_core import checker
    m = (checker.field(text, "Media") or "").split(",")[0].strip()
    if m.lower() in ("", "none", "-", "<file>"):
        return ""
    _, joined = media_state(ig, f"Media: {m}\n")
    return joined.split(";")[0] if joined else ""


def sent_media(ig: Path, except_sha: str = "") -> dict[str, str]:
    """{'name:sha256' of the main media: post path} of every version that is (or may be) in Postiz or live
    (board/published.csv, latest row per version: queue, published or sending), from the media hashes of its yes.
    One video goes out once (E2E 29 Dec 2026: a rewrite next to an approved version must never be a second upload)."""
    from smm_core import modes                     # one shared answer for every sender and check (V3 R7-2)
    out = {}
    yes_media = {r["sha256"]: r.get("media_sha256", "") for r in rows(ig) if r.get("decision") == "yes" and r.get("kind") == "post"}
    # every sender's own log: the runner's published.csv, the direct postiz_publish.py send (postiz_log.csv, VERIFY_YT B1)
    # and the YouTube API sender (yt_api_log.csv); latest row per version in each
    names = ["published.csv", "postiz_log.csv"] + sorted(f.name for f in (Path(ig) / "board").glob("*_api_log.csv"))   # yt_, fb_ (D-29, FD-07)
    for name in names:
        last: dict[str, dict] = {}
        for r in fileio.read_rows(Path(ig) / "board" / name):
            last[r.get("sha256", "")] = r
        for sha, r in last.items():
            path = r.get("path") or r.get("file") or ""
            if sha == except_sha or not modes.taken(r) or not path:
                continue
            if "/pack/" in path:
                path = "pack/" + path.split("/pack/", 1)[1]
            first = (yes_media.get(sha, "").split(";") or [""])[0]
            if first:
                out.setdefault(first, path)
    return out


def _one_post_per_media(ig: Path, items_: list[dict]) -> None:
    """Two pack files for one video (a rewrite next to the version it replaces, or a video already sent): only the
    newest unsent one is offered; the others are not ready, with the reason."""
    sent = sent_media(ig)
    newest: dict[str, tuple[float, str]] = {}
    for i in items_:
        m = _main_media(ig, i["text"]) if i["ready"] else ""
        i["_media"] = m
        if m:
            mt = (Path(ig) / i["path"]).stat().st_mtime
            if m not in newest or (mt, i["path"]) > newest[m]:
                newest[m] = (mt, i["path"])
    for i in items_:
        m = i.pop("_media", "")
        if not m:
            continue
        name = m.split(":", 1)[0]
        if m in sent and sent[m] != i["path"]:
            i["ready"] = False
            i["problems"] = i["problems"] + [f"its video {name} already went out as {sent[m]} (one video, one upload)"]
        elif newest[m][1] != i["path"]:
            i["ready"] = False
            i["problems"] = i["problems"] + [f"a newer pack file names the same video {name}: {newest[m][1]}"]


def pending(ig: Path, niche: str | None = None, now: datetime | None = None) -> list[dict]:
    """Items ready for the owner and not yet answered, oldest first, each with 'expired' (True after 48 h unanswered)."""
    from smm_core.platforms import hook
    community = hook("community")
    t = _now(now)
    sent = community.sent_shas(ig)
    led = ledger(ig)
    all_items = items(ig, niche)
    ready = [i for i in all_items if i["ready"] and i["sha256"] not in sent and (i["sha256"] not in led.last or _stale_yes(ig, led, i, t))]
    seen = _first_seen(ig, ready, t, all_items)
    for i in ready:
        i["first_seen"] = (seen.get(i["sha256"]) or {}).get("first_seen", t.isoformat())
        age = t - (_t(i["first_seen"]) or t)
        i["expired"] = i["kind"] in ("post", "reply") and age > PENDING_EXPIRES
        i["expired_why"] = "48h" if i["expired"] else ""
        if i["kind"] == "reply" and community.window_closed_src(i["draft"], i.get("source"), t):
            i["expired"], i["expired_why"] = True, "window"
    return sorted(ready, key=lambda i: i["first_seen"])


def repeated_nos(ig: Path, niche: str | None = None) -> list[dict]:
    """Post files that are byte for byte a version the owner said no to, under another name (a 'rewrite' that changed
    nothing): never offered again (same sha256), so the report says so instead of the post going quiet (E2E_FULL)."""
    led = ledger(ig)
    out = []
    for i in items(ig, niche):
        r = led.latest(i["sha256"]) if i["kind"] == "post" else None
        if r and r.get("decision") == "no" and r.get("path") and r["path"] != i["path"]:
            out.append({"path": i["path"], "same_as": r["path"], "why": (r.get("why") or "")[:120]})
    return out


class Refused(Exception):
    pass


def find(ig: Path, item_id: str, niche: str | None = None) -> dict | None:
    """The item with this id (full id, or a unique prefix of at least 6 hex). Two different live items matching the
    same short id are refused as ambiguous: the owner's yes can never land on the other one."""
    q = item_id.strip().upper()
    if "-" not in q or len(q.split("-", 1)[1]) < 6:
        return None
    hits = {i["sha256"]: i for i in items(ig, niche) if i["id"].upper() == q or (i["id"].upper().startswith(q) and i["id"][0] == q[0])}
    if len(hits) > 1:
        raise Refused(f"ambiguous id {item_id}: {len(hits)} items match; use the full id from list")
    return next(iter(hits.values()), None)


def relist(ig: Path, item_id: str, now: datetime | None = None) -> str:
    """Restart the 48 h clock of an expired item (the platform manager lists it again in the next pack)."""
    i = find(ig, item_id)
    if not i:
        raise Refused(f"no item {item_id} at its current version")
    seen = _load_seen(ig)
    seen[i["sha256"]] = {"first_seen": _now(now).isoformat(timespec="seconds"), "id": i["id"]}
    _save_seen(ig, seen)
    return i["id"]


def relist_pack(ig: Path, key: str, niche: str | None = None, now: datetime | None = None) -> list[str]:
    """M5: restart the 48 h clock of every expired post of one day (YYYY-MM-DD) or week (YYYY-Www) pack, so CUE can offer
    the pack again in one line. Nothing is approved by this."""
    key = key.strip()
    if not re.fullmatch(r"\d{4}-W\d{2}|\d{4}-\d{2}-\d{2}", key):
        raise Refused("pack key: a day YYYY-MM-DD or a week YYYY-Www")
    t = _now(now)
    its = [i for i in pending(ig, niche, t) if i["kind"] == "post" and key in i.get("pack", []) and i["expired"]
           and i.get("expired_why") != "window"]
    if not its:
        raise Refused(f"no expired post in pack {key}")
    seen = _load_seen(ig)
    for i in its:
        seen[i["sha256"]] = {"first_seen": t.isoformat(timespec="seconds"), "id": i["id"]}
    _save_seen(ig, seen)
    return [i["id"] for i in its]


def _first_seen_of(ig: Path, sha: str) -> datetime | None:
    v = _load_seen(ig).get(sha)
    return _t(v.get("first_seen", "")) if isinstance(v, dict) else None


def decide(ig: Path, item_id: str, decision: str, by: str, why: str = "", new_text: str | None = None,
           niche: str | None = None, now: datetime | None = None, item: dict | None = None) -> dict:
    """Record the owner's answer for one item. decision: yes | no | edit (edit = his own new text, approved as given).

    Channel-agnostic: chat (smm.approve CLI, run by CUE) today, a Telegram bot later. Returns the ledger row written.
    Raises Refused with a plain reason when the item cannot be approved as asked. An edit is checked BEFORE any file
    changes: a refused edit leaves the item exactly as it was."""
    from smm_core import checker
    from smm_core.platforms import hook
    community = hook("community")
    ig = Path(ig)
    t = _now(now)
    item = item or find(ig, item_id, niche)
    if not item:
        raise Refused(f"no item {item_id} at its current version (it may have changed: run list again)")
    if decision not in ("yes", "no", "edit"):
        raise Refused("decision must be yes, no or edit")
    if decision == "no":
        row = {"at": t.isoformat(timespec="seconds"), "id": item["id"], "kind": item["kind"], "path": item["path"],
               "sha256": item["sha256"], "decision": "no", "by": by, "why": why[:300]}
        _write(ig, row)
        if item["kind"] == "post":
            row["withdraw"] = request_withdraw(ig, item["path"], item["sha256"], "owner said no", t)
        return row
    if item["kind"] in ("post", "reply"):
        first = _first_seen_of(ig, item["sha256"])
        if first and t - first > PENDING_EXPIRES and not ledger(ig).latest(item["sha256"]):
            raise Refused("expired: waited more than 48 h. Ask the platform manager to list it again (smm.approve relist)")
        if item["kind"] == "reply" and community.window_closed_src(item["draft"], item.get("source"), t):
            from smm_core import platforms
            raise Refused(f"{platforms.active().name}'s reply window has closed for this message (F16); it cannot be sent")
    old_post = (item["path"], item["sha256"]) if item["kind"] == "post" and decision == "edit" else None
    old_draft = (item.get("draft") or {}).get("draft")
    write_after = None
    if decision == "edit":
        if new_text is None:
            raise Refused("edit needs the new text (--file)")
        if item["kind"] == "reply":
            d = dict(item["draft"], draft=new_text.strip(), template="owner")
            probs = community.check_item(d, niche=niche) + community.check_source(d, item.get("source"))
            item = dict(item, sha256=community.item_sha(d), draft=d, text=d["draft"], problems=probs)
        else:
            probs = checker.check(new_text, regulated=niche) if item["kind"] == "post" else []
            item = dict(item, sha256=text_hash(new_text), text=new_text, problems=probs, review="pass")
        item["id"] = make_id(item["kind"], item["sha256"])
        if item["problems"]:
            raise Refused("checks fail on your edited text, nothing changed: " + "; ".join(item["problems"][:5]))
        write_after = new_text
    elif item["problems"]:
        raise Refused("checks fail, fix first: " + "; ".join(item["problems"][:5]))
    if decision == "yes" and item["kind"] in ("post", "plan") and item.get("review") != "pass":
        raise Refused("not reviewed yet, or the review rejected this version (only reviewed items can be approved; "
                      "an owner edit is his own version and needs no review)")
    media = ""
    if item["kind"] == "post":
        missing, media = media_state(ig, item["text"])
        if missing:
            raise Refused("media not in the edited inbox yet (INPUT/02_EDITED): " + ", ".join(missing))
    if write_after is not None:                                   # every check passed: now change the file
        backup = ig / "board" / "edits"
        stamp = t.strftime("%Y%m%dT%H%M%S")
        fpath, _, iid = item["path"].partition("#")
        f = ig / fpath
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, backup / f"{stamp}_{f.name}")
        journal.note(ig.parent, backup / f"{stamp}_{f.name}")
        if item["kind"] == "reply":
            if not community.replace_draft(f, iid, write_after.strip(), old_text=old_draft):
                raise Refused("the draft block was not found (the file changed): run list again")
        else:
            fileio.atomic_write_text(f, write_after)
            if file_hash(f) != item["sha256"]:
                raise Refused("the file could not be saved as given")
        journal.note(ig.parent, f)
    row = {"at": t.isoformat(timespec="seconds"), "id": item["id"], "kind": item["kind"], "path": item["path"],
           "sha256": item["sha256"], "media_sha256": media, "decision": "yes", "by": by,
           "expires_at": (plan_expiry(t) if item["kind"] == "plan" else t + VALID_FOR[item["kind"]]).isoformat(timespec="seconds"),
           "why": why[:300]}
    _write(ig, row)
    if old_post and old_post[1] != row["sha256"]:
        row["withdraw"] = request_withdraw(ig, old_post[0], old_post[1], f"owner edited it (new version {row['id']})", t)
    return row


# ---------- packs: one owner answer for a day's or a week's items, one ledger row per item ----------

def pack_keys(rel: str, text: str) -> list[str]:
    """The packs a post belongs to: its week (pack/<week>/...) and its day (pack/<week>/<date>/..., or the date of its
    'Publish at:' line)."""
    from smm_core import checker
    parts = rel.split("/")
    keys = [parts[1]] if len(parts) >= 3 and parts[0] == "pack" else []
    if len(parts) >= 4 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[2]):
        keys.append(parts[2])
    at = checker.field(text, "Publish at")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", at or "")
    if m and m.group(1) not in keys:
        keys.append(m.group(1))
    return keys


def pack_digest(its: list[dict], ig: Path | None = None) -> str:
    """The digest of exactly these versions AND their media bytes (VERIFY_YT B3: a video or thumbnail swapped between the
    list and the owner's yes gives a new pack id, so the old yes is refused)."""
    parts = []
    for i in its:
        media = media_state(ig, i.get("text", ""))[1] if ig is not None else ""
        parts.append(f"{i['sha256']}#{media}")
    return hashlib.sha256("|".join(sorted(parts)).encode()).hexdigest()[:8]


def media_digest(ig: Path, text: str) -> str:
    """8 hex of a post's media hashes as they are now (shown next to the item in list, so CUE shows what he approves)."""
    m = media_state(ig, text)[1]
    return hashlib.sha256(m.encode()).hexdigest()[:8] if m else ""


def pack_items(ig: Path, key: str, niche: str | None = None, now: datetime | None = None) -> tuple[str, list[dict]]:
    """(pack id, items) for a day (YYYY-MM-DD) or week (YYYY-Www) key: every ready, unanswered, unexpired post of that
    pack with its media present. The pack id carries the digest of exactly these versions."""
    key = key.strip()
    if not re.fullmatch(r"\d{4}-W\d{2}|\d{4}-\d{2}-\d{2}", key):
        raise Refused("pack key: a day YYYY-MM-DD or a week YYYY-Www")
    its = [i for i in pending(ig, niche, now) if i["kind"] == "post" and key in i.get("pack", [])
           and not i["expired"] and not i["missing_media"]]
    return f"PK-{key}-{pack_digest(its, ig)}", its


def decide_pack(ig: Path, pack_id: str, by: str, why: str = "", skip: list[str] | None = None,
                niche: str | None = None, now: datetime | None = None) -> list[dict]:
    """The owner's yes for a whole pack he was shown (pack id from pack_items). Refused when any item changed since
    (different digest). skip: item ids he left out (they stay pending for their own answer). One ledger row per item,
    each with its own sha256 and why 'pack <id>'."""
    m = re.fullmatch(r"PK-(\d{4}-W\d{2}|\d{4}-\d{2}-\d{2})-([0-9a-f]{8})", pack_id.strip())
    if not m:
        raise Refused("pack id looks like PK-2026-W52-1a2b3c4d (from: list --pack <day|week>)")
    pid, its = pack_items(ig, m.group(1), niche, now)
    if pid != pack_id.strip():
        raise Refused("the pack changed since it was listed (a post was edited, added, answered or expired): list it again")
    skip_u = {s.strip().upper() for s in (skip or []) if s.strip()}
    out = []
    for i in its:
        if i["id"].upper() in skip_u:
            continue
        out.append(decide(ig, i["id"], "yes", by=by, why=(f"pack {pack_id}" + (f": {why}" if why else ""))[:300],
                          niche=niche, now=now, item=i))
    if not out:
        raise Refused("nothing to approve in this pack")
    return out


def undo_pack(ig: Path, pack_id: str, by: str, why: str = "", now: datetime | None = None) -> list[dict]:
    """Take back a pack yes that is only part of a combined yes which could not be recorded for every team (D-32: all or
    nothing). Each of its posts that is not in Postiz yet gets a row that ends its yes at once (expires_at = now): it is
    not sent, and it is offered again for the owner's answer. Never touches a post already handed to Postiz."""
    from smm_core import publisher
    t = _now(now)
    led = ledger(ig)
    out = []
    for r in list(led.last.values()):
        if r.get("decision") == "yes" and r.get("kind") == "post" and (r.get("why") or "").startswith(f"pack {pack_id.strip()}") \
                and publisher.send_state(ig, r["sha256"]) not in ("queued", "stuck", "error"):
            row = {**r, "at": t.isoformat(timespec="seconds"), "by": by, "expires_at": t.isoformat(timespec="seconds"),
                   "why": (f"undone: {why}" if why else "undone")[:300]}
            _write(ig, row)
            out.append(row)
    return out


# ---------- readers for the senders and the report ----------

def approved(ig: Path, kind: str, now: datetime | None = None) -> list[dict]:
    """Valid yes rows of one kind (newest decision per sha, not expired), in ledger order."""
    led = ledger(ig)
    t = _now(now)
    out = [r for r in led.last.values() if r["kind"] == kind and led.valid_yes(r["sha256"], t)]
    order = {id(r): i for i, r in enumerate(led.rows)}
    return sorted(out, key=lambda r: order.get(id(r), 0))


def superseded(ig: Path, row: dict) -> bool:
    """True when a later decision exists for the same file at another version (the owner edited it, or a newer version
    was approved or refused): the old version's yes is history, not a 'changed after the yes' problem."""
    led = ledger(ig)
    idx = led.by_path.get(row.get("path", ""), [])
    mine = [i for i in idx if led.rows[i]["sha256"] == row["sha256"]]
    if not mine:
        return False
    return any(i > mine[-1] and led.rows[i]["sha256"] != row["sha256"] for i in idx)


def plan_pass(ig: Path, now: datetime | None = None) -> dict | None:
    """The yes for THIS week's plan: the newest plans/<P>_plan_*.md at its current sha, still valid. An older plan's yes
    never counts for a newer plan (the Sunday pass is tied to that plan file)."""
    plans = sorted(Path(ig).glob(f"plans/{_pfx()}_plan_*.md"))
    if not plans:
        return None
    return valid_yes(ig, file_hash(plans[-1]), now)


def plan_expiry(t: datetime) -> datetime:
    """A plan yes lasts until the next Sunday 10:00 account time, when the next plan is written; never less than 24 h (a plan
    approved on Sunday morning before 10:00 lasts until the following Sunday)."""
    loc = t.astimezone(fileio.TZ)
    days = (6 - loc.weekday()) % 7
    end = (loc + timedelta(days=days)).replace(hour=10, minute=0, second=0, microsecond=0)
    while end - loc < timedelta(hours=24):
        end += timedelta(days=7)
    return end.astimezone(timezone.utc)


def show_time(v: str) -> str:
    """A stored time as the owner reads it: account time, minute precision."""
    d = _t(v)
    return (d.astimezone(fileio.TZ).strftime("%Y-%m-%d %H:%M ") + fileio.TZ.tzname(d)) if d else v
