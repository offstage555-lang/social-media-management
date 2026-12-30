#!/usr/bin/env python3
"""Checker for reviews (plan review, draft review, interview review, pack review). No AI. Exit 0 = PASS.

Every review: one 'Verdict: PASS|FAIL' line (a pack review may instead list one line per post) and, for every FAIL,
a 'Fix:' line naming a rule ID (LC-xx, LP-xx, LF-xx, LD-xx, HK-xx, RR-xx, CL-xx or a skill id LI-xx).
Pack review (checks/LI_pack_<date>.md): one line per post file '<week>/<date>/post_<n>.md: PASS|FAIL ...'.
The checker never judges quality: it makes sure the verdict can be read by code (approval list, redo rules).
"""
import re
import sys
from pathlib import Path

import _common

RULE = re.compile(r"\b(LC|LP|LF|LD|HK|RR|CL|LI)-\d{2,3}\b")
POST_LINE = re.compile(r"^\s*[-*]?\s*\**\s*((?:[\w-]+/){1,2}post_\d+\.md)\s*\**\s*[:\-\u2013\u2014|]\s*(.*)$", re.M)


def check(path: Path, text: str) -> list[str]:
    f = []
    posts = POST_LINE.findall(text)
    verdicts = re.findall(r"^\s*\**verdict\**\s*:\s*\**\s*(pass|fail|reject)\b", text, re.I | re.M)
    if path.name.startswith("LI_pack_"):
        if not posts:
            f.append("a pack review lists every post: '<week>/<date>/post_<n>.md: PASS|FAIL ...'")
        for name, rest in posts:
            if not re.search(r"\b(PASS|FAIL|REJECT)\b", rest, re.I):
                f.append(f"{name}: no PASS or FAIL")
            elif re.search(r"\b(FAIL|REJECT)\b", rest, re.I) and not RULE.search(rest):
                f.append(f"{name}: FAIL without a rule ID")
        return f
    if len(verdicts) != 1:
        f.append(f"exactly one 'Verdict: PASS|FAIL' line (found {len(verdicts)})")
    if verdicts and verdicts[0].lower() in ("fail", "reject"):
        fixes = re.findall(r"^\s*[-*]?\s*Fix\s*:.*$", text, re.M | re.I)
        if not fixes or not any(RULE.search(x) for x in fixes):
            f.append("a FAIL needs 'Fix:' lines with rule IDs (what to change and why)")
    return f


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    p = Path(a.file)
    return _common.report("VERDICT CHECK", check(p, p.read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main())
