#!/usr/bin/env python3
"""plan_check.py — the gate on the weekly plan (plans/IG_plan_<date>.md, ig-19 format) before the auditor reviews it.

    python3 03_Instagram/tools/plan_check.py --file accounts/<a>/instagram/plans/IG_plan_<date>.md [--niche igaming]

Checks: a 'Goal this week:' number; 3-4 slots in the slot table, each with a topic and a source; exactly one
'Experiment:' line; the sections "Last week's verdicts", "Example to copy / to avoid per slot" (a GOOD and a BAD example
for every slot), "Owner to-dos" and "Counter-point / risk"; no blocked iGaming phrases. Exit 1 on any FAIL.
"""
import argparse, re, sys
from pathlib import Path

import _common  # noqa: F401
from smm.checker import IGAMING_BLOCKED

SECTIONS = ["Last week's verdicts", "Example to copy / to avoid per slot", "Owner to-dos", "Counter-point / risk"]


def check(text, niche=""):
    fails = []
    if not re.search(r"^Goal this week:\s*\S*\d", text, re.M):
        fails.append("no 'Goal this week: <number>' line")
    rows = [l for l in text.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
    slots = [r for r in rows if len(r.split("|")) >= 6]
    if not 3 <= len(slots) <= 4:
        fails.append(f"{len(slots)} slots (need 3-4)")
    for r in slots:
        c = [x.strip() for x in r.split("|")]
        if not c[3]:
            fails.append(f"slot {c[1]} has no topic")
        if not c[4] or c[4] in ("-", "?"):
            fails.append(f"slot {c[1]} has no source")
    n = len(re.findall(r"^Experiment:", text, re.M))
    if n != 1:
        fails.append(f"{n} 'Experiment:' lines (need exactly one)")
    for s in SECTIONS:
        if not re.search(r"^##\s+" + re.escape(s), text, re.M):
            fails.append(f"missing section: ## {s}")
    ex = text.split("## Example to copy / to avoid per slot", 1)[-1].split("\n## ", 1)[0]
    if slots and (len(re.findall(r"\bGOOD\b", ex)) < len(slots) or len(re.findall(r"\bBAD\b", ex)) < len(slots)):
        fails.append("every slot needs a GOOD and a BAD example (EXAMPLES_INDEX)")
    if niche == "igaming":
        low = text.lower()
        fails += [f"blocked phrase (C7): '{w}'" for w in IGAMING_BLOCKED if re.search(r"\b" + re.escape(w) + r"\b", low)]
    return fails


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default="")
    ap.add_argument("--niche", default="")
    a = ap.parse_args()
    fails = check(Path(a.file).read_text(encoding="utf-8"), a.niche)
    for f in fails:
        print("FAIL", f)
    print("PLAN CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
