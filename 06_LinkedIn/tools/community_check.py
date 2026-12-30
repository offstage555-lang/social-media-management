#!/usr/bin/env python3
"""community_check.py — the gate on LinkedIn reply drafts and the host's daily comment list before the owner sees them
(no AI, no network). Files: community/LI_comment-drafts_<date>_<HHMM>.md (format: src/li/community.py), LI_crisis_...,
LI_engage_<date>.md (LI-27), research/LI_audience_questions_<date>.md (LI-06).

    python3 06_LinkedIn/tools/community_check.py --file accounts/<a>/linkedin/community/LI_comment-drafts_<date>_<HHMM>.md [--niche <pack id>]

Every reply draft has a kind (comment_reply | hand_reply), an author (HOST | PAGE), a target and a template ID; 12+
words that answer the commenter's point, at most 1,250 characters; no links, prices, DM pushes, password or payment
asks, no blocked words of the niche pack; a sensitive item has no draft (flag P1). A crisis file needs 'P1:' lines or
'- none'. The daily comment list: 8-20 items, each with a target (a peer voice from the profile, a topic, or an
identifier the owner handed in; never a fetched page) and an angle of 12+ words that adds something (no 'Great post',
no link), and the line saying the host writes and posts them himself (LP-16).
"""
import re
import sys
from pathlib import Path

import _common


def check_engage(text: str, niche=None) -> list[str]:
    from li import community
    fails = []
    items = re.split(r"^##\s+\d+[.)]?\s*", text, flags=re.M)[1:]
    if not 8 <= len(items) <= 20:
        fails.append(f"{len(items)} items (8-20 a day, LP-16)")
    for i, it in enumerate(items, 1):
        tgt = re.search(r"^\s*target\s*:\s*(.+)$", it, re.M | re.I)
        ang = re.search(r"^\s*angle\s*:\s*(.+)$", it, re.M | re.I)
        if not tgt:
            fails.append(f"item {i}: no 'target:' (a peer voice, a topic or the owner's hand-in identifier)")
        if not ang or len(re.findall(r"[\w'-]+", ang.group(1))) < 12:
            fails.append(f"item {i}: 'angle:' of 12+ words that adds a point, a number or a question (LP-16)")
        elif community.GENERIC.search(ang.group(1)) or re.search(r"\bgreat (post|point)\b", ang.group(1), re.I):
            fails.append(f"item {i}: a generic angle ('great post'): add something real")
        if ang and community.LINK.search(ang.group(1)):
            fails.append(f"item {i}: a link in the angle (no links in comments)")
    if not re.search(r"host (writes|posts)[^\n]*(himself|herself|themselves|by hand)", text, re.I):
        fails.append("the list must say the host writes and posts the comments himself, by hand (never automated, LF-15)")
    if re.search(r"\b(auto[- ]?comment|schedule (the )?comments?|bot|extension|browser automation)\b", text, re.I) and \
            not re.search(r"\bnever\b", text, re.I):
        fails.append("no automated comments (LF-15)")
    if niche:
        from smm_core.niche import phrase_problems
        fails += phrase_problems(text, niche)
    return fails


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    from li import community
    p = Path(a.file)
    text = p.read_text(encoding="utf-8")
    if p.name.startswith("LI_audience_questions_"):
        fails = community.check_audience(p)
    elif p.name.startswith("LI_engage_"):
        fails = check_engage(text, a.niche or None)
    elif p.name.startswith("LI_crisis_"):
        fails = [] if re.search(r"^(P1:|- none)", text, re.M) else ["a crisis file has 'P1: <what and why>' lines or '- none'"]
    else:
        fails = community.check_file(p, a.niche or None)
    return _common.report("COMMUNITY CHECK", fails)


if __name__ == "__main__":
    sys.exit(main())
