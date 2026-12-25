#!/usr/bin/env python3
"""verdict_check.py — a review file must give a clear verdict the runner can act on (no AI, no network).

    python3 03_Instagram/tools/verdict_check.py --file accounts/<a>/instagram/checks/<review>.md --account A --root .

- Pack review (checks/IG_pack_<date>.md, IG Manager): one line per post file of the newest pack/<week>/ folder and of its
  newest day folder pack/<week>/<date>/ (the daily batch), starting with the post's path:
  '<week>/post_<n>.md: PASS ...', '<week>/<date>/post_<n>.md: REJECT <rule IDs> <fix>'. A REJECT must name a rule ID
  on that line.
- Plan review and draft review (auditor): exactly one 'Verdict: PASS' or 'Verdict: FAIL' line (a draft review may use
  PREDICTED GOOD / BAD / MIXED instead). A FAIL must name a rule ID (RR-12, HK-06, C7 ...) next to it.
A FAIL verdict is a valid review: the runner then holds the next step (captions wait, the plan or script is redone once).
Exit 1 only when the verdict is missing or unclear.
"""
import argparse, re, sys
from pathlib import Path

RULE = re.compile(r"\b(RR|HK|CL|EX|F|C|D)-?\d{1,3}\b")
VERDICT = re.compile(r"^\s*\**\s*verdict\**\s*:\s*\**\s*(pass|fail|reject)\b(.*)$", re.I | re.M)


def pack_posts(ig):
    weeks = sorted(p for p in (ig / "pack").iterdir() if p.is_dir()) if ig and (ig / "pack").is_dir() else []
    if not weeks:
        return []
    w = weeks[-1]
    days = sorted(d for d in w.iterdir() if d.is_dir())
    return sorted(w.glob("post_*.md")) + (sorted(days[-1].glob("post_*.md")) if days else [])


def check(text, name, ig=None):
    fails = []
    if name.startswith("IG_pack_"):
        posts = pack_posts(ig)
        lines = text.splitlines()
        for p in posts:
            key = p.relative_to(ig / "pack").as_posix()
            line = next((ln for ln in lines if re.match(r"^\s*[-*]?\s*\**\s*" + re.escape(key) + r"\b", ln)), "")
            if not re.search(r"\b(PASS|REJECT)\b", line):
                fails.append(f"no PASS/REJECT line starting with {key}")
            elif "REJECT" in line and not RULE.search(line.split("REJECT", 1)[1]):
                fails.append(f"REJECT without a rule ID for {key}")
        if not posts:
            fails.append("no pack/<week>/post_*.md files to review")
        return fails
    ms = list(VERDICT.finditer(text))
    pred = re.search(r"PREDICTED (GOOD|BAD|MIXED)", text)
    if len(ms) > 1 and len({m.group(1).lower() for m in ms}) > 1:
        fails.append(f"{len(ms)} 'Verdict:' lines that disagree: write exactly one")
    m = ms[-1] if ms else None
    if not m and not pred:
        fails.append("no 'Verdict: PASS|FAIL' line")
    bad = (m and m.group(1).lower() != "pass") or (pred and pred.group(1) == "BAD")
    if bad:
        near = (m.group(2) if m else "") + " " + "\n".join(ln for ln in text.splitlines() if re.search(r"\b(FAIL|REJECT|BAD)\b", ln))
        if not RULE.search(near):
            fails.append("FAIL verdict without a rule ID next to it (on the verdict line or a FAIL/REJECT line)")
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
