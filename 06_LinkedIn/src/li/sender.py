"""The LinkedIn REST API fallback sender (decision LD-04; skill li-24-publishing; job api-publish).

An exception to D-20 (Postiz is the one sender), used only for posts whose route is "api" (post_check.route: the
profile's platforms.linkedin.sender / page_sender is "api", or a poll with platforms.linkedin.polls "api"; Postiz has no
polls). One sender per post, never two (D-37). Same ledger and guards as every sender (smm_core.publisher.prepare with
sender="api": the checker, the owner's yes for this exact version, the host's own yes for a HOST post when the host is not
the owner, the guest's permission for a guest mention, media unchanged, media spec, PAUSE, the posting window, the yes
still valid at the slot), never twice (board/li_api_log.csv by sha256, published.csv `sending`, and the attempt ledger
`post:<sha>` shared with Postiz, D-35), refused inside an agent run.

The Posts API has no scheduling (LF-02: only lifecycleState PUBLISHED at create), so a post is created in the hourly
tick before its slot (at most 60 min early). Each post uses ITS author's token only (api.author_env): HOST with the
member token (`w_member_social`, Share on LinkedIn), PAGE with the Page token (Community Management API).

  text       POST /rest/posts {author, commentary, visibility PUBLIC, distribution MAIN_FEED, lifecycleState PUBLISHED}
  image      POST /rest/images?action=initializeUpload -> PUT bytes -> content.media.id (+ altText)
  multi_image  each image as above -> content.multiImage.images[]
  document   POST /rest/documents?action=initializeUpload -> PUT the PDF -> content.media {id, title}
  video      POST /rest/videos?action=initializeUpload (fileSizeBytes) -> PUT each 4 MB part (ETags in order) ->
             POST /rest/videos?action=finalizeUpload -> content.media {id, title}
  poll       content.poll {question, options[{text}], settings.duration ONE|THREE|SEVEN|FOURTEEN_DAYS}
Commentary is LinkedIn's "little text": reserved characters are escaped, '#Tag' becomes {hashtag|\\#|Tag}, a Page mention
stays @[Exact Name](urn:li:organization:<id>) (LF-08). After a lost answer nothing is ever sent again by itself (D-35):
a PAGE post is looked up on the Page (GET /rest/posts?q=author, needs r_organization_social); a HOST post cannot be
looked up (member posts are not readable by API, LF-09), so it is held for the owner at once (LQ-send-<sha8>: posted,
resend or drop).
"""
from __future__ import annotations

import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import approval, fileio, lost_answer, publisher

from li import api, post_check

LOG = "li_api_log.csv"
LOG_FIELDS = ["time", "path", "sha256", "author", "kind", "object_id", "scheduled_at", "status", "note"]
PUB_FIELDS = ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"]
WINDOW_BEFORE = timedelta(minutes=60)
RETRY_CAP = 3
PART = 4 * 1024 * 1024
OPEN = lost_answer.OPEN
LOOKUP_PAGES = 10
RESERVED = re.compile(r"([\\|{}@\[\]()<>#*_~])")
MENTION = re.compile(r"@\[[^\]]{1,100}\]\(urn:li:organization:\d{1,20}\)")
HASHTAG = re.compile(r"(?<![\w&])#(\w+)")
DECISIONS = ("posted", "resend", "drop")


def log(li: Path) -> Path:
    return Path(li) / "board" / LOG


def latest(li: Path) -> dict[str, dict]:
    out = {}
    for r in fileio.read_rows(log(li)):
        if r.get("kind") != "first_comment":
            out[r.get("sha256", "")] = r
    return out


def _key(sha: str) -> str:
    return lost_answer.post_key(sha)                 # one key for every sender: switching never resets it (V3 R6-M1)


def _owner_resend(r: dict) -> bool:
    n = str(r.get("note", ""))
    return r.get("status") == "owner_resend" or (n.startswith("owner (") and n.endswith("): resend"))


def failures(li: Path, sha: str) -> int:
    rows = [r for r in fileio.read_rows(log(li)) if r.get("sha256") == sha and r.get("kind") != "first_comment"]
    start = max((i + 1 for i, r in enumerate(rows) if _owner_resend(r)), default=0)
    return sum(1 for r in rows[start:] if r.get("status") == "failed")


# ---------- little text ----------

