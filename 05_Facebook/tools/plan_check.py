#!/usr/bin/env python3
"""Checker for the Facebook weekly plan (fb-08/09/10/11): plans/FB_plan_<date>.md. No AI. Exit 0 = PASS.

Title '# Weekly Plan — FB-10 — <YYYY-Www>'; a 'Ramp: <n> a day' line (the cap from fb.ramp for that week, FD-01); a slot
table | # | Day | Time | Region | Kind | Topic | Source | Pillar | with Kind reel | video | text | photo | album | story,
Day Mon..Sun, Time HH:MM inside the posting window, Pillar educational | engagement | ask; per day at most the ramp's
cap of feed posts (stories do not count); one 'Experiment:' line (one variable) (one full 'video' per episode is FP
review work for fb-manager, not checked here);
sections '## Crosspost plan', '## Last week's verdicts', '## Owner to-dos', '## Counter-point / risk'.
Warnings: the 70/20/10 mix (educational / engagement / ask, FP-11), two feed posts of one region under 2 h apart.
"""
import re
import sys
from datetime import date
from pathlib import Path

import _common

KINDS = {"reel", "video", "text", "photo", "album", "story"}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
PILLARS = {"educational", "engagement", "ask"}


def _window(fb: Path | None) -> tuple[int, int]:
    from smm_core import publisher
    try:
        return publisher.window(fb or Path("/nonexistent/facebook"), "facebook")
    except Exception:
        return 600, 1380


def check(text: str, fb: Path | None = None) -> tuple[list[str], list[str]]:
    f, w = [], []
    m = re.search(r"^# Weekly Plan — FB-10 — (\d{4})-W(\d{2})\s*$", text, re.M)
    if not m:
        f.append("title must be '# Weekly Plan — FB-10 — <YYYY-Www>'")
    rm = re.search(r"^Ramp:\s*(\d+)\s*a day", text, re.M)
    if not rm:
        f.append("missing 'Ramp: <n> a day' line (the cap for this week, fb.ramp, FD-01)")
    rows = [r for r in text.splitlines() if re.match(r"^\|\s*\d+\s*\|", r)]
    if not rows:
        f.append("no slot rows (| 1 | Tue | 09:15 | EU | reel | ... |)")
    ws, we = _window(fb)
    per_day: dict[str, int] = {}
    pillars: dict[str, int] = {}
    times: dict[tuple, list[int]] = {}
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) < 8:
            f.append(f"slot row needs 8 columns: {r[:60]}")
            continue
        day, tm, region, kind, pillar = c[1].lower()[:3], c[2], c[3].lower(), c[4].lower(), c[7].lower()
        if day not in DAYS:
            f.append(f"day '{c[1]}' (Mon..Sun)")
        if kind not in KINDS:
            f.append(f"kind '{c[4]}' ({', '.join(sorted(KINDS))})")
        tmm = re.fullmatch(r"(\d{1,2}):(\d{2})", tm)
        if not tmm:
            f.append(f"time '{tm}' is not HH:MM")
        else:
            mins = int(tmm.group(1)) * 60 + int(tmm.group(2))
            if not ws <= mins <= we:
                f.append(f"{c[1]} {tm} is outside the posting window (D-24)")
            if kind != "story":
                times.setdefault((day, region), []).append(mins)
        if kind != "story":
            per_day[day] = per_day.get(day, 0) + 1
        if pillar in PILLARS:
            pillars[pillar] = pillars.get(pillar, 0) + 1
        else:
            f.append(f"pillar '{c[7]}' (educational, engagement or ask)")
    cap = int(rm.group(1)) if rm else 16
    if m and fb is not None:
        from fb import ramp
        try:
            mon = date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
            want = ramp.cap(fb, mon)
            if rm and cap > want:
                f.append(f"'Ramp: {cap} a day' is above this week's cap ({ramp.explain(fb, mon)})")
                cap = want
        except ValueError:
            pass
    for d, n in per_day.items():
        if n > cap:
            f.append(f"{d.title()}: {n} feed posts, above the ramp's {cap} a day (FD-01)")
    for (d, reg), ts in times.items():
        ts.sort()
        if any(b - a < 120 for a, b in zip(ts, ts[1:], strict=False)):
            w.append(f"{d.title()} {reg}: two feed posts under 2 h apart (FP-12)")
    total = sum(pillars.values())
    if total >= 5 and pillars.get("ask", 0) / total > 0.15:
        w.append(f"{pillars.get('ask', 0)} of {total} posts are direct asks: keep the mix near 70/20/10 (FP-11)")
    if len(re.findall(r"^Experiment:", text, re.M)) != 1:
        f.append("exactly one 'Experiment:' line (one variable)")
    for s in ("## Crosspost plan", "## Last week's verdicts", "## Owner to-dos", "## Counter-point / risk"):
        if s not in text:
            f.append(f"missing section '{s}'")
    if re.search(r"\b(boost|ads?)\b", text, re.I) and not re.search(r"\bno (boost|ads?)\b", text, re.I):
        w.append("a boost or ad in the plan: not in scope (FD-06); the owner decides, after legal review")
    return f, w


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file).resolve()
    fb = next((q for q in p.parents if q.name == "facebook"), None)
    fails, warns = check(p.read_text(encoding="utf-8"), fb)
    return _common.report("PLAN CHECK", fails, warns)


if __name__ == "__main__":
    sys.exit(main())
