"""The YouTube Data API fallback sender and the post-upload extras (skill yt-29-publishing). CLI: tools/yt_upload.py.

Postiz is the sender (D-20). This module is used only when
  - the profile says platforms.youtube.sender = "api" (owner decision, proposed as D-29: Postiz down for days, or a
    long video that must go up while the PC is off: YouTube's own publishAt schedules it, no PC needed), for
    `send_due`; or
  - for the EXTRAS Postiz cannot set (captions.insert, playlistItems.insert), after the video is live (`extras`).
Same guards as every sender (C1): the owner's valid yes for this exact file version, media unchanged since the yes
(sha256), checker pass, PAUSE stops it, never inside an agent run, never twice (board/yt_api_log.csv by sha256).
Owner steps the API cannot do (end screens, cards, Test & Compare titles, the paid-promotion tick, pinning the comment,
Collab invites, YouTube Studio's thumbnail suggestions) go to board/owner_steps.md for CUE's report.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from pathlib import Path

from smm_core import approval, checker, fileio, lost_answer, profile, publisher

from yt import api, post_check

LOG_FIELDS = ["time", "path", "sha256", "video_id", "privacy", "publish_at", "mode", "note"]
EXTRA_FIELDS = ["time", "video_id", "path", "sha256", "step", "status", "note"]
PUB_FIELDS = ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"]
OWNER_STEPS = "owner_steps.md"


def board(ig: Path) -> Path:
    return Path(ig) / "board"


def api_log(ig: Path) -> Path:
    return board(ig) / "yt_api_log.csv"


def sender(prof: dict) -> str:
    return str(profile.get(prof, "platforms.youtube.sender") or "postiz").lower()


PLAYLIST_CACHE = "yt_playlists.json"     # board/: the channel's playlists as read through the Data API (name -> id)
PLAYLIST_ID = re.compile(r"^PL[\w-]{10,}$")


def playlists(prof: dict, ig: Path | None = None) -> dict:
    """Playlist name -> id: the channel's own playlists read through the API (board/yt_playlists.json, `sync_playlists`)
    with the owner's onboarding answers on top (profile platforms.youtube.playlists; his answer wins)."""
    p = profile.get(prof, "platforms.youtube.playlists") or {}
    own = p if isinstance(p, dict) else {}
    read = (fileio.load_json(board(ig) / PLAYLIST_CACHE, {}) or {}).get("playlists", {}) if ig else {}
    return {**(read if isinstance(read, dict) else {}), **own}


def playlist_id(name: str, prof: dict, ig: Path | None = None) -> str:
    """The id for an upload pack's Playlist line: the exact name, then the same name in any case, then a PL... id."""
    name = (name or "").strip()
    lists = playlists(prof, ig)
    if name in lists:
        return lists[name]
    low = {k.strip().lower(): v for k, v in lists.items()}
    return low.get(name.lower()) or (name if PLAYLIST_ID.match(name) else "")


def sync_playlists(ig: Path, env: dict, now: datetime | None = None, client=None) -> dict:
    """Read the channel's playlists (playlists.list, 1 unit) into board/yt_playlists.json, mapped by name (D-28: the owner
    may answer 'auto' at onboarding). Two playlists with one name: neither is used (the owner names the id)."""
    now = now or fileio.utcnow()
    cl = client or api.Client(env, ig, now)
    items = cl.playlists()
    names: dict = {}
    for i in items:
        names.setdefault(i["title"].strip(), []).append(i["id"])
    mapped = {k: v[0] for k, v in names.items() if k and len(v) == 1}
    dup = sorted(k for k, v in names.items() if len(v) > 1)
    fileio.atomic_write_json(board(ig) / PLAYLIST_CACHE, {"read_at": now.isoformat(timespec="minutes"), "playlists": mapped,
                                                         "same_name": dup})
    return mapped


def _owner_step(ig: Path, video: str, title: str, steps: list[str], now: datetime) -> None:
    p = board(ig) / OWNER_STEPS
    p.parent.mkdir(parents=True, exist_ok=True)
    old = p.read_text(encoding="utf-8") if p.exists() else "# YouTube owner steps (Studio only; CUE lists them under To do)\n"
    if f"({video})" in old:
        return
    block = [f"\n## {now.astimezone(profile.TZ):%Y-%m-%d %H:%M} {title[:70]} ({video})"] + [f"- [ ] {s}" for s in steps]
    fileio.atomic_write_text(p, old.rstrip("\n") + "\n" + "\n".join(block) + "\n")