def little_text(text: str) -> str:
    """Escape LinkedIn's reserved characters (LF-08), keep Page mentions, turn #Tag into the hashtag template."""
    out, pos = [], 0
    for m in MENTION.finditer(text):
        out.append(_esc(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_esc(text[pos:]))
    return "".join(out)


def _esc(s: str) -> str:
    parts, pos = [], 0
    for m in HASHTAG.finditer(s):
        parts.append(RESERVED.sub(r"\\\1", s[pos:m.start()]))
        parts.append("{hashtag|\\#|" + m.group(1) + "}")
        pos = m.end()
    parts.append(RESERVED.sub(r"\\\1", s[pos:]))
    return "".join(parts)


def _norm(t: str) -> str:
    t = re.sub(r"\{hashtag\|\\?#\|(\w+)\}", r"#\1", t or "")
    t = re.sub(r"\\(.)", r"\1", t)
    return " ".join(t.split())[:300]


# ---------- one post ----------

def _upload(env: dict, kind: str, f: Path) -> dict:
    owner = env["URN"]
    if kind in ("image", "document"):
        ep = "images" if kind == "image" else "documents"
        r = api.call(env, "POST", f"{ep}?action=initializeUpload", body={"initializeUploadRequest": {"owner": owner}})
        if "error" in r:
            return r
        v = r.get("value") or {}
        up = api.put_bytes(env, v.get("uploadUrl", ""), Path(f).read_bytes())
        if "error" in up:
            return up
        return {"urn": v.get("image") or v.get("document") or ""}
    size = Path(f).stat().st_size
    r = api.call(env, "POST", "videos?action=initializeUpload",
                 body={"initializeUploadRequest": {"owner": owner, "fileSizeBytes": size, "uploadCaptions": False, "uploadThumbnail": False}})
    if "error" in r:
        return r
    v = r.get("value") or {}
    etags = []
    data = Path(f).read_bytes()
    for ins in v.get("uploadInstructions") or []:
        a, b = int(ins.get("firstByte", 0)), int(ins.get("lastByte", size - 1))
        up = api.put_bytes(env, ins.get("uploadUrl", ""), data[a:b + 1])
        if "error" in up:
            return up
        etags.append(up.get("_etag", ""))
    fin = api.call(env, "POST", "videos?action=finalizeUpload",
                   body={"finalizeUploadRequest": {"video": v.get("video", ""), "uploadToken": v.get("uploadToken", ""), "uploadedPartIds": etags}})
    if "error" in fin:
        return fin
    return {"urn": v.get("video", "")}


def body_for(env: dict, fields: dict, media_urns: list[str]) -> dict:
    kind = fields["kind"]
    b = {"author": env["URN"], "commentary": little_text(fields.get("description", "")), "visibility": "PUBLIC",
         "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
         "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    if kind == "image" and media_urns:
        b["content"] = {"media": {"id": media_urns[0], **({"altText": fields["alt_text"]} if fields.get("alt_text") else {})}}
    elif kind == "multi_image":
        b["content"] = {"multiImage": {"images": [{"id": u, **({"altText": fields["alt_text"]} if fields.get("alt_text") else {})} for u in media_urns]}}
    elif kind in ("document", "video") and media_urns:
        b["content"] = {"media": {"id": media_urns[0], "title": fields.get("title") or "Document"}}
    elif kind == "poll":
        pl = fields.get("poll") or {}
        b["content"] = {"poll": {"question": pl.get("question", ""), "options": [{"text": o} for o in pl.get("options", [])],
                                 "settings": {"duration": post_check.POLL_DAYS.get(str(pl.get("days")), "THREE_DAYS")}}}
    return b


def publish(env: dict, fields: dict, files: list[Path]) -> dict:
    """One post for env's author. Returns {"id": urn} or {"error", ...}; an error before the create call is a clean no."""
    kind = fields["kind"]
    urns = []
    if kind in ("image", "multi_image", "document", "video"):
        for f in files:
            u = _upload(env, "image" if kind in ("image", "multi_image") else kind, f)
            if "error" in u:
                return {**u, "before_create": True}              # nothing was posted: an upload is not a post
            urns.append(u["urn"])
    r = api.call(env, "POST", "posts", body=body_for(env, fields, urns))
    if "error" in r:
        return r
    return {"id": r.get("id", "")}


def first_comment(env: dict, post_urn: str, text: str) -> dict:
    """The one optional first comment by the SAME author (LP-13), after the post exists. Never retried."""
    return api.call(env, "POST", f"socialActions/{api.urn_q(post_urn)}/comments",
                    body={"actor": env["URN"], "object": post_urn, "message": {"text": text}})


def lookup(env: dict, fields: dict, since: datetime, exclude: set | None = None) -> tuple[str, str]:
    """Is our post on LinkedIn? ("found", urn), ("absent", "") after a clean complete read, or ("error", why). A HOST post
    cannot be read back by API (LF-09): always "error" (fail closed: never 'not there')."""
    if env.get("AUTHOR") != "page":
        return "error", "a member (host) post cannot be read by API (r_member_social is closed, LF-09): the owner checks"
    want = _norm(little_text(fields.get("description", "")))
    if not want:
        return "error", "no commentary to look up"
    start = 0
    for _ in range(LOOKUP_PAGES):
        r = api.get(env, "posts", {"q": "author", "author": env["URN"], "count": 50, "start": start, "sortBy": "CREATED"})
        if "error" in r:
            return "error", str(r["error"])[:120]
        els = r.get("elements") or []
        older = False
        for x in els:
            t = x.get("createdAt") or x.get("publishedAt")
            ct = datetime.fromtimestamp(int(t) / 1000, timezone.utc) if str(t).isdigit() else None
            if _norm(x.get("commentary", "")) == want and (ct is None or ct >= since - timedelta(minutes=10)) \
                    and str(x.get("id", "")) not in (exclude or set()):
                return "found", str(x.get("id", ""))
            older = older or (ct is not None and ct < since - timedelta(hours=1))
        total = int((r.get("paging") or {}).get("total") or 0)
        if older or len(els) < 50 or (total and start + 50 >= total):
            return "absent", ""
        start += 50
    return "error", f"more than {LOOKUP_PAGES} pages: lookup incomplete"


def send_due(root: Path, account: str, niche: str | None, now: datetime | None = None, dry: bool = False) -> list[str]:
    li = Path(root) / "accounts" / account / "linkedin"
    now = (now or fileio.utcnow()).astimezone(timezone.utc)
    if (li / "board" / "PAUSE").exists():
        return ["PAUSE: nothing is sent (D-06)"]
    if os.environ.get("SMM_AGENT_RUN"):
        return ["REFUSED inside an agent run: only Python sends, after the owner's yes"]
    env0 = api.load_env(root, account)
    done = latest(li)
    if dry:                                                   # a dry run sends each version once too
        done = {**done, **{r.get("sha256", ""): dict(r, status="dry-run") for r in fileio.read_rows(li / "board" / "published_dryrun.csv")}}
    notes: list[str] = []
    for row in approval.approved(li, "post", now):
        sha = row["sha256"]
        post = li / row["path"]
        if not post.is_file():
            continue
        text = post.read_text(encoding="utf-8")
        if post_check.route(text) != "api":
            continue                                              # Postiz or the owner sends it (one sender, D-37)
        last = done.get(sha, {})
        if last.get("status") in ("sent", "dry-run", "dropped", "held"):
            continue
        fields0 = post_check.sender_fields(text)
        env = api.author_env(env0, fields0["author"])
        if last.get("status") in OPEN:
            note = _resolve(env, li, row, last, now)
            if note:
                notes.append(note)
            continue
        led = lost_answer.ledger_state(li, _key(sha))
        if led in ("sent", "dropped"):
            continue
        if led == "unknown":
            notes.append(_hold(li, row, fields0, now, "the attempt ledger has a try with no result in the sender log"))
            continue
        if failures(li, sha) >= RETRY_CAP:
            continue
        if lost_answer.auto_blocked([r for r in fileio.read_rows(log(li)) if r.get("sha256") == sha]):
            continue
        if not dry and not api.ready(env0, fields0["author"]):
            notes.append(f"{row['id']}: NEED LI_TOKEN: no {fields0['author'].upper()} token and URN in .env "
                         f"({'LI_MEMBER_TOKEN, LI_MEMBER_URN' if fields0['author'] == 'host' else 'LI_ORG_TOKEN, LI_ORG_URN'})")
            continue
        r = publisher.prepare(li, post, niche, now, check_sent=True, strict_media=not dry, dry=dry, jit=False, sender="api")
        if not r.ok:
            if not r.reason.startswith(("already sent", publisher.WAIT_JIT, publisher.ROUTED)):
                notes.append(f"{row['id']}: {r.reason[:160]}")
            continue
        p = r.payload
        slot = fileio.parse_time(p["scheduled_at"]) if p["scheduled_at"] else now + timedelta(minutes=30)
        if slot - now > WINDOW_BEFORE:
            continue                                  # no API scheduling (LF-02): created in the hour before its slot
        rel = post.relative_to(li).as_posix()
        fields = p["platform_fields"]
        base = {"time": now.isoformat(timespec="seconds"), "path": rel, "sha256": sha, "author": fields["author"], "kind": fields["kind"],
                "scheduled_at": slot.isoformat(timespec="minutes")}
        if dry:
            fileio.append_row(li / "board" / "li_api_dryrun.csv", LOG_FIELDS, dict(base, status="dry-run", note="no network"))
            fileio.append_row(li / "board" / "published_dryrun.csv", ["time", "path", "sha256", "mode", "scheduled_at", "note"],
                              {"time": base["time"], "path": rel, "sha256": sha, "mode": "dry-run", "scheduled_at": base["scheduled_at"],
                               "note": "dry run: the REST fallback (nothing sent)"})
            notes.append(f"{row['id']}: dry run ({fields['author'].upper()} {fields['kind']} at {base['scheduled_at']})")
            continue
        if not done.get(sha) and fields["author"] == "page":       # no record at all (a restored backup?): look first
            others = {x.get("object_id", "") for x in fileio.read_rows(log(li)) if x.get("sha256") != sha and x.get("object_id")}
            since = fileio.parse_time(row.get("at", "")) or now - timedelta(days=2)
            st0, oid0 = lookup(env, fields, since, others)
            if st0 == "found":
                lost_answer.record(li, _key(sha), "li-api", "sent", f"found {oid0} before a first create", now)
                fileio.append_row(log(li), LOG_FIELDS, dict(base, status="sent", object_id=oid0, note="already on LinkedIn: not sent again"))
                _pub(li, base, sha, "published", f"li:{oid0}", "found on the Page")
                notes.append(f"{row['id']}: already on the Page ({oid0}): recorded, not sent again")
                continue
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="sending"))
        _pub(li, base, sha, "sending", "", "linkedin rest api")
        lost_answer.record(li, _key(sha), "li-api", "start", f"{fields['author']} {fields['kind']}", now)
        res = publish(env, fields, [Path(x) for x in p["media_files"]])
        if "error" in res and api.unsure(res) and not res.get("before_create"):
            lost_answer.record(li, _key(sha), "li-api", "lost", res["error"][:100], now)
            fileio.append_row(log(li), LOG_FIELDS, dict(base, status="unsure", note=res["error"][:150]))
            notes.append(f"{row['id']}: no clear answer from LinkedIn ({res['error'][:80]}): never resent blindly")
            continue
        if "error" in res:
            lost_answer.record(li, _key(sha), "li-api", "refused", res["error"][:100], now)
            fileio.append_row(log(li), LOG_FIELDS, dict(base, status="failed", note=res["error"][:150]))
            _pub(li, base, sha, "failed", "", res["error"][:150])
            notes.append(f"{row['id']}: LinkedIn refused: {res['error'][:120]}")
            if api.token_dead(res["error"]):
                raise SystemExit(f"BLOCKED token_expired: {res['error'][:150]}")
            continue
        oid = str(res.get("id") or "")
        lost_answer.record(li, _key(sha), "li-api", "sent", oid, now)
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="sent", object_id=oid))
        _pub(li, base, sha, "published", f"li:{oid}", f"linkedin rest api {fields['author']} {fields['kind']} {oid}")
        notes.append(f"{row['id']}: sent {fields['author'].upper()} {fields['kind']} {oid}")
        if fields.get("first_comment") and oid:
            c = first_comment(env, oid, fields["first_comment"])
            fileio.append_row(log(li), LOG_FIELDS, dict(base, kind="first_comment", object_id=str(c.get("id", "")),
                                                        status="sent" if "error" not in c else "failed",
                                                        note=(c.get("error") or "")[:150] + " (never retried)"))
    return notes


