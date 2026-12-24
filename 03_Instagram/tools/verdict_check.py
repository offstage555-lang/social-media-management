#!/usr/bin/env python3
"""verdict_check.py — a review file must give a clear verdict the runner can act on (no AI, no network).

    python3 03_Instagram/tools/verdict_check.py --file accounts/<a>/instagram/checks/<review>.md --account A --root .

- Pack review (checks/IG_pack_<date>.md, IG Manager): one line per post file of the newest pack/<week>/ folder,
  '<week>/post_<n>.md: PASS ...' or '<week>/post_<n>.md: REJECT <rule IDs> <fix>'. A REJECT must name a rule ID.
- Plan review and draft review (auditor): a 'Verdict: PASS' or 'Verdict: FAIL' line (a draft review may use
  PREDICTED GOOD / BAD / MIXED instead). A FAIL must name a rule ID.
A FAIL verdict is a valid review: the runner then holds the next step (captions wait, the plan or script is redone once).
Exit 1 only when the verdict is missing or unclear.
"""
import argparse, re, sys
from pathlib import Path

RULE = re.compile(r"\b(RR|HK|CL|F|C|EX)-?\d+")


def check(text, name, ig=None):
    fails = []
    if name.startswith("IG_pack_"):
        weeks = sorted(p for p in (ig / "pack").iterdir() if p.is_dir()) if ig and (ig / "pack").is_dir() else []
        posts = sorted(weeks[-1].glob("post_*.md")) if weeks else []
        for p in posts:
            key = f"{p.parent.name}/{p.name}"
            line = next((l for l in text.splitlines() if key in l), "")
            if not re.search(r"\b(PASS|REJECT)\b", line):
                fails.append(f"no PASS/REJECT line for {key}")
            elif "REJECT" in line and not RULE.search(line):
                fails.append(f"REJECT without a rule ID for {key}")
        if not posts:
            fails.append("no pack/<week>/post_*.md files to review")
        return fails
    m = re.search(r"verdict\**\s*:\s*\**\s*(pass|fail|reject)", text, re.I)
    pred = re.search(r"PREDICTED (GOOD|BAD|MIXED)", text)
    if not m and not pred:
        fails.append("no 'Verdict: PASS|FAIL' line")
    bad = (m and m.group(1).lower() != "pass") or (pred and pred.group(1) == "BAD")
    if bad and not RULE.search(text):
        fails.append("FAIL verdict without a rule ID")
    return fails


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default=".")
    ap.add_argument("--niche", default="")
    a = ap.parse_args()
    f = Path(a.file)
    ig = Path(a.root) / "accounts" / a.account / "instagram" if a.account else f.parent.parent
    fails = check(f.read_text(encoding="utf-8"), f.name, ig)
    for x in fails:
        print("FAIL", x)
    print("VERDICT CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