def owner_steps_for(fields: dict) -> list[str]:
    s = []
    if fields["kind"] == "long":
        if fields.get("end_screen"):
            s.append("Studio > Editor: end screen and cards as in the upload file (## End screen and cards); the API cannot set them")
        if fields.get("titles_ab"):
            s.append("Studio > Test & Compare: add the A/B titles (and thumbnails) from the upload file (desktop only)")
        if fields.get("pinned_comment"):
            s.append("post the approved pinned comment from the channel and pin it")
    if fields.get("paid_promotion"):
        s.append("Studio > Details > Paid promotion: tick 'includes paid promotion' (not in the API)")
    return s


MAX_TRIES = 5                    # failed API uploads (network, API error): retried with backoff, then the owner is told
BACKOFF_H = (1, 2, 4, 8, 12)     # hours after the 1st, 2nd, ... failure
STALE_SENDING_MIN = 30           # a 'sending' row older than this is a crashed run: looked up on the channel first


def upload_state(ig: Path, sha: str, now: datetime) -> tuple[str, str]:
    """('done' | 'due' | 'wait' | 'stale' | 'gave_up', why) for one approved version on the API sender (VERIFY_YT B2).
    done: uploaded (queue or audit_locked). quota_wait: refused by the local ledger, retried once the Pacific day changes
    (not a try). failed: retried after the backoff, at most MAX_TRIES. sending: a run stopped mid-call."""
    rows_ = [r for r in fileio.read_rows(api_log(ig)) if r.get("sha256") == sha]
    if not rows_:
        return "due", ""
    last = rows_[-1]
    m = last.get("mode", "")
    t = fileio.parse_time(last.get("time", "")) or now
    if m in ("queue", "audit_locked"):
        return "done", ""
    if m == "owner_resend":
        return "due", "the owner said resend: one more upload of this version"
    if m == "quota_wait":
        return ("due", "quota day changed") if api.quota_day(now) != api.quota_day(t) else ("wait", "quota: " + last.get("note", "")[:100])
    if m == "sending" and now - t < timedelta(minutes=STALE_SENDING_MIN):
        return "wait", "upload in progress"
    if m in ("sending", "unsure", "checking"):           # a crash or a lost answer: only looked up (V3 H-YT, lost_answer)
        due, _, _ = lost_answer.state(rows_, now, "mode")
        return ("stale", "no clear answer: looking it up on the channel") if due else ("wait", "no clear answer: next lookup later")
    if m == "held":
        return "held", "no clear answer and no clear lookup: the owner decides (posted, resend or drop)"
    if m == "dropped":
        return "done", "dropped by the owner"
    if m == "failed":
        since = max((i for i, r in enumerate(rows_) if r.get("mode") == "owner_retry"), default=-1)   # his retry resets
        n = sum(1 for r in rows_[since + 1:] if r.get("mode") == "failed")
        if n >= MAX_TRIES:
            return "gave_up", f"{n} failed tries: {last.get('note', '')[:100]}"
        if now >= t + timedelta(hours=BACKOFF_H[min(n, len(BACKOFF_H)) - 1]):
            return "due", f"retry {n + 1} of {MAX_TRIES}"
        return "wait", f"retry {n + 1} after {BACKOFF_H[min(n, len(BACKOFF_H)) - 1]} h: {last.get('note', '')[:80]}"
    return "due", ""


def _key(sha: str) -> str:
    return lost_answer.post_key(sha)          # the same key as Postiz: switching the sender never resets it (R6-M1)


