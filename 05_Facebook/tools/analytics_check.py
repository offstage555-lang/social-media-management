#!/usr/bin/env python3
"""Checker for Facebook analyst reports FB-27..FB-30 (C-67). No AI. Exit 0 = PASS.

  python3 05_Facebook/tools/analytics_check.py --file accounts/<a>/facebook/analysis/FB_reels_<date>.md

Fails when: the title is wrong; the Python numbers block is missing or changed; the analyst's own text uses a number
that is not in the block (dates, IDs, times MM:SS, counts up to 10 and '(estimate: ...)' are allowed); winners are named
while the block says 'no baseline yet'; posts are ranked by raw views; a required section or a receiver's '## For <ID>'
is missing; '## Data gaps' says none while the block lists gaps. Reels and growth reports also need
'## Feedback into captions' (what the next captions, lengths or kinds change because of the numbers).
"""
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402
from analytics import unseal  # noqa: E402

TITLE = re.compile(r"^# .+ — (FB-(?:2[7-9]|30)) — \d{4}-(?:W\d{2}|\d{2}(?:-\d{2})?)\s*$", re.M)
SECTIONS = ["## Findings", "## Why", "## Data gaps", "## Counter-point / risk", "## Next step"]
NUM = re.compile(r"(?<![\w.:/-])(\d[\d,]*(?:\.\d+)?)(%?)(?![\d])")


def norm(x):
    try:
        return round(float(x.replace(",", "")), 2)
    except ValueError:
        return None


def check(text: str) -> list[str]:
    f = []
    m = TITLE.search(text)
    if not m:
        f.append("title must be '# <Title> — FB-xx — <YYYY-MM-DD | YYYY-Www | YYYY-MM>'")
    aid = m.group(1) if m else ""
    body, h = unseal(text)
    if body is None:
        return f + ["the Python numbers block is missing (<!-- numbers:start ... --> ... <!-- numbers:end -->)"]
    if hashlib.sha256(body.encode("utf-8")).hexdigest()[:16] != h:
        f.append("the numbers block was changed; Python writes it and it must stay exactly as it was (C-67)")
    start = text.find("<!-- numbers:start")
    ai = text[:start].split("\n", 1)[-1] + "\n" + text.split("<!-- numbers:end -->", 1)[1]
    recv = re.search(r"<!-- receivers: ([A-Z0-9, -]*) -->", body)
    receivers = [x.strip() for x in recv.group(1).split(",") if x.strip()] if recv else []
    for s in SECTIONS:
        if s not in ai:
            f.append(f"missing section '{s}'")
    if aid in ("FB-28", "FB-29") and "## Feedback into captions" not in ai:
        f.append("missing '## Feedback into captions' (the analytics -> caption loop, FB-31)")
    for r in receivers:
        if f"## For {r}" not in ai:
            f.append(f"missing '## For {r}' (listed receiver)")
    allowed = {norm(x) for x, _ in NUM.findall(body)}
    clean = re.sub(r"https?://\S+", " ", ai)
    clean = re.sub(r"\d[\d,]*(?:\.\d+)?%?\s*\(estimate:[^)]*\)", " ", clean)
    clean = re.sub(r"\(estimate:[^)]*\)", " ", clean)
    clean = re.sub(r"\b(?:FB|FC|FP|FF|FD|HK|RR|CL)-\d+\b|\bD(?:1|7|28)\b|\d{4}-(?:W\d{2}|\d{2}(?:-\d{2})?)|\b\d{1,2}:\d{2}\b|\b0:30\b", " ", clean)
    bad = [x for x, _ in NUM.findall(clean) if (v := norm(x)) is not None and not (v == int(v) and v <= 10) and v not in allowed]
    if bad:
        f.append(f"numbers not in the numbers block: {', '.join(dict.fromkeys(bad[:6]))} — quote the block, or mark '(estimate: <method>)'")
    if "no baseline yet" in body and re.search(r"\b(winner|winners|loser|losers|best|worst|outperform\w*|underperform\w*)\b", ai, re.I):
        f.append("winners/losers named while the block says 'no baseline yet'")
    if re.search(r"\b(most|highest|top|fewest|lowest)\s+(views|likes|comments)\b", ai, re.I):
        f.append("ranking by raw counts; rank by views per post against our own median, or the index")
    if "### Data gaps" in body and "(none)" not in body.split("### Data gaps", 1)[1][:400]:
        sec = ai.split("## Data gaps", 1)[1].split("\n## ", 1)[0] if "## Data gaps" in ai else ""
        if re.search(r"\b(none|no gaps)\b", sec, re.I):
            f.append("'## Data gaps' says none, but the block lists gaps")
    return f


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    fails = check(open(a.file, encoding="utf-8").read())
    print("ANALYTICS CHECK: PASS" if not fails else "ANALYTICS CHECK: FAIL\n" + "\n".join(f"- {x}" for x in fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
