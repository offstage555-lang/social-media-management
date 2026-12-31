"""LinkedIn volume and slots (LD-02; rules/PLATFORM_FACTS.md LF-13): LinkedIn is NOT a 400-a-month platform.

Per author, from the profile (`platforms.linkedin.posts_per_week`, default host 3 then 4, Page 3):
  HOST  3 a week in weeks 1-4 from the cadence start (Tue, Wed, Thu), then 4 (Tue-Fri); an explicit number in the
        profile is used as given (1-5; 5 adds Monday). Never more than 1 a day.
  PAGE  3 a week (Mon, Wed, Fri); 1-5 allowed. Never more than 1 a day.
  NEWSLETTER  one edition every 2 weeks (Monday, or Tuesday, of weeks 1, 3, 5, ...) when `platforms.linkedin.newsletter` is on; it is
        published by hand by the owner (no API, LF-06). Round 6 (B R5-M1): at most ONE edition per 2-week cycle and
        never two within 7 days (post_check.day_used counts the cycle); an edition that missed its Monday/Tuesday goes
        on the next free weekday of the SAME cycle (reported), never into the next cycle as a second edition. It has
        its own lane time next to the host's, so a HOST post the same day never takes its slot.
Every author has ONE fixed slot a day on the team's :45 lane (`host_time` / `page_time` in the profile, snapped to the
lane; defaults spread over the posting window), so two posts by one author are always 24 h or more apart (LP-10). The
publisher asks group_times() for the author's slot and day_cap() for the day (smm_core.publisher, D-37).
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from smm_core import fileio, profile

HOST_DAYS = {1: [2], 2: [1, 3], 3: [1, 2, 3], 4: [1, 2, 3, 4], 5: [0, 1, 2, 3, 4]}     # weekday numbers (Mon = 0)
PAGE_DAYS = {1: [2], 2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4]}
RAMP_WEEKS = 4                                   # host: 3 a week for 4 weeks, then 4 (LD-02)
GROUPS = ("host", "page", "newsletter")


def _cfg_path(li: Path) -> Path:
    return Path(li) / "config.json"


def start(li: Path, today: date | None = None) -> date:
    """The cadence start: the profile's platforms.linkedin.cadence_start, else the day this team first ran (stored once in
    accounts/<a>/linkedin/config.json li_cadence_start by ensure_start, a Python job), else today. Never writes: agents and
    checkers read it inside the sandbox, where config.json is protected."""
    v = str(profile.get(profile.current(), "platforms.linkedin.cadence_start", "") or "").strip()
    try:
        if v:
            return date.fromisoformat(v[:10])
    except ValueError:
        pass
    cfg = fileio.load_json(_cfg_path(li), {}) or {}
    try:
        return date.fromisoformat(str(cfg.get("li_cadence_start", ""))[:10])
    except ValueError:
        return today or fileio.utcnow().astimezone(profile.TZ).date()


def ensure_start(li: Path, today: date | None = None) -> date:
    """Store the cadence start once (the hourly hand-due job and the collector call this; never inside an agent run)."""
    import os
    d = start(li, today)
    p = _cfg_path(li)
    cfg = fileio.load_json(p, {}) or {}
    if not cfg.get("li_cadence_start") and not str(profile.get(profile.current(), "platforms.linkedin.cadence_start", "") or "").strip() \
            and Path(li).is_dir() and not os.environ.get("SMM_AGENT_RUN"):
        cfg["li_cadence_start"] = d.isoformat()
        fileio.atomic_write_json(p, cfg)
    return d


def _per_week_raw(author: str):
    v = profile.get(profile.current(), "platforms.linkedin.posts_per_week", None)
    if isinstance(v, dict):
        return v.get(author)
    if author == "host" and v not in (None, ""):
        return v
    return None


def per_week(li: Path, author: str, day: date) -> int:
    """Posts a week for this author in the week of `day` (0-5)."""
    raw = _per_week_raw(author)
    try:
        n = int(raw) if raw not in (None, "", "default") else None
    except (TypeError, ValueError):
        n = None
    if author == "host":
        if n is None:
            weeks = (day - start(li, day)).days // 7
            n = 3 if weeks < RAMP_WEEKS else 4
    elif author == "page":
        if not page_on():
            return 0
        n = 3 if n is None else n
    else:
        return 0
    return max(0, min(5, n))


def page_on() -> bool:
    p = profile.current()
    return bool(str(profile.get(p, "platforms.linkedin.company_page", "") or "").strip()) or \
        str(profile.get(p, "platforms.linkedin.lead_profile", "") or "").lower() == "page"


def host_on() -> bool:
    return bool(profile.hosts(profile.current())) or str(profile.get(profile.current(), "platforms.linkedin.lead_profile", "") or "").lower() == "host"


def newsletter_on() -> bool:
    return str(profile.get(profile.current(), "platforms.linkedin.newsletter", "on") or "on").strip().lower() not in ("off", "no", "false")


NL_GAP = 7                                       # days at least between two editions (never bunched)


def nl_anchor(li: Path, day: date) -> date:
    s0 = start(li, day)
    return s0 - timedelta(days=s0.weekday())


def nl_cycle(li: Path, day: date) -> int:
    """The 2-week newsletter cycle of this day (0 = weeks 1-2 from the cadence start)."""
    return (day - nl_anchor(li, day)).days // 14


def nl_cycle_days(li: Path, day: date) -> tuple[date, date]:
    """(Monday, last day) of the cycle of `day`."""
    m = nl_anchor(li, day) + timedelta(days=14 * nl_cycle(li, day))
    return m, m + timedelta(days=13)


def newsletter_late_day(li: Path, day: date) -> bool:
    """A weekday later in the cycle, after its Monday/Tuesday: only for an edition that missed them (day_used: one per
    cycle, NL_GAP days apart, so it is never a second edition)."""
    if not newsletter_on() or not host_on() or day.weekday() > 4 or day < nl_anchor(li, day):
        return False
    m, _ = nl_cycle_days(li, day)
    return day > m + timedelta(days=1)


def newsletter_day(li: Path, day: date) -> bool:
    """Monday or Tuesday of every 2nd week (weeks 1, 3, 5, ...): the owner publishes the edition by hand on the first of
    the two his yes reaches (a draft approved on Monday evening still has Tuesday; the yes lasts 48 h). One edition each."""
    if not newsletter_on() or not host_on() or day.weekday() not in (0, 1):
        return False
    weeks = (day - (start(li, day) - timedelta(days=start(li, day).weekday()))).days // 7
    return weeks % 2 == 0


def days(li: Path, author: str, day: date) -> list[int]:
    n = per_week(li, author, day)
    if author == "host" and not host_on():
        return []
    return (HOST_DAYS if author == "host" else PAGE_DAYS).get(n, [])


def day_cap(li: Path, day: date, group: str | None) -> int:
    """Posts of this author allowed that day: 1 on its days, else 0 (never more than 1 a day per author, LD-02)."""
    g = (group or "host").lower()
    if g == "newsletter":                         # the cycle's one edition: counted by post_check.day_used (round 6)
        return 1 if newsletter_day(li, day) or newsletter_late_day(li, day) else 0
    if day < start(li, day):
        return 0
    return 1 if day.weekday() in days(li, g, day) else 0


def _hm(t: str) -> int | None:
    try:
        h, m = str(t).strip().split(":")
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def author_time(author: str, times: list[str]) -> str:
    """The author's one daily slot from the day's lane times: the profile's host_time / page_time snapped to the nearest
    lane time, else the default (host about 45% into the window, the Page about 15%; never the same time)."""
    if not times:
        return ""
    ts = sorted(t for t in times if t.endswith(":45")) or sorted(times)        # whole-hour lane slots first
    if author == "newsletter":                    # round 6 (B R5-M1): its own time next to the host's, so a HOST post that
        h = author_time("host", times)            # day never takes the edition's slot
        p = author_time("page", times) if page_on() else ""
        i = ts.index(h) if h in ts else 0
        for j in (i + 1, i - 1, i + 2, i - 2):
            if 0 <= j < len(ts) and ts[j] not in (h, p):
                return ts[j]
        return h
    key = "page_time" if author == "page" else "host_time"
    want = _hm(str(profile.get(profile.current(), f"platforms.linkedin.{key}", "") or ""))
    if want is not None:
        return min(ts, key=lambda t: (abs((_hm(t) or 0) - want), t))
    n = len(ts)
    i_host = round(0.45 * (n - 1))
    i_page = round(0.15 * (n - 1))
    if i_page == i_host and n > 1:
        i_page = max(0, i_host - 1) if i_host > 0 else 1
    return ts[i_page if author == "page" else i_host]


def group_times(li: Path, day: date, group: str | None, times: list[str]) -> list[str]:
    g = (group or "host").lower()
    t = author_time(g, times)
    return [t] if t else []


def explain(li: Path, day: date) -> str:
    d0 = day - timedelta(days=day.weekday())
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    h = per_week(li, "host", d0)
    p = per_week(li, "page", d0)
    hd = ", ".join(names[i] for i in days(li, "host", d0)) or "none"
    pd = ", ".join(names[i] for i in days(li, "page", d0)) or "none"
    nl = "newsletter Monday or Tuesday" if newsletter_day(li, d0) else "no newsletter this week"
    return f"host {h} a week ({hd}), Page {p} a week ({pd}), {nl}; max 1 a day per author (LD-02)"