def due_posts(ig: Path, now: datetime) -> list[tuple[dict, Path]]:
    out = []
    for row in approval.approved(ig, "post", now):
        post = Path(ig) / row["path"]
        rows_ = [r for r in fileio.read_rows(api_log(ig)) if r.get("sha256") == row["sha256"]]
        led = lost_answer.ledger_state(ig, _key(row["sha256"]))   # V3 R5-M1: the second record, if the log was lost
        if led in ("sent", "dropped"):
            continue
        if led == "unknown" and (not rows_ or rows_[-1].get("mode") not in (*lost_answer.OPEN, "held")):
            _log_mode(ig, row["path"], row["sha256"], "held", now,
                      "owner decides: the attempt ledger has an upload with no result in yt_api_log.csv")
            continue
        if rows_ and rows_[-1].get("mode") not in lost_answer.OPEN and lost_answer.auto_blocked(rows_, "mode"):
            continue                                   # V3 R4 hard cap: after a lost answer, never uploaded by itself
        if publisher.already_sent(ig, row["sha256"], row.get("at", "")):
            continue                                   # Postiz has (or had) this version: never a second upload by the API
        if not post.exists() or approval.file_hash(post) != row["sha256"]:
            continue
        if upload_state(ig, row["sha256"], now)[0] in ("due", "stale"):
            out.append((row, post))
    return out


def upload_problems(ig: Path, now: datetime | None = None) -> list[str]:
    """API uploads that need the owner (for CUE's To do): gave up after MAX_TRIES, waiting on quota for over a day, or a
    crashed upload that could not be checked on the channel."""
    now = now or fileio.utcnow()
    out, seen = [], set()
    for r in reversed(fileio.read_rows(api_log(ig))):
        sha = r.get("sha256", "")
        if sha in seen:
            continue
        seen.add(sha)
        if not any(a["sha256"] == sha for a in approval.approved(ig, "post", now)):
            continue
        st, why = upload_state(ig, sha, now)
        first = next((fileio.parse_time(x.get("time", "")) for x in fileio.read_rows(api_log(ig)) if x.get("sha256") == sha), None)
        if st == "held":
            out.append(f"YouTube upload of {r.get('path', '')}: Google gave no clear answer and the channel could not confirm it: "
                       f"check Studio, then answer YQ-send-{sha[:8]} with exactly posted, resend or drop")
            continue
        if st == "gave_up" or (st == "wait" and first and now - first > timedelta(hours=24)):
            out.append(f"YouTube upload of {r.get('path', '')} still not done ({why or r.get('note', '')[:100]}): check Studio and "
                       + (f"the YouTube API quota, then answer YQ-retry-{sha[:8]} with exactly retry or drop" if st == "gave_up"
                          else "the YouTube API quota (it is retried by itself)"))
    return out


