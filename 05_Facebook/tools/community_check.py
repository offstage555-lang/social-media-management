#!/usr/bin/env python3
"""community_check.py — the gate on Facebook comment and Messenger reply drafts before the owner sees them (no AI, no
network). Files: community/FB_comment-drafts_<date>_<HHMM>.md, FB_dm-drafts_..., FB_crisis_... (format: src/fb/community.py).

    python3 05_Facebook/tools/community_check.py --file accounts/<a>/facebook/community/FB_comment-drafts_<date>_<HHMM>.md [--niche <pack id>]

Every draft has a kind, a target and a template ID; at most 300 characters; no links, no prices or discounts, no
password or payment asks, no blocked words of the account's niche pack; a sensitive item has no draft (flag P1). A crisis
file needs a 'P1:' line or '- none'. research/FB_audience_questions_<date>.md (for FB-06) must be de-identified: no
collected id, handle, link or 8+ words copied from a comment or message. Meta's windows (Messenger 24 h, private reply 7 days) are checked again when the
owner approves and when the sender sends.
"""
import re
import sys
from pathlib import Path

import _common


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    from fb import community
    p = Path(a.file)
    text = p.read_text(encoding="utf-8")
    if p.name.startswith("FB_audience_questions_"):
        fails = community.check_audience(p)
    elif p.name.startswith("FB_crisis_"):
        fails = [] if re.search(r"^(P1:|- none)", text, re.M) else ["a crisis file has 'P1: <what and why>' lines or '- none'"]
    else:
        fails = community.check_file(p, a.niche or None)
    return _common.report("COMMUNITY CHECK", fails)


if __name__ == "__main__":
    sys.exit(main())