def _pub(li: Path, base: dict, sha: str, mode: str, pid: str, note: str) -> None:
    fileio.append_row(li / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": base["path"], "sha256": sha, "mode": mode,
                                                                   "scheduled_at": base["scheduled_at"], "postiz_post_id": pid, "note": note})


def _resolve(env: dict, li: Path, row: dict, last: dict, now: datetime) -> str:
    """A send whose answer was lost: only the lookup is retried (PAGE), with backoff; a HOST post is held at once."""
    sha = last.get("sha256", "")
    rows = [r for r in fileio.read_rows(log(li)) if r.get("sha256") == sha and r.get("kind") != "first_comment"]
    due, done, first = lost_answer.state(rows, now)
    if not due:
        return ""
    base = {k: last.get(k, "") for k in ("path", "sha256", "author", "kind", "scheduled_at")}
    base["time"] = now.isoformat(timespec="seconds")
    try:
        fields = post_check.sender_fields((li / row["path"]).read_text(encoding="utf-8"))
    except OSError:
        fields = {}
    state, val = lookup(env, fields, first) if fields else ("error", "post file gone")
    if state == "found":
        lost_answer.record(li, _key(sha), "li-api", "sent", f"found {val}", now)
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="sent", object_id=val, note="found on LinkedIn after a lost answer"))
        _pub(li, base, sha, "published", f"li:{val}", "found after a lost answer")
        return f"{row['id']}: found on LinkedIn after a lost answer ({val}): recorded, not sent again"
    why = val if state == "error" else "not found on the Page (no proof: never resent by itself, D-35)"
    if env.get("AUTHOR") != "page" or lost_answer.after_unclear(done) == "held":
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="held", note=f"owner decides: {why}"[:150]))
        return f"{row['id']}: HELD for the owner ({why[:80]}); never resent by itself"
    fileio.append_row(log(li), LOG_FIELDS, dict(base, status="checking", note=f"unknown, checking: {why}"[:150]))
    return f"{row['id']}: unknown, checking ({why[:80]}); lookup {done + 1} of {lost_answer.CAP}, never resent meanwhile"


