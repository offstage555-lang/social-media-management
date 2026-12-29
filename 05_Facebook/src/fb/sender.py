"""The Graph API fallback sender (decision FD-07; skill fb-22-publishing; job api-publish).

An exception to D-20 (Postiz is the one sender), used ONLY when the profile's platforms.facebook.sender is "api" (the
owner's choice at onboarding). Same ledger, same guards (smm_core.publisher.prepare: checker, the owner's yes for this
exact version, media unchanged, media spec, PAUSE, the posting window, the yes still valid at the slot), never twice
(board/fb_api_log.csv by sha256, and the engine's one-post-per-media rule), refused inside an agent run.

Edges (rules/PLATFORM_FACTS.md FF-01..FF-06):
  text    POST /{page}/feed {message, link?, published:false, scheduled_publish_time} (10 min to 30 days ahead: FF-01, Meta's docs say 75 or 30)
  photo   POST /{page}/photos multipart {source, caption, published:false, scheduled_publish_time}
  album   each photo POST /{page}/photos {published:false, temporary:true}, then /{page}/feed {attached_media, scheduled}
  video   POST /{page}/videos on graph-video (multipart {source, description, title, published:false, scheduled_publish_time})
  reel    POST /{page}/video_reels upload_phase=start -> rupload the bytes -> upload_phase=finish video_state=PUBLISHED
          (3-90 s; no documented scheduling: sent in the hour before its slot)
  story   POST /{page}/video_stories (start, rupload, finish) or /{page}/photo_stories (an unpublished photo id): no
          scheduling, sent in the hour before its slot
Feed, photo, album and video posts are handed to Facebook as soon as they are approved and their slot is 10 min to
30 days ahead (Facebook publishes them; the PC may sleep). Reels and stories wait for the hour before their slot.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import approval, fileio, lost_answer, publisher

from fb import api, post_check

LOG = "fb_api_log.csv"
LOG_FIELDS = ["time", "path", "sha256", "kind", "object_id", "scheduled_at", "status", "note"]
PUB_FIELDS = ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"]
SCHEDULE_MIN, SCHEDULE_MAX = timedelta(minutes=10), timedelta(days=30)   # FF-01 strict reading (V3 C-9)
NOW_KINDS = ("reel", "story")
WINDOW_BEFORE = timedelta(minutes=60)
RETRY_CAP = 3


def log(fb: Path) -> Path:
    return Path(fb) / "board" / LOG


def latest(fb: Path) -> dict[str, dict]:
    out = {}
    for r in fileio.read_rows(log(fb)):
        out[r.get("sha256", "")] = r
    return out


def failures(fb: Path, sha: str) -> int:
    """Clean refusals since the owner's last resend (his resend is its own counter, never blocked by this cap: R5-3)."""
    rows = [r for r in fileio.read_rows(log(fb)) if r.get("sha256") == sha]
    start = max((i + 1 for i, r in enumerate(rows) if _owner_resend(r)), default=0)
    return sum(1 for r in rows[start:] if r.get("status") == "failed" and not _owner_resend(r))


def _owner_resend(r: dict) -> bool:
    n = str(r.get("note", ""))
    return r.get("status") == "owner_resend" or (n.startswith("owner (") and n.endswith("): resend"))


def _key(sha: str) -> str:
    return lost_answer.post_key(sha)          # the same key as Postiz: switching the sender never resets it (R6-M1)


REELS_PER_24H = 30         # FF-03: the Reels Publishing API allows 30 reels per Page per rolling 24 h (VERIFY_FB L7)


def reels_24h(fb: Path, now: datetime) -> int:
    """Reels this Page sent (or may have sent) through the API in the rolling 24 h before now."""
    n = 0
    for r in fileio.read_rows(log(fb)):
        t = fileio.parse_time(r.get("time", ""))
        if r.get("kind") == "reel" and r.get("status") in ("sent", *OPEN, "held") and t and now - timedelta(hours=24) < t <= now:
            n += 1
    return n


def _ts(d: datetime) -> int:
    return int(d.astimezone(timezone.utc).timestamp())


