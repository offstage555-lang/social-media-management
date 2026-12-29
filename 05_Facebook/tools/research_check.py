#!/usr/bin/env python3
"""Checker for Facebook research files. No AI, read-only. Exit 0 = PASS.

  python3 05_Facebook/tools/research_check.py --file accounts/<a>/facebook/research/FB_research_<date>.md
By file name:
  FB_research_*  weekly research (fb-01/03/05/06/11): Trends, Hooks, Search phrases, Competitor Pages, Audience questions,
                 Timing, Sources (at least 3 URLs). No scraping or logged-in sources (FC-04); no Group scraping.
  FB_keywords_*  monthly search phrases (fb-04): a Keywords table (| phrase | intent | source | use |, at least 5 rows), Sources.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

LOGGED_IN = re.compile(r"\b(scrap(ed|ing|e)|logged[- ]in|signed[- ]in|my facebook session|group members? list|crowdtangle export)\b", re.I)


def sec(text: str, name: str) -> str | None:
    from smm_core import checker
    for k, v in checker.sections(text).items():
        if k.lower().startswith(name.lower()):
            return v
    return None


def urls(s: str) -> list[str]:
    return re.findall(r"https?://[^\s)\]>]+", s or "")


def check_weekly(text: str) -> list[str]:
    f = []
    for n in ("Trends", "Hooks", "Search phrases", "Competitor Pages", "Audience questions", "Timing", "Sources"):
        if sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    if len(urls(sec(text, "Sources") or "")) < 3:
        f.append("at least 3 source URLs in ## Sources")
    for line in text.splitlines():
        if LOGGED_IN.search(line) and not re.search(r"\b(never|no|not|without)\b", line, re.I):
            f.append("no scraping or logged-in sources (FC-04): official APIs, public pages and the owner's hand-in only")
            break
    tr = sec(text, "Trends") or ""
    if tr and not re.search(r"\((early|rising|peaked)\)", tr, re.I):
        f.append("each trend needs a stage: (early), (rising) or (peaked)")
    return f


def check_keywords(text: str) -> list[str]:
    f = []
    kw = sec(text, "Keywords")
    if kw is None:
        f.append("missing section: ## Keywords")
    elif len([ln for ln in kw.splitlines() if ln.startswith("|") and "---" not in ln]) < 6:
        f.append("keywords table needs at least 5 rows (| phrase | intent | source | use |)")
    if not urls(sec(text, "Sources") or ""):
        f.append("## Sources needs at least one URL")
    return f


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if n.startswith("FB_keywords_"):
        return check_keywords(text)
    if n.startswith("FB_research_"):
        return check_weekly(text)
    return [f"unknown research file {n}"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    if p.name.startswith("FB_audience_questions_"):
        from fb import community
        return _common.report("RESEARCH CHECK", community.check_audience(p))
    fails = check(p, p.read_text(encoding="utf-8"))
    from fb import community                 # V3 R5-10/R6-4: the question lists the researcher reads (fb-community's)
    for q in sorted(p.parent.glob("FB_audience_questions_*.md"))[-3:]:     # are checked here too, as a WARN and a NEED
        bad = community.check_audience(q)                                   # for fb-community, never a FAIL of the
        if bad:                                                             # research file (the researcher may not fix it)
            print(f"WARN {q.name}: not de-identified ({len(bad)} problem(s)); not used for FB-06")
            print(f"NEED fb-community: fix {q.name} (python3 05_Facebook/tools/community_check.py --file research/{q.name})")
    return _common.report("RESEARCH CHECK", fails)


if __name__ == "__main__":
    sys.exit(main())