def _find_on_channel(cl, title: str) -> str:
    """The video id of an upload with this exact title on the owner's channel ('' when none, raises ApiError)."""
    ch = cl.channel()
    pl = ((ch.get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads", "")
    ids = [(i.get("contentDetails") or {}).get("videoId", "") for i in (cl.uploads(pl, 20) if pl else [])]
    for v in cl.videos([i for i in ids if i]):
        if " ".join(((v.get("snippet") or {}).get("title") or "").split()).lower() == " ".join(title.split()).lower():
            return v.get("id", "")
    return ""


LOST_DECISIONS = ("posted", "resend", "drop")


def _log_mode(ig: Path, rel: str, sha: str, mode: str, now: datetime, note: str = "", vid: str = "") -> None:
    fileio.append_row(api_log(ig), LOG_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": sha, "video_id": vid,
                                                "mode": mode, "note": note[:150]})


def _resolve_lost(ig: Path, cl, row: dict, post: Path, now: datetime) -> str:
    """An upload that crashed or lost its answer (V3 H-YT; the smm_core.lost_answer rule): look it up on the channel by
    its exact title. Found = recorded. A lookup that fails or finds nothing = 'checking' (backoff), then 'held' for the
    owner (posted, resend or drop). Never uploaded again by itself (V3 R4)."""
    rows_ = [r for r in fileio.read_rows(api_log(ig)) if r.get("sha256") == row["sha256"]]
    _, done, first = lost_answer.state(rows_, now, "mode")
    f0 = post_check.youtube_fields(post.read_text(encoding="utf-8"))
    rel0 = approval._rel(ig, post)
    try:
        vid0, err = _find_on_channel(cl, f0["title"]), ""
    except (api.ApiError, api.QuotaRefused) as e:
        vid0, err = "", str(e)
    if vid0:
        lost_answer.record(ig, _key(row["sha256"]), "yt-api", "sent", f"found {vid0}", now)
        _log_mode(ig, rel0, row["sha256"], "queue", now, "found on the channel after a lost answer", vid0)
        fileio.append_row(board(ig) / "published.csv", PUB_FIELDS, {"time": fileio.ist_stamp(now), "path": rel0, "sha256": row["sha256"],
                                                                    "mode": "queue", "scheduled_at": "", "postiz_post_id": f"yt:{vid0}",
                                                                    "note": "YouTube Data API upload (found after a lost answer)"})
        _record_video(ig, vid0, rel0, row["sha256"], f0, now)
        return f"{row['id']}: the upload is on the channel ({vid0}): recorded, not sent again"
    why = err or "not found on the channel (no proof: a new video can take time to appear; never uploaded again by itself, V3 R4)"
    st = lost_answer.after_unclear(done)
    _log_mode(ig, rel0, row["sha256"], st, now, f"unknown, checking: {why}" if st == "checking" else f"owner decides: {why}")
    if st == "held":
        return f"{row['id']}: HELD for the owner: no clear answer and no clear lookup ({why[:80]}); never uploaded again by itself"
    return f"{row['id']}: unknown, checking ({why[:80]}); lookup {done + 1} of {lost_answer.CAP}, never uploaded again meanwhile"


def held(ig: Path) -> list[dict]:
    """API uploads held for the owner after a lost answer: [{"qid", "path", "sha256"}]."""
    last: dict = {}
    for r in fileio.read_rows(api_log(ig)):
        last[r.get("sha256", "")] = r
    return [{"qid": f"YQ-send-{sha[:8]}", "path": r.get("path", ""), "sha256": sha} for sha, r in last.items()
            if r.get("mode") == "held" and not lost_answer.decided(ig, _key(sha))]


RETRY_DECISIONS = ("retry", "drop")


def gave_up(ig: Path, now: datetime | None = None) -> list[dict]:
    """Approved API uploads that gave up after MAX_TRIES: [{"qid": "YQ-retry-<sha8>", "path", "sha256"}]."""
    now = now or fileio.utcnow()
    last: dict = {}
    for r in fileio.read_rows(api_log(ig)):
        last[r.get("sha256", "")] = r
    ok = {a["sha256"] for a in approval.approved(ig, "post", now)}
    return [{"qid": f"YQ-retry-{sha[:8]}", "path": r.get("path", ""), "sha256": sha} for sha, r in last.items()
            if sha in ok and upload_state(ig, sha, now)[0] == "gave_up"]


def owner_retry(ig: Path, sha: str, word: str, by: str, now: datetime | None = None) -> str:
    """His exact word for a gave-up upload: retry (the tries start again) or drop (never uploaded by the API)."""
    now = now or fileio.utcnow()
    w = (word or "").strip().lower()
    if w not in RETRY_DECISIONS:
        raise ValueError(f"answer exactly one of: {' | '.join(RETRY_DECISIONS)}")
    h = next((x for x in gave_up(ig, now) if x["sha256"] == sha), None)
    if not h:
        raise KeyError(sha)
    _log_mode(ig, h["path"], sha, "owner_retry" if w == "retry" else "dropped", now, f"owner ({by}): {w}")
    return w


def owner_decides(ig: Path, sha: str, word: str, by: str, now: datetime | None = None) -> str:
    """The owner's exact word for a held upload: posted (on the channel: recorded), resend (one more upload) or drop.
    Any other text raises ValueError: no decision, it stays held (V3: never free text)."""
    now = now or fileio.utcnow()
    w = (word or "").strip().lower()
    if w not in LOST_DECISIONS:
        raise ValueError(f"answer exactly one of: {' | '.join(LOST_DECISIONS)}")
    h = next((x for x in held(ig) if x["sha256"] == sha), None)
    if not h:
        raise KeyError(sha)
    lost_answer.record(ig, _key(sha), "owner", {"resend": "owner_resend", "posted": "owner_posted"}.get(w, "owner_drop"), by, now)
    if w == "posted":
        _log_mode(ig, h["path"], sha, "queue", now, f"owner ({by}): it is on the channel")
        fileio.append_row(board(ig) / "published.csv", PUB_FIELDS, {"time": fileio.ist_stamp(now), "path": h["path"], "sha256": sha,
                                                                    "mode": "queue", "scheduled_at": "", "postiz_post_id": "yt:",
                                                                    "note": "owner confirmed after a lost answer"})
        return "posted"
    _log_mode(ig, h["path"], sha, "owner_resend" if w == "resend" else "dropped", now, f"owner ({by}): {w}")
    return "resend" if w == "resend" else "dropped"


def send_due(ig: Path, env: dict, niche: str | None, now: datetime | None = None, dry: bool = False, client=None) -> list[str]:
    """Upload every approved, unsent upload through videos.insert. Returns one note per upload."""
    now = now or fileio.utcnow()
    if (board(ig) / "PAUSE").exists():
        return ["PAUSED: nothing uploaded (board/PAUSE)"]
    notes = []
    todo = due_posts(ig, now)
    if not todo:
        waits = []
        for row in approval.approved(ig, "post", now):
            st, why = upload_state(ig, row["sha256"], now)
            if st in ("wait", "gave_up", "held") and not publisher.already_sent(ig, row["sha256"], row.get("at", "")):
                waits.append(f"{row['id']}: {'waiting' if st == 'wait' else 'GAVE UP (owner told)'}: {why}")
        return waits or ["nothing approved to upload"]
    cl = client or (None if dry else api.Client(env, ig, now))
    for row, post in todo:
        if not dry and upload_state(ig, row["sha256"], now)[0] == "stale":       # a crash or a lost answer: look first
            note = _resolve_lost(ig, cl, row, post, now)
            if note:
                notes.append(note)
                continue
        r = publisher.prepare(ig, post, niche, now, check_sent=True, strict_media=not dry, dry=dry, jit=False)
        if not r.ok:
            notes.append(f"{row['id']}: {r.reason}")
            continue
        text = post.read_text(encoding="utf-8")
        f = post_check.youtube_fields(text)
        video = Path(r.payload["media_files"][0])
        status = {"privacyStatus": f["privacy"], "selfDeclaredMadeForKids": False, "containsSyntheticMedia": f["ai_media"]}
        at = r.payload.get("scheduled_at") or ""
        if at and f["privacy"] == "public":
            t = fileio.parse_time(at)
            if t and t > now + timedelta(minutes=15):
                status = {**status, "privacyStatus": "private", "publishAt": api.iso_z(t)}
        snippet = {"title": f["title"], "description": f["description"], "tags": f["tags"], "categoryId": str(_category())}
        lang = _lang()
        if lang:
            snippet["defaultLanguage"] = snippet["defaultAudioLanguage"] = lang
        rel = approval._rel(ig, post)
        if dry:
            notes.append(f"{row['id']}: dry run: would upload {video.name} ({status.get('privacyStatus')}"
                         f"{', publishAt ' + status['publishAt'] if status.get('publishAt') else ''})")
            continue
        fileio.append_row(api_log(ig), LOG_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": row["sha256"], "mode": "sending"})
        lost_answer.record(ig, _key(row["sha256"]), "yt-api", "start", rel, now)
        try:
            res = cl.insert_video(video, snippet, status)
        except api.QuotaRefused as e:          # not a try: retried once the Pacific quota day changes (VERIFY_YT B2)
            fileio.append_row(api_log(ig), LOG_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": row["sha256"], "mode": "quota_wait",
                                                        "note": str(e)[:150]})
            lost_answer.record(ig, _key(row["sha256"]), "yt-api", "refused", "quota (local ledger)", now)
            notes.append(f"NEED QUOTA: {e}")
            break
        except api.ApiError as e:
            lost = e.reason != "upload_start" and (e.reason == "network" or int(e.code or 0) >= 500 or int(e.code or 0) == 0)
            lost_answer.record(ig, _key(row["sha256"]), "yt-api", "lost" if lost else "refused", str(e)[:100], now)
            fileio.append_row(api_log(ig), LOG_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": row["sha256"],
                                                        "mode": "unsure" if lost else "failed", "note": str(e)[:150]})
            notes.append(f"{row['id']}: {e}" + (" (no clear answer: looked up on the channel before any new try)" if lost else ""))
            if e.reason in ("token_expired", "network", "quotaExceeded", "uploadLimitExceeded"):
                break
            continue
        vid = res.get("id", "")
        lost_answer.record(ig, _key(row["sha256"]), "yt-api", "sent", vid, now)
        mode = "audit_locked" if res.get("audit_locked") else "queue"
        fileio.append_row(api_log(ig), LOG_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": row["sha256"], "video_id": vid,
                                                    "privacy": (res.get("status") or {}).get("privacyStatus", ""),
                                                    "publish_at": status.get("publishAt", ""), "mode": mode})
        fileio.append_row(board(ig) / "published.csv", PUB_FIELDS, {"time": fileio.ist_stamp(now), "path": rel, "sha256": row["sha256"],
                                                                    "mode": "queue", "scheduled_at": at, "postiz_post_id": f"yt:{vid}",
                                                                    "note": "YouTube Data API upload (publishAt)" if status.get("publishAt") else "YouTube Data API upload"})
        _record_video(ig, vid, rel, row["sha256"], f, now)
        if f["thumbnail"] and len(r.payload["media_files"]) > 1:
            try:
                cl.set_thumbnail(vid, Path(r.payload["media_files"][-1]))
                _extra(ig, vid, rel, row["sha256"], "thumbnail", "done", now)
            except (api.ApiError, api.QuotaRefused) as e:
                _extra(ig, vid, rel, row["sha256"], "thumbnail", "failed", now, str(e))
        steps = owner_steps_for(f)
        if mode == "audit_locked":
            steps.insert(0, "Google forced this upload to PRIVATE: the API project is not audited. Apply for the YouTube API "
                            "compliance audit (INSTALL_GUIDE, YouTube part) and set the video public in Studio meanwhile")
        if steps:
            _owner_step(ig, vid, f["title"], steps, now)
        notes.append(f"{row['id']}: uploaded {vid} ({mode})")
    return notes