def _schedule(slot: datetime, now: datetime) -> dict:
    return {"published": "false", "scheduled_publish_time": str(_ts(slot))} if slot - now >= SCHEDULE_MIN else {}


def _mark_ai(env: dict, r: dict, ai: dict) -> dict:
    """Feed posts (text, album) get Meta's AI label by a POST to the new post after it is made, as Postiz does
    (facebook.provider.ts markAsAiGenerated; VERIFY_FB L1). The post exists either way: a failed label is a note, never
    a resend."""
    if "error" in r or not ai or not r.get("id"):
        return r
    m = api.call(env, "POST", str(r["id"]), body={"is_ai_generated": True})
    return {**r, "note": "AI label failed: " + str(m["error"])[:120]} if "error" in m else r


def publish(env: dict, kind: str, fields: dict, files: list[Path], slot: datetime, now: datetime) -> dict:
    """One post through the Graph API. Returns {"id": ...} or {"error": ...}."""
    page = env[api.PAGE_KEY]
    sched = _schedule(slot, now) if kind not in NOW_KINDS else {}
    ai = {"is_ai_generated": "true"} if fields.get("made_with_ai") else {}       # Meta's AI label on the Page post (FC-05)
    if kind == "text":
        body = {"message": fields["description"], **({"link": fields["link"]} if fields.get("link") else {})}
        if fields.get("background"):
            body["text_format_preset_id"] = fields["background"]
        if sched:
            body.update(published=False, scheduled_publish_time=int(sched["scheduled_publish_time"]))
        return _mark_ai(env, api.call(env, "POST", f"{page}/feed", body=body), ai)
    if kind == "photo":
        return api.upload_multipart(env, f"{page}/photos", {"caption": fields["description"], **sched, **ai}, files[0])
    if kind == "album":
        ids = []
        for f in files:
            r = api.upload_multipart(env, f"{page}/photos", {"published": "false", "temporary": "true" if sched else "false"}, f)
            if "error" in r:
                return r
            ids.append({"media_fbid": r.get("id", "")})
        body = {"message": fields["description"], "attached_media": ids}
        if sched:
            body.update(published=False, scheduled_publish_time=int(sched["scheduled_publish_time"]))
        return _mark_ai(env, api.call(env, "POST", f"{page}/feed", body=body), ai)
    if kind == "video":
        extra = {"description": fields["description"], **({"title": fields["title"]} if fields.get("title") else {}), **sched, **ai}
        return api.upload_multipart(env, f"{page}/videos", extra, files[0], kind="video")
    if kind == "reel":
        r = api.call(env, "POST", f"{page}/video_reels", {"upload_phase": "start"})
        if "error" in r:
            return r
        vid = r.get("video_id", "")
        up = api.rupload(env, vid, files[0])
        if "error" in up:
            return {**up, "video_id": vid}
        fin = api.call(env, "POST", f"{page}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED"},
                       body={"description": fields["description"], **({"is_ai_generated": True} if ai else {})})      # the caption in the JSON body, never in the URL
        return {**fin, "video_id": vid} if "error" in fin else {"id": vid}
    if kind == "story":
        f = files[0]
        if f.suffix.lower() in (".mp4", ".mov", ".m4v"):
            r = api.call(env, "POST", f"{page}/video_stories", {"upload_phase": "start"})
            if "error" in r:
                return r
            vid = r.get("video_id", "")
            up = api.rupload(env, vid, f)
            if "error" in up:
                return up
            fin = api.call(env, "POST", f"{page}/video_stories", {"upload_phase": "finish", "video_id": vid},
                           body={"is_ai_generated": True} if ai else None)
            return fin if "error" in fin else {"id": fin.get("post_id") or vid}
        ph = api.upload_multipart(env, f"{page}/photos", {"published": "false"}, f)
        if "error" in ph:
            return ph
        fin = api.call(env, "POST", f"{page}/photo_stories", {"photo_id": ph.get("id", "")},
                       body={"is_ai_generated": True} if ai else None)
        return fin if "error" in fin else {"id": fin.get("post_id") or ph.get("id", "")}
    return {"error": f"unknown kind {kind}"}


