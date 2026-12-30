#!/usr/bin/env python3
"""Niche-pack compliance for any LinkedIn team file (cover and card briefs, profile and Page audit proposals, plans, the
daily comment list): the account's niche pack blocked phrases and hashtag families (02_Common_Teams/niche_packs/<pack>),
plus the LinkedIn never-list: no 'guaranteed returns', never change or invent a face (LC-11), no engagement bait or
'DM me' (LC-06), no automation of linkedin.com (bots, extensions, auto-comments, auto-connect: LF-15), no giveaways or
contests (LC-06), no paid ads (LD-08).
  python3 06_LinkedIn/tools/compliance_check.py --file <file> [--account A --root R] [--niche <pack id>]
"""
import re
import sys

import _common

NEVER = [(re.compile(r"\b(guaranteed|risk[- ]free)\s+(returns?|wins?|profit)", re.I), "no 'guaranteed returns' language (LC-08)"),
         (re.compile(r"\b(change|swap|replace|generate|invent|edit)\w*\s+(the\s+)?(guest'?s?|host'?s?|their|his|her)?\s*faces?\b", re.I),
          "never change or invent a face: real frames from our own video only (LC-11)"),
         (re.compile(r"\b(auto[- ]?(comment|like|connect|dm|message|engage)\w*|scrap\w+|browser automation|chrome extension|engagement pods?)\b", re.I),
          "no automation of linkedin.com, no scraping, no pods (LF-15): the host comments and connects by hand"),
         (re.compile(r"\b(boost|promote|run an? ad)\w*\b", re.I), "no paid ads or boosts (LD-08: gambling ads are banned on LinkedIn; owner only, after legal review)"),
         (re.compile(r"\b(giveaway|sweepstakes?|contest|raffle|lottery)\b", re.I), "no giveaways or contests on LinkedIn (LC-06)")]


def check(text: str, regulated) -> list[str]:
    from smm_core import niche
    from li import post_check
    out = []
    if regulated:
        out += niche.phrase_problems(text, regulated, label="LC-08")
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for m in (rx.finditer(text) if rx else ()):
            if m.group(0).lower() not in allow:
                out.append(f"blocked hashtag family: '{m.group(0)}'")
    for rx, why in NEVER:
        for line in text.splitlines():
            if rx.search(line) and not re.search(r"\b(never|no|not|don'?t|do not|without)\b", line, re.I):
                out.append(f"{why}: {line.strip()[:80]}")
                break
    for line in text.splitlines():
        if post_check.BAIT.search(line) and not re.search(r"\b(never|no|not|don'?t|do not)\b", line, re.I):
            out.append(f"engagement bait (LC-06): {line.strip()[:80]}")
            break
    return out


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    from smm_core import niche
    regulated = niche.active_id() if a.niche is None else (a.niche or None)
    return _common.report("COMPLIANCE CHECK", check(open(a.file, encoding="utf-8").read(), regulated))


if __name__ == "__main__":
    sys.exit(main())