def _category() -> int:
    return int(profile.get(profile.current(), "platforms.youtube.category_id") or 22)      # 22 People & Blogs; 28 Sci & Tech


def _lang() -> str:
    lang = str(profile.current().get("language") or "").lower()
    return {"english": "en", "spanish": "es", "portuguese": "pt", "hindi": "hi", "german": "de", "french": "fr"}.get(lang, "")


def videos_file(ig: Path) -> Path:
    return board(ig) / "yt_videos.csv"


VID_FIELDS = ["time", "video_id", "path", "sha256", "title", "kind", "captions", "playlist"]


def _record_video(ig: Path, vid: str, rel: str, sha: str, f: dict, now: datetime) -> None:
    fileio.append_row(videos_file(ig), VID_FIELDS, {"time": fileio.ist_stamp(now), "video_id": vid, "path": rel, "sha256": sha,
                                                    "title": f["title"], "kind": f["kind"], "captions": f["captions"], "playlist": f["playlist"]})


def _extra(ig, vid, rel, sha, step, status, now, note=""):
    fileio.append_row(board(ig) / "yt_extras.csv", EXTRA_FIELDS, {"time": fileio.ist_stamp(now), "video_id": vid, "path": rel, "sha256": sha,
                                                                  "step": step, "status": status, "note": note[:150]})