def send_due(root: Path, account: str, niche: str | None, now: datetime | None = None, dry: bool = False) -> list[str]:
    fb = Path(root) / "accounts" / account / "facebook"
    now = (now or fileio.utcnow()).astimezone(timezone.utc)
    if (fb / "board" / "PAUSE").exists():
        return ["PAUSE: nothing is sent (D-06)"]
    if os.environ.get("SMM_AGENT_RUN"):
        return ["REFUSED inside an agent run: only Python sends, after the owner's yes"]
    env = api.load_env(root, account)
    if not dry and not api.ready(env):
        raise SystemExit("NEED FB_TOKEN: no Facebook Page token in .env (FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN)")
    done = latest(fb)
    notes: list[str] = []
    for row in approval.approved(fb, "post", now):
        sha = row["sha256"]
        last = done.get(sha, {})
        if last.get("status") in ("sent", "dry-run", "dropped", "held"):
            continue                                              # held: the owner decides (FQ-send-..., CUE To do)
        if last.get("status") in OPEN:                            # the answer was lost or the run stopped mid-call (H1)
            note = _resolve(env, fb, row, last, now)
            if note:
                notes.append(note)
            continue
        led = lost_answer.ledger_state(fb, _key(sha))            # V3 R5-M1: the second record decides when the log
        if led in ("sent", "dropped"):                            # is missing, short or rewritten
            continue
        if led == "unknown":                                      # an attempt with no known result: never by itself
            notes.append(_hold_from_ledger(fb, row, now))
            continue
        if failures(fb, sha) >= RETRY_CAP:
            continue
        if lost_answer.auto_blocked([r for r in fileio.read_rows(log(fb)) if r.get("sha256") == sha]):
            continue                                              # V3 R4 hard cap: after a lost answer, never by itself
        post = fb / row["path"]
        if not post.is_file():
            continue
        r = publisher.prepare(fb, post, niche, now, check_sent=True, strict_media=not dry, dry=dry, jit=False)
        if not r.ok:
            if not r.reason.startswith(("already sent", publisher.WAIT_JIT)):
                notes.append(f"{row['id']}: {r.reason[:160]}")
            continue
        p = r.payload
        slot = fileio.parse_time(p["scheduled_at"]) if p["scheduled_at"] else now + timedelta(minutes=30)
        kind = p["platform_fields"]["kind"]
        if slot - now > SCHEDULE_MAX:
            continue
        if kind in NOW_KINDS and slot - now > WINDOW_BEFORE:
            continue                                  # reels and stories: the hour before the slot
        if kind == "reel" and reels_24h(fb, now) >= REELS_PER_24H:
            notes.append(f"{row['id']}: held: {REELS_PER_24H} API Reels in the last 24 h (FF-03); sent on a later tick")
            continue
        rel = post.relative_to(fb).as_posix()
        base = {"time": now.isoformat(timespec="seconds"), "path": rel, "sha256": sha, "kind": kind,
                "scheduled_at": slot.isoformat(timespec="minutes")}
        if dry:
            fileio.append_row(fb / "board" / "fb_api_dryrun.csv", LOG_FIELDS, dict(base, status="dry-run", note="no network"))
            notes.append(f"{row['id']}: dry run ({kind} at {base['scheduled_at']})")
            continue
        if kind in ("text", "photo", "album", "video") and not done.get(sha):      # V3 R6-L2: no record at all (a restored
            since = fileio.parse_time(row.get("at", "")) or now - timedelta(days=2)  # old backup?): look on the Page first
            others = {r.get("object_id", "") for r in fileio.read_rows(log(fb)) if r.get("sha256") != sha and r.get("object_id")}
            others |= {r.get("postiz_post_id", "")[3:] for r in fileio.read_rows(fb / "board" / "published.csv")
                       if r.get("sha256") != sha and str(r.get("postiz_post_id", "")).startswith("fb:")}
            st0, oid0 = lookup(env, kind, p["platform_fields"], since, max_pages=FIRST_LOOKUP_PAGES, exclude=others)   # R7-3/R8-3
            if st0 == "found":
                lost_answer.record(fb, _key(sha), "fb-graph", "sent", f"found {oid0} before a first create", now)
                fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="sent", object_id=oid0, note="already on the Page: not sent again"))
                fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": rel, "sha256": sha,
                                                                               "mode": "queue", "scheduled_at": base["scheduled_at"],
                                                                               "postiz_post_id": f"fb:{oid0}", "note": "found on the Page"})
                notes.append(f"{row['id']}: already on the Page ({oid0}): recorded, not sent again")
                continue
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="sending"))       # first: a crash never sends twice
        fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": rel, "sha256": sha, "mode": "sending",
                                                                       "scheduled_at": base["scheduled_at"], "postiz_post_id": "", "note": "graph api"})
        lost_answer.record(fb, _key(sha), "fb-graph", "start", kind, now)
        res = publish(env, kind, p["platform_fields"], [Path(x) for x in p["media_files"]], slot, now)
        if "error" in res and api.unsure(res):                     # maybe made: looked up at the next run, never resent blindly
            lost_answer.record(fb, _key(sha), "fb-graph", "lost", res["error"][:100], now)
            fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="unsure", object_id=str(res.get("video_id") or ""), note=res["error"][:150]))
            notes.append(f"{row['id']}: no clear answer from Facebook ({res['error'][:80]}): looked up before any new try")
            continue
        if "error" in res:
            lost_answer.record(fb, _key(sha), "fb-graph", "refused", res["error"][:100], now)
            fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="failed", note=res["error"][:150]))
            fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": rel, "sha256": sha, "mode": "failed",
                                                                           "scheduled_at": base["scheduled_at"], "postiz_post_id": "", "note": res["error"][:150]})
            notes.append(f"{row['id']}: Facebook refused: {res['error'][:120]}")
            if api.token_dead(res["error"]):
                raise SystemExit(f"BLOCKED token_expired: {res['error'][:150]}")
            continue
        oid = str(res.get("id") or res.get("post_id") or "")
        lost_answer.record(fb, _key(sha), "fb-graph", "sent", oid, now)
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="sent", object_id=oid, note=str(res.get("note") or "")[:150]))
        fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": rel, "sha256": sha,
                                                                       "mode": "published" if kind in NOW_KINDS else "queue",
                                                                       "scheduled_at": base["scheduled_at"], "postiz_post_id": f"fb:{oid}",
                                                                       "note": f"graph api {kind} {oid}"})
        notes.append(f"{row['id']}: sent {kind} {oid}" + (f" ({res['note']})" if res.get("note") else ""))
    return notes


