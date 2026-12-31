"""Publisher: the only code that schedules a post (constitution C1, C2, decisions D-14, D-16, D-20).

Guards, in order:
  1. the post passes the checker (with the account's niche);
  2. the exact file version has a valid owner yes in the one approval ledger (board/approvals.csv, smm.approval);
  3. its media files are in the edited inbox and unchanged since the yes (media sha256 in the ledger, D-16, D-21);
  4. it has not been sent before (board/published.csv, and tools/postiz_publish.py also checks board/postiz_log.csv);
  5. the media files meet Instagram's specs (smm.media_spec: length, size, ratio; loudness and crop are warnings);
  6. the slot: the post's own "Publish at: YYYY-MM-DD HH:MM" line (account time) when it has one (refused when that time has
     passed: a new slot needs a new yes), else the next free slot from accounts/<a>/postiz.json "slots" (account time), else
     Postiz's own next free slot for the channel (find-slot, asked by tools/postiz_publish.py).

Every scheduled post goes through Postiz (self-hosted, D-20) via tools/postiz_publish.py: it uploads the approved media
file from the edited inbox to Postiz and schedules the post at the slot. No public media link is needed any more.

    python -m smm.publisher accounts/<account>/instagram pack/<week>/post_1.md   (check only: READY or BLOCKED)
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from smm_core import approval, checker, fileio, modes, platforms
from smm_core.platforms import hook
media_spec = hook("media_spec")

VIDEO = {".mp4", ".mov", ".m4v"}
from smm_core import profile  # noqa: E402
from smm_core.profile import TZ, tz_label as _tzl  # noqa: E402  (the active account's timezone, D-27)


def _platform() -> str:
    return platforms.active_id()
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
    return fileio.parse_time(v, TZ)


def send_state(account: Path, digest: str, since: str = "") -> str:
    """'queued' (Postiz took it; also 'published'), 'error' (Postiz took it but the platform refused at the slot: never
    resent automatically, the owner fixes it in Postiz), 'stuck' (a 'sending' row with no result: a run stopped
    mid-call; tools/postiz_publish.py reconcile looks it up in Postiz, never resent blindly), 'failed' (Postiz refused
    or errored before taking it: retried at the next tick), 'cancelled' (deleted from Postiz on PAUSE: may be sent
    again while the yes is valid), 'missed' (D-24: its slot passed while the PC was off; taken back from Postiz and sent
    again at the next free slot while the yes is valid) or '' (never tried)."""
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
                 "cancelled": "cancelled", "rejected": "error", "failed_final": "error", "withdrawn": "error",
                 "missed": "missed", "late": "queued", "jit": "", "held": "cancelled",
                 "lost": "stuck", "owner_posted": "queued", "owner_dropped": "dropped", "owner_resend": "failed"}.get(m, state)   # the latest row
                 # wins; lost: held for the owner (V3 R5); owner_*: his exact word (R6-3)
    return state


def already_sent(account: Path, digest: str, since: str = "") -> bool:
    """True when this version is in Postiz (queued, published or errored there), was refused for good (rejected, retry
    cap, withdrawn; a newer yes than that row lifts it), or a send started and never finished."""
    return send_state(account, digest, since) in ("queued", "stuck", "error", "dropped")


def postiz_cfg(account: Path) -> dict:
    """accounts/<a>/postiz.json (account level, git-ignored): {"channels": {"instagram": {"id", "identifier"}},
    "slots": {"instagram": ["10:00", "19:00"]}, "max_per_tick": 10}. Channel ids are not secrets."""
    d = fileio.load_json(Path(account).parent / "postiz.json", {})
    return d if isinstance(d, dict) else {}


def _slot_key(v: str) -> str:
    d = _t(v)
    return d.astimezone(TZ).isoformat(timespec="minutes")[:16] if d else ""


def taken_slots(account: Path, except_sha: str = "", dry: bool = False) -> set[str]:
    """Slots already used by another post in Postiz (board/published.csv scheduled_at, compared as account time minutes, whatever
    offset was written). dry: the dry-run log too (so a dry run never gives two posts one slot)."""
    latest: dict[str, dict] = {}
    rows = sent_rows(account) + (fileio.read_rows(Path(account) / "board" / "published_dryrun.csv") if dry else [])
    for r in rows:
        latest[r.get("sha256", "")] = r
    return {_slot_key(r.get("scheduled_at", "")) for sha, r in latest.items()
            if sha != except_sha and r.get("scheduled_at") and modes.taken(r, dry=True)}      # one shared list (R7-2)


def parse_at(value: str) -> datetime | None:
    """'2026-12-27 19:00' or '2026-12-27T19:00' (account time unless an offset is given)."""
    v, zone = fileio.strip_zone_label(value.strip(), TZ)          # "19:00 UTC" = UTC; "19:00 CET" (the account's) = account time
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(v, fmt).replace(tzinfo=zone)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(v)
        return d if d.tzinfo else d.replace(tzinfo=zone)
    except ValueError:
        return None


DEFAULT_HORIZON_MIN = 90               # just-in-time (D-24): a post goes to Postiz only this close to its slot
MIN_HORIZON_MIN = 75                    # with an hourly tick and 52-min slot spacing every slot still gets its hand-off
WAIT_JIT = "waiting: just-in-time"      # prepare() reason prefix: not a refusal, the post simply waits for its hand-off
ROUTED = "routed:"                       # prepare() reason prefix: another sender of this platform sends this post (D-37:
                                         # post_check hook route(text) -> "postiz" | "api" | "hand"); never a refusal
WAIT_GATE = "waiting: second yes"        # prepare() reason prefix: the platform's send_gate (e.g. LinkedIn: the host's own
                                         # yes for a HOST post, a guest's tag permission) is not met yet; never a refusal
DEFAULT_WINDOW = "10:00-23:00"          # D-24: posting window (account time), per account and platform in postiz.json "window"
DEFAULT_PER_DAY = 16                     # D-24: slots a day, spread evenly over the window (max MAX_PER_DAY)
MAX_PER_DAY = 16
OLD_DEFAULT_SLOTS = ("00:30", "02:30", "04:30", "06:30", "12:30", "13:30", "14:30", "15:30", "16:30", "17:30", "18:30",
                     "19:30", "20:30", "21:30", "22:30", "23:30")     # the v0.11 night table (M8): treated as "not set"


def _hm(t: str) -> int | None:
    import re
    t = str(t).strip()
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t):
        return None
    return int(t[:2]) * 60 + int(t[3:])


def window(account: Path, platform: str | None = None) -> tuple[int, int]:
    """(start, end) minutes of the day (account time) of the posting window: an override in postiz.json "window"
    {"<platform>": "HH:MM-HH:MM"}, else the profile's posting_window (D-27), else 10:00-23:00 (D-24)."""
    platform = platform or _platform()
    raw = (postiz_cfg(account).get("window") or {})
    v = raw.get(platform) if isinstance(raw, dict) else None
    a, _, b = str(v or profile.current().get("posting_window") or DEFAULT_WINDOW).partition("-")
    sa, sb = _hm(a), _hm(b)
    if sa is None or sb is None or sa >= sb:
        a, _, b = DEFAULT_WINDOW.partition("-")
        sa, sb = _hm(a), _hm(b)
    return sa, sb