def match_postiz_uploads(ig: Path, now: datetime | None = None) -> int:
    """Videos Postiz published: find their video id in data/YT_videos.csv (yt_collect) by the approved title, the one
    published closest to our slot; a video id is never given to two uploads (two Shorts may share a title). Each match
    also lists its Studio-only owner steps (end screen, Test & Compare, pinned comment, paid promotion)."""
    now = now or fileio.utcnow()
    rows = fileio.read_rows(videos_file(ig))
    known = {r["sha256"] for r in rows}
    used = {r["video_id"] for r in rows if r.get("video_id")}
    by_title: dict = {}
    for v in fileio.read_rows(Path(ig) / "data" / "YT_videos.csv"):
        by_title.setdefault(" ".join((v.get("title") or "").split()).lower(), []).append(v)
    n = 0
    for r in fileio.read_rows(board(ig) / "published.csv"):
        if r.get("mode") != "queue" or r.get("sha256") in known or not r.get("path") or str(r.get("postiz_post_id", "")).startswith("yt:"):
            continue
        post = Path(ig) / r["path"]
        if not post.exists():
            continue
        f = post_check.youtube_fields(post.read_text(encoding="utf-8"))
        slot = fileio.parse_time(r.get("scheduled_at", ""))
        cands = [v for v in by_title.get(f["title"].lower(), []) if v.get("video_id") and v["video_id"] not in used]
        if slot:
            cands.sort(key=lambda v: abs(((fileio.parse_time(v.get("published_at", "")) or slot) - slot).total_seconds()))
        if cands:
            v = cands[0]
            _record_video(ig, v["video_id"], r["path"], r["sha256"], f, now)
            known.add(r["sha256"])
            used.add(v["video_id"])
            steps = owner_steps_for(f)
            if steps:
                _owner_step(ig, v["video_id"], f["title"], steps, now)
            n += 1
    return n


