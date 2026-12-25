#!/usr/bin/env python3
"""Checker for analytics reports IG-10..IG-18 (owner clause C-67, analytics blueprint §6). No AI. Exit 0 = pass.

  python3 analytics_check.py --file accounts/<a>/instagram/analysis/IG_reels_<date>.md

The seal next to the block catches an accidental edit; the runner also keeps the block it wrote and compares (an agent that
recomputes the seal still fails there). The receivers line sits inside the sealed block.
Fails when: the title is wrong; the Python numbers block is missing or was changed; the AI's own text (before or after the block) uses a number that
is not in the block (dates, IDs, snapshot names, counts up to 10, times and numbers marked '(estimate: …)' are allowed);
winners/losers are named while the block says 'no baseline yet'; posts are ranked by raw counts; IG-11 claims an exact
drop second without an owner screenshot (F20); a required section or a receiver's '## For <ID>' section is missing.
"""
import argparse, hashlib, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics import unseal  # noqa: E402

TITLE = re.compile(r"^# .+ — (IG-(?:09|1[0-8])) — \d{4}-(?:W\d{2}|\d{2}(?:-\d{2})?)\s*$", re.M)
SECTIONS = ["## Findings", "## Why", "## Data gaps", "## Counter-point / risk", "## Next step"]
NUM = re.compile(r"(?<![\w.:/-])(\d[\d,]*(?:\.\d+)?)(%?)(?![\d])")


def norm(x):
    try:
        return round(float(x.replace(",", "")), 2)
    except ValueError:
        return None


def check(text):
    f = []
    m = TITLE.search(text)
    if not m:
        f.append("title must be '# <Title> — IG-xx — <YYYY-MM-DD | YYYY-Www | YYYY-MM>'")
    aid = m.group(1) if m else ""
    body, h = unseal(text)
    if body is None:
        return f + ["the Python numbers block is missing (<!-- numbers:start ... --> ... <!-- numbers:end -->)"]
    if hashlib.sha256(body.encode("utf-8")).hexdigest()[:16] != h:
        f.append("E-19: the numbers block was changed; it is written by Python and must stay exactly as it was")
    start = text.find("<!-- numbers:start")
    ai = text[:start].split("\n", 1)[-1] + "\n" + text.split("<!-- numbers:end -->", 1)[1]   # ALL text outside the block (not the title)
    recv = re.search(r"<!-- receivers: ([A-Z0-9, -]*) -->", body) or re.search(r"<!-- receivers: ([A-Z0-9, -]*) -->", text)
    receivers = [x.strip() for x in recv.group(1).split(",") if x.strip()] if recv else []
    for s in SECTIONS:
        if s not in ai:
            f.append(f"missing section '{s}'")
    for r in receivers:
        if f"## For {r}" not in ai:
            f.append(f"missing '## For {r}' (listed receiver)")
    # numbers in the AI's own text must come from the block
    allowed = {norm(x) for x, _ in NUM.findall(body)}
    clean = re.sub(r"https?://\S+", " ", ai)
    clean = re.sub(r"\d[\d,]*(?:\.\d+)?%?\s*\(estimate:[^)]*\)", " ", clean)      # a number marked as an estimate
    clean = re.sub(r"\(estimate:[^)]*\)", " ", clean)
    clean = re.sub(r"\bper 1,?000\b|\b1,?000 reach\b|\b100 followers\b|\b3[- ]second", " ", clean)   # units and fixed rules, not data
    clean = re.sub(r"\b(?:IG|VE|SD|R|AW|RW|C|D|E|F|J|M)-?\d+\b|\bS(?:1|24|72|7|28)\b|\d{4}-(?:W\d{2}|\d{2}(?:-\d{2})?)|\b\d{1,2}:\d{2}\b", " ", clean)
    bad = []
    for x, _ in NUM.findall(clean):
        v = norm(x)
        if v is None or (v == int(v) and v <= 10):
            continue
        if v not in allowed:
            bad.append(x)
    if bad:
        f.append(f"numbers not in the numbers block: {', '.join(dict.fromkeys(bad[:6]))} — quote the block, or mark '(estimate: <method>)'")
    if "no baseline yet" in body and re.search(r"\b(winner|winners|loser|losers|best|worst|outperform\w*|underperform\w*)\b", ai, re.I):
        f.append("winners/losers named while the block says 'no baseline yet' (METRICS_DICTIONARY §1: fewer than 10 posts)")
    if re.search(r"\b(most|highest|top|fewest|lowest)\s+(likes|views|comments|reach)\b", ai, re.I):
        f.append("ranking by raw counts; rank by per-1,000-reach ratios or the index")
    if aid == "IG-11" and re.search(r"\b(?:at|drop(?:s|ped)?\s+(?:at|after))\s+(?:second\s+)?\d+(?:\.\d+)?\s*(?:s|sec|seconds)\b", ai, re.I) and "screenshot" not in ai.lower():
        f.append("exact drop second claimed without an owner screenshot (PLATFORM_FACTS F20: no retention graph in the API)")
    if "### Data gaps" in body and "(none)" not in body.split("### Data gaps", 1)[1][:400]:
        sec = ai.split("## Data gaps", 1)[1].split("\n## ", 1)[0] if "## Data gaps" in ai else ""
        if re.search(r"\b(none|no gaps)\b", sec, re.I):
            f.append("'## Data gaps' says none, but the block lists gaps for this period")
    return f


def main():
    p = argparse.ArgumentParser(); p.add_argument("--file", required=True); p.add_argument("--account"); p.add_argument("--root", help="repo root that holds accounts/ (SMM_ROOT is not read; pass --root)")
    p.add_argument("--niche", help="accepted for the runner's uniform checker call; not used")
    a = p.parse_args()
    fails = check(open(a.file, encoding="utf-8").read())
    print("ANALYTICS CHECK: PASS" if not fails else "ANALYTICS CHECK: FAIL\n" + "\n".join(f"- {x}" for x in fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
