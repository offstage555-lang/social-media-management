#!/usr/bin/env python3
"""plan_check.py — the gate on the weekly plan (plans/IG_plan_<date>.md, ig-19 format) before the auditor reviews it.

    python3 03_Instagram/tools/plan_check.py --file accounts/<a>/instagram/plans/IG_plan_<date>.md [--niche igaming]

Checks: a 'Goal this week:' number; the slot table (the table whose header starts with '| Slot |'; other tables, such as
the verdicts, are never counted as slots) with 3 slots up to the volume cap (--max-per-day, default 17, x 7 days = 119;
with a 'Day' column each day holds at most --max-per-day), each with a topic and a source; exactly one 'Experiment:' line
(one experiment a week); the sections "Last week's verdicts", "Example to copy / to avoid per slot", "Owner to-dos" and
"Counter-point / risk"; a GOOD and a BAD example per slot for a main-grid plan (up to 4 slots), per format for a volume plan;
no blocked iGaming phrases. Exit 1 on any FAIL.
"""
import argparse, re, sys
from pathlib import Path

import _common  # noqa: F401
from smm.checker import IGAMING_BLOCKED

SECTIONS = ["Last week's verdicts", "Example to copy / to avoid per slot", "Owner to-dos", "Counter-point / risk"]


MAX_PER_DAY = 17


def slot_table(text):
    """(header cells, rows) of the first table whose header row starts with 'Slot'."""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")] if ln.strip().startswith("|") else []
        if cells and cells[0].lower() == "slot":
            rows = []
            for nxt in lines[i + 1:]:
                if not nxt.strip().startswith("|"):
                    break
                c = [x.strip() for x in nxt.strip().strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", x) for x in c if x):
                    continue
                rows.append(c)
            return [c.lower() for c in cells], rows
    return [], []


def check(text, niche="", max_per_day=MAX_PER_DAY):
    fails = []
    if not re.search(r"^Goal this week:\s*\S*\d", text, re.M):
        fails.append("no 'Goal this week: <number>' line")
    head, slots = slot_table(text)
    if not head:
        fails.append("no slot table (a table whose header starts with '| Slot |')")
    cap = max_per_day * 7
    if not 3 <= len(slots) <= cap:
        fails.append(f"{len(slots)} slots (need 3 to {cap}: at most {max_per_day} a day)")

    def ci(*names):
        return next((i for i, h in enumerate(head) if any(n in h for n in names)), None)
    t_i, s_i, d_i, f_i = ci("topic"), ci("source"), ci("day", "date"), ci("format")
    t_i = 2 if t_i is None else t_i
    s_i = 3 if s_i is None else s_i
    per_day = {}
    for c in slots:
        name = c[0] if c else "?"
        if t_i >= len(c) or not c[t_i]:
            fails.append(f"slot {name} has no topic")
        if s_i >= len(c) or not c[s_i] or c[s_i] in ("-", "?"):
            fails.append(f"slot {name} has no source")
        if d_i is not None and d_i < len(c):
            per_day[c[d_i]] = per_day.get(c[d_i], 0) + 1
    for day, n in per_day.items():
        if n > max_per_day:
            fails.append(f"{n} slots on {day} (max {max_per_day} a day)")
    n = len(re.findall(r"^Experiment:", text, re.M))
    if n != 1:
        fails.append(f"{n} 'Experiment:' lines (need exactly one)")
    for s in SECTIONS:
        if not re.search(r"^##\s+" + re.escape(s), text, re.M):
            fails.append(f"missing section: ## {s}")
    ex = text.split("## Example to copy / to avoid per slot", 1)[-1].split("\n## ", 1)[0]
    if len(slots) <= 4:
        need = len(slots)
        msg = "every slot needs a GOOD and a BAD example (EXAMPLES_INDEX)"
    else:                                              # volume plan: one GOOD and one BAD per format is enough
        need = len({c[f_i].lower() for c in slots if f_i is not None and f_i < len(c) and c[f_i]}) or 1
        msg = "a volume plan needs a GOOD and a BAD example per format (EXAMPLES_INDEX)"
    if slots and (len(re.findall(r"\bGOOD\b", ex)) < need or len(re.findall(r"\bBAD\b", ex)) < need):
        fails.append(msg)
    if niche == "igaming":
        low = text.lower()
        fails += [f"blocked phrase (C7): '{w}'" for w in IGAMING_BLOCKED if re.search(r"\b" + re.escape(w) + r"\b", low)]
    return fails


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default="")
    ap.add_argument("--niche", default="")
    ap.add_argument("--max-per-day", type=int, default=MAX_PER_DAY)
    a = ap.parse_args()
    fails = check(Path(a.file).read_text(encoding="utf-8"), a.niche, a.max_per_day)
    for f in fails:
        print("FAIL", f)
    print("PLAN CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