def extras_todo(ig: Path) -> list[tuple[dict, str]]:
    done = {(r["video_id"], r["step"]) for r in fileio.read_rows(board(ig) / "yt_extras.csv") if r.get("status") in ("done", "skipped", "held")}
    tries: dict = {}
    for r in fileio.read_rows(board(ig) / "yt_extras.csv"):
        if r.get("status") == "failed":
            tries[(r["video_id"], r["step"])] = tries.get((r["video_id"], r["step"]), 0) + 1
    out = []
    for v in fileio.read_rows(videos_file(ig)):
        for step in ("captions", "playlist"):
            if v.get(step) and (v["video_id"], step) not in done and tries.get((v["video_id"], step), 0) < 3:
                out.append((v, step))
    return out


def extras(ig: Path, env: dict, now: datetime | None = None, client=None, inbox: Path | None = None) -> list[str]:
    now = now or fileio.utcnow()
    if (board(ig) / "PAUSE").exists():
        return ["PAUSED: no extras"]
    match_postiz_uploads(ig, now)
    todo = extras_todo(ig)
    if not todo:
        return ["no extras due"]
    cl = client or api.Client(env, ig, now)
    inbox = inbox or Path(approval._cfg(ig).get("edited_inbox", "") or ".")
    prof = profile.current()
    synced = False
    notes = []
    unsure = _unsure_extras(ig)
    for v, step in todo:
        vid = v["video_id"]
        try:
            if (vid, step) in unsure:               # an earlier insert got no clear answer: look before inserting again
                due, done_n, _ = lost_answer.state(_extra_rows(ig, vid, step), now)
                if not due:
                    continue
                pid0 = playlist_id(v["playlist"], prof, ig) if step == "playlist" else ""
                try:
                    there = (step == "captions" and cl.has_caption(vid)) or (step == "playlist" and bool(pid0) and cl.in_playlist(pid0, vid))
                    clear = step == "captions" or bool(pid0)
                except api.QuotaRefused:
                    raise
                except api.ApiError as e:
                    there, clear, err = False, False, str(e)
                else:
                    err = "" if clear else "playlist id unknown"
                if there:
                    lost_answer.record(ig, f"yt-extra:{vid}:{step}", "yt-api", "sent", "found", now)
                    _extra(ig, vid, v["path"], v["sha256"], step, "done", now, "found after a lost answer: not inserted again")
                    notes.append(f"{vid}: {step} already there (an earlier answer was lost)")
                    continue
                if clear:                           # V3 R5-M2: a clean, empty lookup is no proof either
                    clear, err = False, "not found (no proof: never inserted again by itself)"
                if not clear:
                    st = lost_answer.after_unclear(done_n)
                    _extra(ig, vid, v["path"], v["sha256"], step, st, now, f"lookup unclear after a lost answer: {err}")
                    if st == "held":
                        _owner_step(ig, vid + "-" + step, v["title"], [f"check the video's {step} in Studio: an insert got no clear answer and could not be confirmed; add it by hand only if it is missing"], now)
                    notes.append(f"{vid}: {step} unknown ({err[:60]}): {'held for the owner' if st == 'held' else 'checked again later'}; never inserted blindly")
                    continue
            xk = f"yt-extra:{vid}:{step}"
            if not lost_answer.may_send(ig, xk):            # V3 R5: an insert with no known result: never again by itself
                if lost_answer.ledger_state(ig, xk) == "unknown":
                    _extra(ig, vid, v["path"], v["sha256"], step, "held", now, "owner decides: the attempt ledger has an insert with no result")
                    _owner_step(ig, vid + "-" + step, v["title"], [f"check the video's {step} in Studio: an insert got no clear answer; add it by hand only if it is missing"], now)
                continue
            if step == "captions":
                cap = Path(inbox) / v["captions"]
                if not checker.safe_name(v["captions"]) or not cap.is_file() or cap.is_symlink():
                    _extra(ig, vid, v["path"], v["sha256"], step, "failed", now, "caption file missing in the edited inbox")
                    notes.append(f"{vid}: caption file {v['captions']} missing")
                    continue
                if not _caption_approved(ig, v, cap):
                    _extra(ig, vid, v["path"], v["sha256"], step, "skipped", now, "caption file not part of the owner's yes")
                    continue
                lost_answer.record(ig, xk, "yt-api", "start", step, now)
                cl.insert_caption(vid, cap, _lang() or "en", name="")
            else:
                pid = playlist_id(v["playlist"], prof, ig)
                if not pid and not synced:                  # not known yet: read the channel's playlists once (1 unit)
                    synced = True
                    sync_playlists(ig, env, now, cl)
                    pid = playlist_id(v["playlist"], prof, ig)
                if not pid:
                    _extra(ig, vid, v["path"], v["sha256"], step, "skipped", now, "playlist id unknown (not on the channel and not in profile platforms.youtube.playlists)")
                    _owner_step(ig, vid + "-pl", v["title"], [f"add the video to the playlist '{v['playlist']}' in Studio"], now)
                    continue
                lost_answer.record(ig, xk, "yt-api", "start", step, now)
                cl.add_to_playlist(pid, vid)
            lost_answer.record(ig, xk, "yt-api", "sent", "", now)
            _extra(ig, vid, v["path"], v["sha256"], step, "done", now)
            notes.append(f"{vid}: {step} done")
        except api.QuotaRefused as e:
            notes.append(f"NEED QUOTA: {e}")
            break
        except api.ApiError as e:
            lost = e.reason == "network" or int(e.code or 0) >= 500       # may have been done: unsure, looked up first
            if lost_answer.ledger_state(ig, f"yt-extra:{vid}:{step}") == "unknown":
                lost_answer.record(ig, f"yt-extra:{vid}:{step}", "yt-api", "lost" if lost else "refused", str(e)[:100], now)
            _extra(ig, vid, v["path"], v["sha256"], step, "unsure" if lost else "failed", now, str(e))
            notes.append(f"{vid}: {step} failed: {e}")
            if e.reason in ("token_expired", "network"):
                break
    return notes