def _hold(li: Path, row: dict, fields: dict, now: datetime, why: str) -> str:
    fileio.append_row(log(li), LOG_FIELDS, {"time": now.isoformat(timespec="seconds"), "path": row["path"], "sha256": row["sha256"],
                                            "author": fields.get("author", ""), "kind": fields.get("kind", ""), "status": "held",
                                            "note": f"owner decides: {why}"})
    return f"{row['id']}: HELD for the owner: {why}; never sent by itself"


def held(li: Path) -> list[dict]:
    return [{"qid": f"LQ-send-{sha[:8]}", "path": r.get("path", ""), "sha256": sha, "author": r.get("author", ""), "kind": r.get("kind", ""),
             "note": r.get("note", "")} for sha, r in latest(li).items() if r.get("status") == "held" and not lost_answer.decided(li, _key(sha))]


def owner_decides(li: Path, sha: str, text: str, by: str, now: datetime | None = None) -> str:
    """The owner's exact word for a held post: posted (recorded as sent), resend (one more try) or drop (never sent).
    Any other text raises ValueError: no decision (V3)."""
    now = now or fileio.utcnow()
    last = latest(li).get(sha)
    if not last or last.get("status") != "held":
        raise KeyError(sha)
    word = (text or "").strip().lower()
    if word not in DECISIONS:
        raise ValueError(f"answer exactly one of: {' | '.join(DECISIONS)}")
    base = {k: last.get(k, "") for k in ("path", "sha256", "author", "kind", "scheduled_at", "object_id")}
    base["time"] = now.isoformat(timespec="seconds")
    lost_answer.record(li, _key(sha), "owner", {"resend": "owner_resend", "posted": "owner_posted"}.get(word, "owner_drop"), by, now)
    if word == "resend":
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="owner_resend", note=f"owner ({by}): resend"))
        _pub(li, base, sha, "owner_resend", "", "owner: not on LinkedIn, resend this version")
        return "resend"
    if word == "posted":
        fileio.append_row(log(li), LOG_FIELDS, dict(base, status="sent", note=f"owner ({by}): it is on LinkedIn"))
        _pub(li, base, sha, "published", "", "owner confirmed")
        return "posted"
    fileio.append_row(log(li), LOG_FIELDS, dict(base, status="dropped", note=f"owner ({by}): drop"))
    _pub(li, base, sha, "owner_dropped", "", "owner: dropped (never sent again)")
    return "dropped"


def stuck(li: Path) -> list[str]:
    out = []
    for sha, r in latest(li).items():
        who = (r.get("author") or "").upper()
        if r.get("status") == "held":
            out.append(f"{r.get('path')} ({who}): LinkedIn gave no clear answer: look at the {'profile' if who == 'HOST' else 'Page'} and answer LQ-send-{sha[:8]}")
        elif r.get("status") in OPEN:
            out.append(f"{r.get('path')} ({who}): a LinkedIn API send got no clear answer: being checked (never resent blindly)")
        elif r.get("status") == "failed" and failures(li, sha) >= RETRY_CAP:
            out.append(f"{r.get('path')} ({who}): LinkedIn refused it {RETRY_CAP} times: {r.get('note', '')[:80]}")
    return out