def horizon(account: Path) -> timedelta:
    """How far ahead of its slot a post is handed to Postiz (just-in-time, D-24): postiz.json "horizon_min" (default 90,
    at least 75). A sleeping PC can therefore never hold more than about the next hour of posts inside Postiz, so a Postiz
    that fires overdue posts at wake can release at most those one or two. SMM_HORIZON_MIN overrides it (tests, sims)."""
    import os
    raw = os.environ.get("SMM_HORIZON_MIN") or postiz_cfg(account).get("horizon_min") or DEFAULT_HORIZON_MIN
    try:
        n = int(raw)
    except (TypeError, ValueError):
        n = DEFAULT_HORIZON_MIN
    return timedelta(minutes=max(MIN_HORIZON_MIN, n))


def window_problem(account: Path, platform: str | None = None) -> str:
    """'' when postiz.json "window" is fine or unset; else why it was ignored (the default 10:00-23:00 is used)."""
    platform = platform or _platform()
    raw = postiz_cfg(account).get("window") or {}
    v = raw.get(platform) if isinstance(raw, dict) else None
    if not v:
        return ""
    a, _, b = str(v).partition("-")
    sa, sb = _hm(a), _hm(b)
    if sa is None or sb is None:
        return f"window '{v}' is not HH:MM-HH:MM"
    if sa >= sb:
        return f"window '{v}' wraps past midnight or is empty (not supported)"
    return ""


