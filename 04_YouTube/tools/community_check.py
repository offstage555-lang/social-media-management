#!/usr/bin/env python3
"""Checker for YouTube comment reply drafts (yt-30): community/YT_comment-drafts_<date>_<time>.md. No AI. Exit 0 = PASS.

Each block: '## item <comment id>', 'video: <video id>', 'label: question|praise|lead|critic|spam|sensitive',
'draft: <text>' (empty for spam and sensitive; sensitive also 'flag: P1'). Drafts are posted by the OWNER in YouTube
Studio (no sender in code, yt.community). A draft: at most 500 characters, no links except the profile's episode link,
no niche-pack blocked phrases, never a promise of returns or a gambling call to action.
"""
import re
import sys
from pathlib import Path

import _common


def check(text: str, regulated) -> list[str]:
    from smm_core import niche, profile
    f = []
    blocks = re.split(r"^## item\s+", text, flags=re.M)[1:]
    if not blocks:
        return ["no '## item <id>' blocks"]
    allowed = (profile.current().get("episode_link") or {}).get("url", "") or ""
    for b in blocks:
        iid = b.split("\n", 1)[0].strip()[:30]
        lab = re.search(r"^label:\s*(\w+)", b, re.M)
        d = re.search(r"^draft:\s*(.*)$", b, re.M)
        if not lab:
            f.append(f"{iid}: missing label")
            continue
        draft = d.group(1).strip() if d else ""
        if lab.group(1) in ("spam", "sensitive"):
            if draft:
                f.append(f"{iid}: no draft for {lab.group(1)} (the owner decides)")
            if lab.group(1) == "sensitive" and not re.search(r"^flag:\s*P1", b, re.M):
                f.append(f"{iid}: sensitive needs 'flag: P1'")
            continue
        if not draft:
            f.append(f"{iid}: empty draft")
        if len(draft) > 500:
            f.append(f"{iid}: draft is {len(draft)} characters (max 500)")
        for u in re.findall(r"https?://\S+", draft):
            if not allowed or not u.startswith(allowed):
                f.append(f"{iid}: link {u[:40]} (only the profile's episode link)")
        if regulated:
            f += [f"{iid}: {x}" for x in niche.phrase_problems(draft, regulated)]
    return f


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    from smm_core import niche
    reg = niche.active_id() if a.niche is None else (a.niche or None)
    return _common.report("COMMUNITY CHECK", check(Path(a.file).read_text(encoding="utf-8"), reg))


if __name__ == "__main__":
    sys.exit(main())
