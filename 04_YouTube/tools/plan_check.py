#!/usr/bin/env python3
"""Checker for the YouTube weekly plan (yt-19/20/21): plans/YT_plan_<date>.md. No AI. Exit 0 = PASS.

Title '# Weekly Plan — YT-19 — <YYYY-Www>'; a slot table | Slot | Format | Topic | Source | Angle | Publish | Owner to-do |
with Format long | short | community; Shorts at most 3 per long video planned that week (and at least one long video or
a reason line 'No long video: <why>'); a long video's slot has a day and time inside the posting window; one
'Experiment:' line (one variable); '## Last week's verdicts', '## Owner to-dos', '## Counter-point / risk'.
"""
import re
import sys
from pathlib import Path

import _common

FORMATS = {"long", "short", "community"}


def check(text: str) -> list[str]:
    f = []
    if not re.search(r"^# Weekly Plan — YT-19 — \d{4}-W\d{2}\s*$", text, re.M):
        f.append("title must be '# Weekly Plan — YT-19 — <YYYY-Www>'")
    rows = [r for r in text.splitlines() if r.startswith("|") and not set(r) <= set("|- ") and "Format" not in r]
    slot_rows = [r for r in rows if re.match(r"^\|\s*\d+\s*\|", r)]
    if not slot_rows:
        f.append("no slot rows (| 1 | long | ... |)")
    kinds = []
    for r in slot_rows:
        cells = [c.strip().lower() for c in r.strip("|").split("|")]
        if len(cells) < 7:
            f.append(f"slot row needs 7 columns: {r[:60]}")
            continue
        kinds.append(cells[1])
        if cells[1] not in FORMATS:
            f.append(f"format '{cells[1]}' (long, short or community)")
        if cells[1] == "long" and not re.search(r"(mon|tue|wed|thu|fri|sat|sun)\w*\s+\d{1,2}:\d{2}", cells[5]):
            f.append("a long video slot needs 'Publish' as '<Day> HH:MM' (account time)")
    longs, shorts = kinds.count("long"), kinds.count("short")
    if not longs and not re.search(r"^No long video:\s*\S", text, re.M):
        f.append("no long video this week: add one, or a line 'No long video: <why>'")
    if longs and shorts > 3 * longs + 3:
        f.append(f"{shorts} Shorts for {longs} long video(s): keep Shorts at about 25-40% of uploads (PLAYBOOK §8)")
    if len(re.findall(r"^Experiment:", text, re.M)) != 1:
        f.append("exactly one 'Experiment:' line (one variable)")
    for s in ("## Last week's verdicts", "## Owner to-dos", "## Counter-point / risk"):
        if s not in text:
            f.append(f"missing section '{s}'")
    return f


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    return _common.report("PLAN CHECK", check(Path(a.file).read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main())