def _norm(t: str) -> str:
    return " ".join((t or "").split())[:200]


OPEN = lost_answer.OPEN                       # may be on the Page: only looked up, never resent (VERIFY_FB R2-H1)
LOOKUP_CAP = lost_answer.CAP                  # failed or unclear lookups before the post is held for the owner
FIRST_LOOKUP_PAGES = 2                        # before a first send: the newest 200 posts since the yes, no more (R7-3)
LOOKUP_PAGES = 30                             # up to 3000 posts per list; a longer list is 'unknown', never 'absent'


def lookup(env: dict, kind: str, fields: dict, since: datetime, object_id: str = "", max_pages: int | None = None,
           exclude: set | None = None) -> tuple[str, str]:
    """Is our post on the Page? ("found", id), ("absent", "") after a clean, complete lookup, or ("error", why) when
    any lookup call failed or was refused (FAIL CLOSED: an error is never 'not there', VERIFY_FB R2-H1).
    Text, photo and album: /published_posts and /scheduled_posts by the exact message. Reels with a known video id:
    GET /{video id} (published or publishing counts as found; anything else is unclear = error). Videos: /videos by
    description. Stories cannot be looked up (error: the owner checks)."""
    page = env[api.PAGE_KEY]
    want = _norm(fields.get("description", ""))
    if kind == "story":
        return "error", "a story cannot be looked up"
    if kind == "reel":
        if not object_id:
            return "error", "no reel id was recorded"
        v = api.get(env, object_id, {"fields": "id,published,status"})
        if "error" in v:
            return "error", str(v["error"])[:120]
        st = v.get("status") or {}
        phase = str((st.get("publishing_phase") or {}).get("status", "")).lower()
        if v.get("published") is True or phase in ("complete", "in_progress"):
            return "found", str(v.get("id") or object_id)
        return "error", f"reel {object_id} exists but is not published ({phase or st.get('video_status', '?')})"
    if not want:
        return "error", "no caption to look up"
    edges = [("videos", "description")] if kind == "video" else [("published_posts", "message"), ("scheduled_posts", "message")]
    for edge, key in edges:
        complete = False
        for pg in api.pages(env, f"{page}/{edge}", {"fields": f"id,{key},created_time", "limit": 100}, max_pages or LOOKUP_PAGES):
            if "error" in pg:
                return "error", f"{edge}: {str(pg['error'])[:100]}"
            older = False
            for x in pg.get("data", []):
                t = fileio.parse_time(x.get("created_time", ""))
                if _norm(x.get(key, "")) == want and (t is None or t >= since - timedelta(minutes=10)) \
                        and str(x.get("id", "")) not in (exclude or set()):       # another version's post (R8-3)
                    return "found", str(x.get("id", ""))
                older = older or (edge != "scheduled_posts" and t is not None and t < since - timedelta(hours=1))
            paging = pg.get("paging") or {}
            if older or not paging.get("next"):     # the rest is older than our first try, or there is no next page
                complete = True
                break
        if not complete:                              # V3 M4: a list we could not read to its end is no proof
            return "error", f"{edge}: more than {LOOKUP_PAGES} pages, lookup incomplete"
    return "absent", ""