def per_day(account: Path, platform: str | None = None) -> int:
    platform = platform or _platform()
    raw = postiz_cfg(account).get("per_day") or {}
    try:
        n = int(raw.get(platform, profile.current().get("posts_per_day") or DEFAULT_PER_DAY) if isinstance(raw, dict) else raw)
    except (TypeError, ValueError):
        n = DEFAULT_PER_DAY
    return max(1, min(MAX_PER_DAY, n))


def even_slots(start: int, end: int, n: int) -> list[str]:
    """n slots spread evenly from start to end (both included), as account time "HH:MM"."""
    if n <= 1:
        return [f"{start // 60:02d}:{start % 60:02d}"]
    step = (end - start) / (n - 1)
    out = []
    for i in range(n):
        m = int(round(start + i * step))
        out.append(f"{m // 60:02d}:{m % 60:02d}")
    return sorted(set(out))


def slot_table(account: Path, platform: str | None = None) -> list[str]:
    """The platform's account time slot times ("HH:MM", sorted, unique), always inside the posting window (D-24, default
    10:00-23:00 account time) and at most 16 a day. postiz.json "slots" (the owner's own list) is used when set: entries outside
    the window are dropped. Without a list: postiz.json "per_day" (default 16) slots spread evenly over the window."""
    platform = platform or _platform()
    raw = (postiz_cfg(account).get("slots") or {}).get(platform, [])
    start, end = window(account, platform)
    own = []
    for t in raw if isinstance(raw, list) else []:
        m = _hm(t)
        if m is not None and start <= m <= end:
            own.append(str(t).strip())
    if isinstance(raw, list) and tuple(sorted(str(x).strip() for x in raw)) == OLD_DEFAULT_SLOTS:
        own = []                                         # the old night table: replaced by the window (M8)
    if own:
        own = sorted(set(own))
        if len(own) > MAX_PER_DAY:
            step = (len(own) - 1) / (MAX_PER_DAY - 1)             # keep 16, spread over the owner's list
            own = sorted({own[int(round(i * step))] for i in range(MAX_PER_DAY)})
        return own
    return lane_slots(start, end, per_day(account, platform), slot_offset(platform))


LANE_SECOND = 7      # a second post in the same hour sits 7 min into the platform's lane (still inside its quarter)


