"""Publisher: the only code that schedules a post (constitution C1, C2, decisions D-14, D-16, D-20).

Guards, in order:
  1. the post passes the checker (with the account's niche);
  2. the exact file version has a valid owner yes in the one approval ledger (board/approvals.csv, smm.approval);
  3. its media files are in the edited inbox and unchanged since the yes (media sha256 in the ledger, D-16, D-21);
  4. it has not been sent before (board/published.csv, and tools/postiz_publish.py also checks board/postiz_log.csv);
  5. the media files meet Instagram's specs (smm.media_spec: length, size, ratio; loudness and crop are warnings);
  6. the slot: the post's own "Publish at: YYYY-MM-DD HH:MM" line (IST) when it has one (refused when that time has
     passed: a new slot needs a new yes), else the next free slot from accounts/<a>/postiz.json "slots" (IST), else
     Postiz's own next free slot for the channel (find-slot, asked by tools/postiz_publish.py).

Every scheduled post goes through Postiz (self-hosted, D-20) via tools/postiz_publish.py: it uploads the approved media
file from the edited inbox to Postiz and schedules the post at the slot. No public media link is needed any more.

    python -m smm.publisher accounts/<account>/instagram pack/<week>/post_1.md   (check only: READY or BLOCKED)
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from smm import approval, checker, fileio, media_spec

VIDEO = {".mp4", ".mov", ".m4v"}
IST = ZoneInfo("Asia/Kolkata")
PLATFORM = "instagram"
MIN_LEAD = timedelta(minutes=15)        # a slot must be at least this far ahead when the post is scheduled
LOOKAHEAD_DAYS = 21


@dataclass
class Result:
    ok: bool
    reason: str
    payload: dict | None = None


def sent_rows(account: Path) -> list[dict]:
    return fileio.read_rows(Path(account) / "board" / "published.csv")


FINAL_UNTIL_NEW_YES = ("rejected", "failed_final", "withdrawn")


def _t(v: str) -> datetime | None:
    return fileio.parse_time(v, IST)


def send_state(account: Path, digest: str, since: str = "") -> str:
    """'queued' (Postiz took it; also 'published'), 'error' (Postiz took it but the platform refused at the slot: never
    resent automatically, the owner fixes it in Postiz), 'stuck' (a 'sending' row with no result: a run stopped
    mid-call; tools/postiz_publish.py reconcile looks it up in Postiz, never resent blindly), 'failed' (Postiz refused
    or errored before taking it: retried at the next tick), 'cancelled' (deleted from Postiz on PAUSE: may be sent
    again while the yes is valid) or '' (never tried)."""
    state = ""
    cut = _t(since) if since else None
    for r in sent_rows(account):
        if r.get("sha256") != digest:
            continue
        m = r.get("mode", "queue")
        if m in FINAL_UNTIL_NEW_YES and cut and (_t(r.get("time", "")) or cut) < cut:
            state = ""                                              # a newer owner yes lifts a final refusal
            continue
        state = {"queue": "queued", "published": "queued", "error": "error", "sending": "stuck", "failed": "failed",
                 "cancelled": "cancelled", "rejected": "error", "failed_final": "error", "withdrawn": "error"}.get(m, state)              # the latest row wins
    return state


def already_sent(account: Path, digest: str, since: str = "") -> bool:
    """True when this version is in Postiz (queued, published or errored there), was refused for good (rejected, retry
    cap, withdrawn; a newer yes than that row lifts it), or a send started and never finished."""
    return send_state(account, digest, since) in ("queued", "stuck", "error")


def postiz_cfg(account: Path) -> dict:
    """accounts/<a>/postiz.json (account level, git-ignored): {"channels": {"instagram": {"id", "identifier"}},
    "slots": {"instagram": ["10:00", "19:00"]}, "max_per_tick": 10}. Channel ids are not secrets."""
    d = fileio.load_json(Path(account).parent / "postiz.json", {})
    return d if isinstance(d, dict) else {}


def _slot_key(v: str) -> str:
    d = _t(v)
    return d.astimezone(IST).isoformat(timespec="minutes")[:16] if d else ""


def taken_slots(account: Path, except_sha: str = "", dry: bool = False) -> set[str]:
    """Slots already used by another post in Postiz (board/published.csv scheduled_at, compared as IST minutes, whatever
    offset was written). dry: the dry-run log too (so a dry run never gives two posts one slot)."""
    latest: dict[str, dict] = {}
    rows = sent_rows(account) + (fileio.read_rows(Path(account) / "board" / "published_dryrun.csv") if dry else [])
    for r in rows:
        latest[r.get("sha256", "")] = r
    return {_slot_key(r.get("scheduled_at", "")) for sha, r in latest.items()
            if sha != except_sha and r.get("scheduled_at") and r.get("mode") in ("queue", "published", "sending", "dry-run")}


def parse_at(value: str) -> datetime | None:
    """'2026-12-27 19:00' or '2026-12-27T19:00' (IST unless an offset is given)."""
    v = value.strip().replace(" IST", "")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(v, fmt).replace(tzinfo=IST)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(v)
        return d if d.tzinfo else d.replace(tzinfo=IST)
    except ValueError:
        return None


def slot_table(account: Path, platform: str = PLATFORM) -> list[str]:
    """The platform's IST slot times ("HH:MM", sorted, unique) from accounts/<a>/postiz.json "slots". Up to 24 a day
    (15-17 posts a day per platform at 400-500 a month). Bad entries are ignored."""
    import re
    raw = (postiz_cfg(account).get("slots") or {}).get(platform, [])
    out = set()
    for t in raw if isinstance(raw, list) else []:
        t = str(t).strip()
        if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t):
            out.add(t)
    return sorted(out)


def next_slot(account: Path, now: datetime, platform: str = PLATFORM, taken: set[str] | None = None, except_sha: str = "",
              dry: bool = False) -> datetime | None:
    """The next free slot from postiz.json "slots" (IST "HH:MM" list), at least MIN_LEAD ahead. None = no slots set."""
    times = slot_table(account, platform)
    if not times:
        return None
    taken = taken_slots(account, except_sha, dry) if taken is None else taken
    start = now.astimezone(IST)
    for d in range(LOOKAHEAD_DAYS):
        day = (start + timedelta(days=d)).date()
        for t in times:
            try:
                slot = datetime.strptime(f"{day.isoformat()} {t}", "%Y-%m-%d %H:%M").replace(tzinfo=IST)
            except ValueError:
                continue
            if slot >= start + MIN_LEAD and slot.isoformat()[:16] not in taken:
                return slot
    return None


def prepare(account: Path, post: Path, niche: str | None = "igaming", now: datetime | None = None, check_sent: bool = True,
            strict_media: bool = True, spec: bool = True, dry: bool = False) -> Result:
    """account = accounts/<a>/instagram. Checks run cheapest first: PAUSE, checker, the owner's yes, already sent, then
    the media hashes (cached), then the media spec (cached per file version). check_sent=False: tools/postiz_publish.py,
    which checks its own board/postiz_log.csv. spec=False: the report (no decoding)."""
    account, post = Path(account), Path(post)
    if (account / "board" / "PAUSE").exists():
        return Result(False, "PAUSED: board/PAUSE exists, nothing is scheduled until the owner resumes (D-06)")
    text = post.read_text(encoding="utf-8")
    problems = checker.check(text, regulated=niche)
    if problems:
        return Result(False, "checker failed: " + "; ".join(problems))
    digest = approval.file_hash(post)
    yes = approval.valid_yes(account, digest, now)
    if not yes:
        return Result(False, "not approved: this exact version has no valid owner yes (C1; a yes lasts 48 h)")
    if any(w["sha256"] != digest and w["path"] == approval._rel(account, post) for w in approval.pending_withdraws(account)):
        return Result(False, "waiting: the old version of this post is still in Postiz; it is removed first (never two)")
    if check_sent and already_sent(account, digest, yes.get("at", "")):
        return Result(False, "already sent")
    missing, media_now = approval.media_state(account, text)
    if missing:
        return Result(False, "media missing in the edited inbox: " + ", ".join(missing))
    if yes.get("media_sha256", "") != media_now:
        return Result(False, "media changed after the owner's yes: needs a new yes")
    inbox = Path(approval._cfg(account).get("edited_inbox", "") or ".")
    names = [n.strip() for n in checker.field(text, "Media").split(",") if n.strip()]
    cover = [n.strip() for n in checker.field(text, "Cover").split(",") if n.strip() and n.strip().lower() not in ("none", "-")]
    paths: dict[str, Path] = {}
    for n in names + cover:
        f, why = approval.media_file(inbox, n, account)
        if f is None:
            return Result(False, f"media {n}: {why} (D-16: a regular mp4/mov/m4v/jpg/png file inside the edited inbox, "
                                 "or designs/<folder>/slide_NN.png made by the renderer)")
        paths[n] = f
    warns: list[str] = []
    if spec:
        role = "reel" if len(names) == 1 and Path(names[0]).suffix.lower() in VIDEO else "media"
        fails, warns = media_spec.check([(paths[n], role) for n in names] + [(paths[n], "cover") for n in cover],
                                        strict=strict_media, ig=account)
        if fails:
            return Result(False, "media spec: " + "; ".join(fails[:3]))
    if cover:
        warns.append("cover image is not sent to Instagram (Postiz has no cover-image setting; verify on install): "
                     "'Cover frame: <seconds>' sets the reel's cover frame; the Cover file is for the owner's review only")
    now = now or datetime.now(IST)
    at = checker.field(text, "Publish at")
    if at:
        slot = parse_at(at)
        if slot is None:
            return Result(False, f"'Publish at: {at[:30]}' is not a date (use YYYY-MM-DD HH:MM, IST)")
        if slot < now + MIN_LEAD:
            return Result(False, f"slot {at} has passed (or is under 15 minutes away): a new slot needs a new yes (C1)")
        slot_from = "post"
    else:
        slot = next_slot(account, now, except_sha=digest, dry=dry)
        slot_from = "postiz.json slots" if slot else "postiz find-slot"
    kind = "video" if names and Path(names[0]).suffix.lower() in VIDEO else "images"
    s = checker.sections(text)
    return Result(True, "ready", {"mode": "queue", "caption": s.get("Caption", ""), "sha256": digest,
                                  "media_kind": kind, "media_files": [str(paths[n]) for n in names],
                                  "alt_text": s.get("Alt text", ""), "ai_media": field_yes(text, "AI media"),
                                  "media_sha256": yes.get("media_sha256", ""), "approval_at": yes.get("at", ""),
                                  "cover_frame_ms": _cover_ms(checker.field(text, "Cover frame")),
                                  "scheduled_at": slot.isoformat(timespec="minutes") if slot else "",
                                  "slot_from": slot_from, "approval_id": yes["id"], "warnings": warns})


def _cover_ms(v: str) -> int | None:
    try:
        return int(float(v.strip().rstrip("s")) * 1000) if v.strip() else None
    except ValueError:
        return None


def field_yes(text: str, name: str) -> bool:
    return checker.field(text, name).strip().lower() == "yes"


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    account, post = Path(argv[1]), Path(argv[1]) / argv[2]
    r = prepare(account, post)
    print(("READY" if r.ok else "BLOCKED") + f": {r.reason}")
    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