def _resolve(env: dict, fb: Path, row: dict, last: dict, now: datetime) -> str:
    """A send whose answer was lost (or that stopped mid-call). Only the LOOKUP is ever retried, with backoff:
      found                          -> recorded as sent (never sent again)
      lookup failed / refused / unclear -> 'checking'; after LOOKUP_CAP lookups -> 'held' for the owner (CUE To do and
                                        question FQ-send-<sha8>; he says posted, resend or drop)
      clean and empty                -> also no proof (V3 R4): 'checking', then 'held'
    Nothing is ever resent automatically after a lost answer: unless found, it ends 'held' for the owner (posted,
    resend or drop); his resend allows exactly one more attempt."""
    sha = last.get("sha256", "")
    rows = [r for r in fileio.read_rows(log(fb)) if r.get("sha256") == sha]
    due, done, first = lost_answer.state(rows, now)
    if not due:
        return ""                                        # backoff: the next lookup is not due yet
    hist = lost_answer.since_open(rows)
    base = {k: last.get(k, "") for k in ("path", "sha256", "kind", "scheduled_at")}
    base["time"] = now.isoformat(timespec="seconds")
    kind = last.get("kind", "")
    oid0 = next((r.get("object_id") for r in reversed(hist) if r.get("object_id")), "")
    try:
        fields = post_check.sender_fields((fb / row["path"]).read_text(encoding="utf-8"))
    except OSError:
        fields = {}
    state, val = lookup(env, kind, fields, first, oid0) if fields or kind == "reel" else ("error", "post file gone")
    if state == "found":
        lost_answer.record(fb, _key(sha), "fb-graph", "sent", f"found {val}", now)
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="sent", object_id=val, note="found on the Page after a lost answer"))
        fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": base["path"], "sha256": sha,
                                                                       "mode": "published" if kind in NOW_KINDS else "queue",
                                                                       "scheduled_at": base["scheduled_at"], "postiz_post_id": f"fb:{val}",
                                                                       "note": f"graph api {kind} {val} (found)"})
        return f"{row['id']}: found on the Page after a lost answer ({val}): recorded, not sent again"
    why = val if state == "error" else "not found on the Page (no proof: it may still appear; never resent by itself, V3 R4)"
    if lost_answer.after_unclear(done) == "held":
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="held", object_id=oid0, note=f"owner decides: {why}"[:150]))
        return f"{row['id']}: HELD for the owner: no clear answer and no clear lookup ({why[:80]}); never resent by itself"
    fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="checking", object_id=oid0, note=f"unknown, checking: {why}"[:150]))
    return f"{row['id']}: unknown, checking ({why[:80]}); lookup {done + 1} of {LOOKUP_CAP}, never resent meanwhile"