def snap_to_lane(t: datetime, platform: str | None = None) -> datetime:
    """An explicit time ('Publish at', YouTube's long_slot) that falls on ANOTHER team's lane minute (:00/:07 IG,
    :15/:22 FB, :30/:37 YT, :45/:52 LinkedIn) moves forward 1-4 minutes (by lane), so it never shares a minute with
    a computed slot of another team (V3 R4-L4). Any other time is kept exactly as the owner approved it."""
    off = slot_offset(platform)
    lanes = {(o + d) % 60 for o in (0, 15, 30, 45) for d in (0, LANE_SECOND)}
    own = {off % 60, (off + LANE_SECOND) % 60}
    lt = t.astimezone(TZ).replace(second=0, microsecond=0)
    if lt.minute in lanes and lt.minute not in own:
        return lt + timedelta(minutes=1 + off // 15)
    return lt


def lane_slots(start: int, end: int, n: int, off: int) -> list[str]:
    """n slots inside [start, end] (minutes of the day), all on the platform's own minute lane: whole hours plus its
    offset (IG :00, FB :15, YT :30, LinkedIn :45 reserved), and :07 more into the lane when it needs more posts than
    hours, so two teams never post in the same minute (V3 B-M3). Spread evenly over the day (first and last kept)."""
    if n <= 0:
        return []
    base = [h * 60 + off for h in range(24) if start <= h * 60 + off <= end]
    if len(base) < n:
        base = sorted(base + [m + LANE_SECOND for m in base if m + LANE_SECOND <= end])
    if not base:                                       # a window under an hour: each lane its own minute in it (R4-L4)
        m = start + (off * max(0, end - start)) // 60
        return [f"{m // 60:02d}:{m % 60:02d}"]
    return sorted(thin([f"{m // 60:02d}:{m % 60:02d}" for m in base], n))


def slot_offset(platform: str | None = None) -> int:
    """The platform's minute lane past each whole hour (platform.json "slot_offset_min": IG 0, FB 15, YT 30, LI 45)."""
    pf = platforms.discover().get(platform or _platform())
    try:
        return max(0, min(59, int((pf.raw if pf else {}).get("slot_offset_min") or 0)))
    except (TypeError, ValueError):
        return 0


def _pc_fn(platform: str | None, name: str):
    pf = platforms.discover().get(platform or _platform())
    if not pf or not pf.hooks.get("post_check"):
        return None
    return getattr(platforms._import(pf, pf.hooks["post_check"]), name, None)


def day_cap(account: Path, day, platform: str | None = None, group: str | None = None) -> int | None:
    """Posts of this group allowed on this day by the platform's own ramp (post_check hook day_cap(account, day, group),
    e.g. Facebook FD-01: feed posts by the ramp, stories on their own counter). None = no ramp (per_day applies)."""
    fn = _pc_fn(platform, "day_cap")
    if fn is None:
        return None
    try:
        n = fn(Path(account), day, group)
    except TypeError:
        n = fn(Path(account), day)
    except Exception:
        return None
    return int(n) if n is not None else None


def day_used(account: Path, day, platform: str | None = None, group: str | None = None, post: Path | None = None,
             except_sha: str = "", dry: bool = False, now: datetime | None = None) -> int | None:
    """Posts of this group already given that day (sent, queued, or approved with their own 'Publish at' ahead of this
    one): the platform's hook day_used, None when it has none (the caller counts the taken slots)."""
    fn = _pc_fn(platform, "day_used")
    if fn is None or group is None:
        return None
    try:
        try:                                         # round 7: the yeses valid at the time being judged (the tick's or a
            return int(fn(Path(account), day, group, post=post, except_sha=except_sha, dry=dry, now=now))   # test's)
        except TypeError:
            return int(fn(Path(account), day, group, post=post, except_sha=except_sha, dry=dry))
    except Exception:
        return None


def thin(times: list[str], n: int) -> list[str]:
    """n of the day's slot times, spread over the whole list (first and last kept)."""
    if n >= len(times):
        return list(times)
    if n <= 1:
        return times[:1] if n == 1 else []
    step = (len(times) - 1) / (n - 1)
    return sorted({times[int(round(i * step))] for i in range(n)})


def next_slot(account: Path, now: datetime, platform: str | None = None, taken: set[str] | None = None, except_sha: str = "",
              dry: bool = False, group: str | None = None, extra: set[str] | None = None) -> datetime | None:
    """The next free slot from postiz.json "slots" (account time "HH:MM" list), at least MIN_LEAD ahead. None = no slots set."""
    platform = platform or _platform()
    times = slot_table(account, platform)
    if not times:
        return None
    taken = taken_slots(account, except_sha, dry) if taken is None else taken
    start = now.astimezone(TZ)
    for d in range(LOOKAHEAD_DAYS):
        day = (start + timedelta(days=d)).date()
        day_times = times
        cap = day_cap(account, day, platform, group)
        if cap is not None:                          # the platform's ramp: at most cap posts that day, spread over the window
            gt = _pc_fn(platform, "group_times")     # D-37: the platform's own times for this group (LinkedIn: one fixed
            #                                          slot per author, so one author is never twice within 24 h)
            used = day_used(account, day, platform, group, except_sha=except_sha, dry=dry, now=now)
            used = sum(1 for k in taken if k.startswith(day.isoformat())) if used is None else \
                used + (0 if gt is not None else sum(1 for k in (extra or ()) if k.startswith(day.isoformat())))
            # D-37: with group_times each group has its own slot times, so a slot planned this tick for ANOTHER group
            # (another author) never counts against this one; a planned slot of the same group is in 'taken' anyway
            if used >= cap:
                continue
            if gt is not None:
                try:
                    day_times = list(gt(Path(account), day, group, times))
                except Exception:
                    day_times = []                   # fail closed: no slot that day, never a guess
            elif group != "story":
                day_times = thin(times, cap)
        for t in day_times:
            try:
                slot = datetime.strptime(f"{day.isoformat()} {t}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
            except ValueError:
                continue
            if slot >= start + MIN_LEAD and slot.isoformat()[:16] not in taken:
                return slot
    return None


HANDOFF = timedelta(hours=1)      # a pack yes lasts at least until its planned slot + this (V3 final B F-H1)


_SLOT_IN_WHY = re.compile(r"; slot (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}[^;\s]*)")


def reserved_slots(account: Path, now: datetime, except_sha: str = "") -> dict[str, str]:
    """{sha: slot key} the owner's still-valid yeses reserved for posts not handed over yet (the slot shown with his yes,
    V3 final B): another post never takes it, so the yes that covers exactly that slot never expires unsent."""
    out = {}
    led = approval.ledger(account)
    sent = taken_slots(account, "", True)
    for sha, r in led.last.items():
        if sha == except_sha or r.get("kind") != "post" or r.get("decision") != "yes" or not led.valid_yes(sha, now):
            continue
        m = _SLOT_IN_WHY.search(r.get("why", "") or "")
        if m:
            k = _slot_key(m.group(1))
            if k and k not in sent and not already_sent(account, sha, r.get("at", "")):
                out[sha] = k
    return out


def planned_slot(account: Path, post: Path, now: datetime, extra_taken: set[str] | None = None) -> datetime | None:
    """The slot this post would get now (the same choice prepare() makes, without its checks): the approval list shows it
    and the owner's yes for it lasts until that slot + HANDOFF (a 3-a-week cadence can put the slot past 48 h)."""
    try:
        text = Path(post).read_text(encoding="utf-8")
    except OSError:
        return None
    account = Path(account)
    digest = approval.file_hash(post)
    p = platforms.active()
    pc = platforms._import(p, p.hooks["post_check"]) if p.hooks.get("post_check") else None
    group = pc.slot_group(text) if pc is not None and hasattr(pc, "slot_group") else None
    dry = (account / "board" / "published_dryrun.csv").exists()
    at = checker.field(text, "Publish at")
    if at:
        slot = parse_at(at)
        return snap_to_lane(slot) if slot is not None else None
    taken = taken_slots(account, digest, dry) | set(extra_taken or ()) | set(reserved_slots(account, now, digest).values())
    pref = pc.preferred_slot(text, now, MIN_LEAD) if pc is not None and hasattr(pc, "preferred_slot") else None
    pref = snap_to_lane(pref) if pref is not None else None
    if pref is not None and _slot_key(pref.isoformat()) not in taken:
        return pref
    try:
        return next_slot(account, now, taken=taken, except_sha=digest, dry=dry, group=group, extra=set(extra_taken or ()))
    except Exception:
        return None


def prepare(account: Path, post: Path, niche: str | None = checker.ACTIVE, now: datetime | None = None, check_sent: bool = True,
            strict_media: bool = True, spec: bool = True, dry: bool = False, jit: bool = True,
            extra_taken: set[str] | None = None, sender: str = "postiz") -> Result:
    """account = accounts/<a>/<platform data_dir>. Checks run cheapest first: PAUSE, checker, the owner's yes, already sent, then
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
    p0 = platforms.active()
    pc0 = platforms._import(p0, p0.hooks["post_check"]) if p0.hooks.get("post_check") else None
    if pc0 is not None and hasattr(pc0, "route"):        # D-37: one sender per post (LinkedIn: postiz | api | hand)
        want = pc0.route(text)
        if want != sender:
            return Result(False, f"{ROUTED} the {want} sender sends this post, not {sender}")
    if pc0 is not None and hasattr(pc0, "send_gate"):    # D-37: a second yes the platform needs (fail closed)
        try:
            gate = pc0.send_gate(Path(account), text, digest, now)
        except Exception as e:
            gate = f"the platform's send gate failed ({type(e).__name__}): held"
        if gate:
            return Result(False, f"{WAIT_GATE}: {gate}")
    if any(w["sha256"] != digest and w["path"] == approval._rel(account, post) for w in approval.pending_withdraws(account)):
        return Result(False, "waiting: the old version of this post is still in Postiz; it is removed first (never two)")
    if check_sent and already_sent(account, digest, yes.get("at", "")):
        return Result(False, "already sent")
    main = approval._main_media(account, text)
    other = approval.sent_media(account, except_sha=digest).get(main) if main else None
    if other and other != approval._rel(account, post):
        return Result(False, f"already sent: its video {main.split(':', 1)[0]} went out as {other} (one video, one upload; never a double post)")
    missing, media_now = approval.media_state(account, text)
    if missing:
        return Result(False, "media missing in the edited inbox: " + ", ".join(missing))
    if yes.get("media_sha256", "") != media_now:
        return Result(False, "media changed after the owner's yes: needs a new yes")
    inbox = Path(approval._cfg(account).get("edited_inbox", "") or ".")
    names = [n.strip() for n in checker.field(text, "Media").split(",") if n.strip() and n.strip().lower() not in ("none", "-", "<file>")]
    cover = [n.strip() for n in checker.field(text, "Cover").split(",") if n.strip() and n.strip().lower() not in ("none", "-")]
    paths: dict[str, Path] = {}
    for n in names + cover:
        f, why = approval.media_file(inbox, n, account)
        if f is None:
            return Result(False, f"media {n}: {why} (D-16: a regular mp4/mov/m4v/jpg/png file inside the edited inbox, "
                                 "or designs/<folder>/slide_NN.png made by the renderer)")
        paths[n] = f
    p = platforms.active()
    pc = platforms._import(p, p.hooks["post_check"]) if p.hooks.get("post_check") else None
    fields = pc.sender_fields(text) if pc is not None and hasattr(pc, "sender_fields") else {}
    group = pc.slot_group(text) if pc is not None and hasattr(pc, "slot_group") else None     # e.g. Facebook feed | story
    extra: list[str] = []
    if p.hooks.get("postiz_settings"):
        for n in platforms._import(p, p.hooks["postiz_settings"]).extra_media(text):   # YouTube: the thumbnail
            if n not in paths:
                f, why = approval.media_file(inbox, n, account)
                if f is None:
                    return Result(False, f"media {n}: {why}")
                paths[n] = f
            extra.append(n)
    warns: list[str] = []
    if spec:
        role = "reel" if len(names) == 1 and Path(names[0]).suffix.lower() in VIDEO else "media"
        fails, warns = media_spec.check([(paths[n], role) for n in names] + [(paths[n], "cover") for n in cover],
                                        strict=strict_media, ig=account)
        if fails:
            return Result(False, "media spec: " + "; ".join(fails[:3]))
        if hasattr(media_spec, "check_post"):                    # YouTube: a Short <= 180 s and vertical, a long video horizontal
            fails, w2 = media_spec.check_post(text, paths, strict=strict_media)
            if fails:
                return Result(False, "media spec: " + "; ".join(fails[:3]))
            warns += w2
    if cover and p.id == "instagram":
        warns.append("cover image is not sent to Instagram (Postiz has no cover-image setting; verify on install): "
                     "'Cover frame: <seconds>' sets the reel's cover frame; the Cover file is for the owner's review only")
    now = now or fileio.utcnow().astimezone(TZ)
    at = checker.field(text, "Publish at")
    if at:
        slot = parse_at(at)
        if slot is None:
            return Result(False, f"'Publish at: {at[:30]}' is not a date (use YYYY-MM-DD HH:MM, {_tzl()})")
        if slot < now + MIN_LEAD:
            return Result(False, f"slot {at} has passed (or is under 15 minutes away): a new slot needs a new yes (C1)")
        ws, we = window(account)
        m = slot.astimezone(TZ).hour * 60 + slot.astimezone(TZ).minute
        if not ws <= m <= we:
            return Result(False, f"slot {at} is outside the posting window (D-24): give it a time inside the window, then a new yes")
        snapped = snap_to_lane(slot)                     # V3 R4-L4: off another team's lane minute (1-4 min later)
        sm = snapped.astimezone(TZ).hour * 60 + snapped.astimezone(TZ).minute
        slot = snapped if ws <= sm <= we else slot.astimezone(TZ).replace(second=0, microsecond=0) - timedelta(minutes=1 + slot_offset() // 15)
        day = slot.astimezone(TZ).date()
        cap = day_cap(account, day, None, group)          # VERIFY_FB M3: 'Publish at' goes through the platform's ramp too
        if cap is not None:
            used = day_used(account, day, None, group, post=post, except_sha=digest, dry=dry, now=now)
            if used is not None and _pc_fn(None, "group_times") is None:     # D-37: per-group slots (see next_slot)
                used += sum(1 for k in (extra_taken or ()) if k.startswith(day.isoformat()))
                if used >= cap:
                    return Result(False, f"ramp: {day.isoformat()} already has {used} of {cap} {group or ''} post(s) a day (FD-01): "
                                         "it waits; a later day needs a new 'Publish at' and a new yes")
        slot_from = "post"
    else:
        taken = taken_slots(account, digest, dry) | set(extra_taken or ())     # extra: slots given to other posts this tick
        taken |= set(reserved_slots(account, now, digest).values())          # V3 final B: slots other yeses reserved
        pref = pc.preferred_slot(text, now, MIN_LEAD) if pc is not None and hasattr(pc, "preferred_slot") else None
        pref = snap_to_lane(pref) if pref is not None else None
        if pref is not None and _slot_key(pref.isoformat()) not in taken:
            slot, slot_from = pref, "profile slot"           # e.g. YouTube long_slot 'Tue 18:30' for the long episode (B5)
        else:
            slot, slot_from = next_slot(account, now, taken=taken, except_sha=digest, dry=dry, group=group, extra=set(extra_taken or ())), ""
        own = (postiz_cfg(account).get("slots") or {}).get(_platform())
        slot_from = slot_from or (("postiz.json slots" if own else "posting window") if slot else "postiz find-slot")
    if slot is not None:
        exp = _t(yes.get("expires_at", ""))
        if exp and slot >= exp and slot_from != "post":     # round 2 B: the SYSTEM chose this later slot: the same
            carried = approval.carry_yes(account, yes, slot, now)    # version keeps its yes (up to 14 days after it)
            if carried is not None:
                yes, exp = carried, _t(carried.get("expires_at", ""))
        if exp and slot >= exp:               # VERIFY_PC bug 2: the yes must still be valid AT the slot, not only now
            return Result(False, f"yes ends {exp.astimezone(TZ):%d %b %H:%M} {_tzl()}, before the slot {slot.astimezone(TZ):%d %b %H:%M}: "
                                 "held; the post is offered again for a new yes")
        if jit and not dry and slot > now + horizon(account):
            return Result(False, f"{WAIT_JIT}: slot {slot.astimezone(TZ):%d %b %H:%M} {_tzl()}, handed to Postiz about "
                                 f"{int(horizon(account).total_seconds() // 60)} min before it (D-24)",
                          {"scheduled_at": slot.isoformat(timespec="minutes")})
        if jit and not dry:
            from smm_core import sleep_guard
            held = sleep_guard.hold_reason(Path(account).parent, slot, now, min_horizon_min=MIN_HORIZON_MIN)
            if held:                                        # D-31: never in Postiz while the PC may sleep through the slot
                return Result(False, f"{WAIT_JIT}: slot {slot.astimezone(TZ):%d %b %H:%M} {_tzl()}; {held}",
                              {"scheduled_at": slot.isoformat(timespec="minutes")})
    kind = "video" if names and Path(names[0]).suffix.lower() in VIDEO else "images"
    s = checker.sections(text)
    return Result(True, "ready", {"mode": "queue", "caption": fields.get("description") or s.get("Caption", ""), "sha256": digest,
                                  "media_kind": kind, "media_files": [str(paths[n]) for n in names + extra],
                                  "platform_fields": fields, "post_file": str(post),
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
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    account, post = Path(argv[1]), Path(argv[1]) / argv[2]
    r = prepare(account, post)
    print(("READY" if r.ok else "BLOCKED") + f": {r.reason}")
    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
