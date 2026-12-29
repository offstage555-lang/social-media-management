"""The Facebook posts-a-day ramp (owner decision FD-01, D-34; profile platforms.facebook.ramp, default "on").

Weeks 1-2 after the first Facebook post: 3 a day. Weeks 3-4: 6 a day. From week 5 the cap moves once a week by the
Page's own numbers (data/FB_posts.csv, written only by tools/fb_collect.py):
  views per post last week >= 80% of the two weeks before  -> +2 a day (the views hold)
  (like for like, VERIFY_FB H2: both windows use the SAME snapshot, D1 when both have it, else D7, else D28; the
  collector writes one row per post and snapshot, and a newer post simply has fewer snapshots)
  views per post last week <  60% of the two weeks before  -> -2 a day (never under 3)
  otherwise, or fewer than 3 posts in either window          -> unchanged
always at most the profile's posts_per_day (hard max 16, D-24). Ramp "off": posts_per_day from day one.
The start is the profile's platforms.facebook.ramp_start (YYYY-MM-DD) or the first post in the senders' logs; before
the first post it is week 1. Pure function of files Python writes (no state an agent could change).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

from smm_core import fileio, modes, profile

STAGES = ((14, 3), (28, 6))         # (days since start, cap) for weeks 1-2 and 3-4
STEP, FLOOR, HARD_MAX = 2, 3, 16
HOLD, DROP, MIN_POSTS = 0.8, 0.6, 3


def _on() -> bool:
    return str(profile.get(profile.current(), "platforms.facebook.ramp", "on") or "on").strip().lower() not in ("off", "no", "false", "0")


def max_cap() -> int:
    try:
        n = int(profile.current().get("posts_per_day") or HARD_MAX)
    except (TypeError, ValueError):
        n = HARD_MAX
    return max(1, min(HARD_MAX, n))


def start(fb: Path) -> date | None:
    raw = str(profile.get(profile.current(), "platforms.facebook.ramp_start", "") or "").strip()
    if raw:
        try:
            return date.fromisoformat(raw[:10])
        except ValueError:
            pass
    first = None
    names = ["published.csv", "postiz_log.csv", "fb_api_log.csv"]
    if not any(fileio.read_rows(Path(fb) / "board" / n) for n in names):
        names.append("published_dryrun.csv")              # a dry-run test account only (a real one has the senders' logs)
    for name in names:
        for r in fileio.read_rows(Path(fb) / "board" / name):
            if not modes.taken(r, dry=True):                     # the engine's one shared list (V3 R7-2)
                continue
            t = fileio.parse_time(r.get("scheduled_at") or r.get("time") or "")
            if t:
                d = t.astimezone(profile.TZ).date()
                first = d if first is None or d < first else first
    return first


def _vpp(rows: list[dict], a: date, b: date, snap: str = "") -> tuple[float, int]:
    """Views per post of the posts made in [a, b), from ONE snapshot (D1, D7 or D28) so both windows compare alike."""
    seen: dict[str, float] = {}
    for r in rows:
        if snap and r.get("snapshot") != snap:
            continue
        t = fileio.parse_time(r.get("created_time", ""))
        if not t:
            continue
        d = t.astimezone(profile.TZ).date()
        if a <= d < b:
            try:
                seen[r.get("post_id", "")] = float(r.get("views") or 0)
            except ValueError:
                continue
    n = len(seen)
    return (sum(seen.values()) / n if n else 0.0), n


def cap(fb: Path, day: date | datetime) -> int:
    """Posts allowed on this day (account time)."""
    if isinstance(day, datetime):
        day = day.astimezone(profile.TZ).date()
    top = max_cap()
    if not _on():
        return top
    s = start(fb)
    if s is None or day < s:
        return min(top, STAGES[0][1])
    age = (day - s).days
    for until, c in STAGES:
        if age < until:
            return min(top, c)
    rows = fileio.read_rows(Path(fb) / "data" / "FB_posts.csv")
    level = STAGES[-1][1]
    wk = s + timedelta(days=STAGES[-1][0])
    while wk + timedelta(days=7) <= day:          # one decision at each week boundary after week 4
        wk += timedelta(days=7)
        last = before = 0.0
        n1 = n2 = 0
        for snap in ("D1", "D7", "D28"):                   # the first snapshot both windows have enough of (like for like)
            last, n1 = _vpp(rows, wk - timedelta(days=7), wk, snap)
            before, n2 = _vpp(rows, wk - timedelta(days=21), wk - timedelta(days=7), snap)
            if n1 >= MIN_POSTS and n2 >= MIN_POSTS:
                break
        if n1 >= MIN_POSTS and n2 >= MIN_POSTS and before > 0:
            if last >= HOLD * before:
                level = min(top, level + STEP)
            elif last < DROP * before:
                level = max(FLOOR, level - STEP)
    return max(1, min(top, level))


def explain(fb: Path, day: date) -> str:
    s = start(fb)
    c = cap(fb, day)
    if not _on():
        return f"ramp off: {c} a day (posts_per_day)"
    if s is None:
        return f"ramp week 1 (no Facebook post yet): {c} a day"
    return f"ramp week {(day - s).days // 7 + 1} (since {s.isoformat()}): {c} a day (max {max_cap()})"