def _hold_from_ledger(fb: Path, row: dict, now: datetime) -> str:
    """The attempt ledger has a send with no known result while the sender log says nothing (deleted, cut, rewritten):
    unknown -> held for the owner (FQ-send-...), never 'not sent' (V3 R5-M1)."""
    sha = row["sha256"]
    try:
        kind = post_check.fields((fb / row["path"]).read_text(encoding="utf-8"))["Kind"]
    except OSError:
        kind = ""
    fileio.append_row(log(fb), LOG_FIELDS, {"time": now.isoformat(timespec="seconds"), "path": row["path"], "sha256": sha,
                                            "kind": kind, "status": "held",
                                            "note": "owner decides: the attempt ledger has a try with no result in the sender log"})
    return f"{row['id']}: HELD for the owner: a send attempt with no known result (sender log missing or cut); never sent by itself"


def held(fb: Path) -> list[dict]:
    """Posts held for the owner after a lost answer: [{"qid", "path", "sha256", "kind", "note"}]."""
    return [{"qid": f"FQ-send-{sha[:8]}", "path": r.get("path", ""), "sha256": sha, "kind": r.get("kind", ""), "note": r.get("note", "")}
            for sha, r in latest(fb).items() if r.get("status") == "held" and not lost_answer.decided(fb, _key(sha))]


DECISIONS = ("posted", "resend", "drop")      # the owner's exact word for a held post (V3: never free text)


def owner_decides(fb: Path, sha: str, text: str, by: str, now: datetime | None = None) -> str:
    """The owner's exact word for a held post: posted (recorded as sent), resend (one more try) or drop (never sent).
    Any other text raises ValueError: no decision, the post stays held and he is asked again (V3 C-1)."""
    now = now or fileio.utcnow()
    last = latest(fb).get(sha)
    if not last or last.get("status") != "held":
        raise KeyError(sha)
    base = {k: last.get(k, "") for k in ("path", "sha256", "kind", "scheduled_at", "object_id")}
    base["time"] = now.isoformat(timespec="seconds")
    word = (text or "").strip().lower()
    if word not in DECISIONS:
        raise ValueError(f"answer exactly one of: {' | '.join(DECISIONS)}")
    lost_answer.record(fb, _key(sha), "owner", {"resend": "owner_resend", "posted": "owner_posted"}.get(word, "owner_drop"), by, now)
    if word == "resend":
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="owner_resend", note=f"owner ({by}): resend"))
        fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": base["path"], "sha256": sha,
                                                                       "mode": "owner_resend", "scheduled_at": base["scheduled_at"],
                                                                       "postiz_post_id": "", "note": "owner: not on the Page, resend this version"})
        return "resend"
    if word == "posted":
        fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="sent", note=f"owner ({by}): it is on the Page"))
        fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": base["path"], "sha256": sha,
                                                                       "mode": "published", "scheduled_at": base["scheduled_at"],
                                                                       "postiz_post_id": f"fb:{base['object_id']}", "note": "owner confirmed"})
        return "posted"
    fileio.append_row(log(fb), LOG_FIELDS, dict(base, status="dropped", note=f"owner ({by}): drop"))
    fileio.append_row(fb / "board" / "published.csv", PUB_FIELDS, {"time": base["time"], "path": base["path"], "sha256": sha,
                                                                   "mode": "failed", "scheduled_at": base["scheduled_at"],
                                                                   "postiz_post_id": "", "note": "owner: dropped (never sent again)"})
    return "dropped"


def stuck(fb: Path) -> list[str]:
    """Owner-facing: posts held after a lost answer, sends still being checked, and posts refused 3 times."""
    out = []
    for sha, r in latest(fb).items():
        if r.get("status") == "held":
            out.append(f"{r.get('path')}: Facebook gave no clear answer and we cannot confirm it: look at the Page and answer FQ-send-{sha[:8]}")
        elif r.get("status") in OPEN:
            out.append(f"{r.get('path')}: a Graph API send got no clear answer: being checked (never resent blindly)")
        elif r.get("status") == "failed" and failures(fb, sha) >= RETRY_CAP:
            out.append(f"{r.get('path')}: Facebook refused it {RETRY_CAP} times: {r.get('note', '')[:80]}")
    return out


