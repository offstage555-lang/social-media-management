#!/usr/bin/env python3
"""Niche-pack compliance for any YouTube team file (thumbnail briefs, channel SEO, community posts): the account's niche
pack blocked phrases and hashtag families (02_Common_Teams/niche_packs/<pack>), plus the YouTube never-list (YC-07):
no links or calls to uncertified gambling sites, no 'guaranteed' returns, no face changes in thumbnails.

  python3 04_YouTube/tools/compliance_check.py --file <file> [--account A --root R] [--niche <pack id>]
"""
import re
import sys

import _common

NEVER = [(re.compile(r"\b(guaranteed|risk[- ]free)\s+(returns?|wins?|profit)", re.I), "no 'guaranteed returns' language (YC-07)"),
         (re.compile(r"\b(change|swap|replace|generate|invent)\w*\s+(the\s+)?(guest'?s?|host'?s?|their|his|her)?\s*faces?\b", re.I),
          "never change or invent a face: real faces from the episode frames only (PLAYBOOK §5)"),
         (re.compile(r"\bmade for kids\s*:\s*yes\b", re.I), "never 'made for kids'")]


def check(text: str, regulated) -> list[str]:
    from smm_core import niche
    out = []
    if regulated:
        out += niche.phrase_problems(text, regulated)
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for m in (rx.finditer(text) if rx else ()):
            if m.group(0).lower() not in allow:
                out.append(f"blocked hashtag family: '{m.group(0)}'")
    for rx, why in NEVER:
        for line in text.splitlines():
            if rx.search(line) and not re.search(r"\b(never|no|don'?t|do not)\b", line, re.I):
                out.append(f"{why}: {line.strip()[:80]}")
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