def _unsure_extras(ig: Path) -> set:
    """(video id, step) whose last insert may have been done although the answer was lost (status unsure: network or
    HTTP 5xx; checking: a lookup since then failed). Older logs: a 'failed' row whose note says network or 5xx."""
    last: dict = {}
    for r in fileio.read_rows(board(ig) / "yt_extras.csv"):
        last[(r.get("video_id", ""), r.get("step", ""))] = r
    return {k for k, r in last.items() if r.get("status") in ("unsure", "checking")
            or (r.get("status") == "failed" and re.search(r"network|HTTP 5\d\d", r.get("note", "") or ""))}


def _extra_rows(ig: Path, vid: str, step: str) -> list[dict]:
    return [r for r in fileio.read_rows(board(ig) / "yt_extras.csv") if r.get("video_id") == vid and r.get("step") == step]


def _caption_approved(ig: Path, v: dict, cap: Path) -> bool:
    """The caption file is extra media of the upload: its bytes must be unchanged since the owner's yes when the yes
    recorded it (media_sha256 'name:sha;...'). A yes without it (older ledger) accepts the file as it is now."""
    from smm_core import media_cache
    rows = [r for r in approval.rows(ig) if r.get("sha256") == v["sha256"] and r.get("decision") == "yes"]
    want = dict(x.split(":", 1) for x in (rows[-1].get("media_sha256", "") if rows else "").split(";") if ":" in x)
    return cap.name not in want or want[cap.name] == media_cache.sha(ig, cap)


def extras_due(ig: Path) -> bool:
    try:
        return bool(extras_todo(ig)) or any(r.get("mode") == "queue" for r in fileio.read_rows(board(ig) / "published.csv")
                                            if r.get("sha256") not in {x["sha256"] for x in fileio.read_rows(videos_file(ig))})
    except OSError:
        return False
