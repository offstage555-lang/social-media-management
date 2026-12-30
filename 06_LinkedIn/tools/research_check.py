#!/usr/bin/env python3
"""Checker for LinkedIn research files. No AI, read-only. Exit 0 = PASS.

  python3 06_LinkedIn/tools/research_check.py --file accounts/<a>/linkedin/research/LI_research_<date>.md

By file name:
  LI_research_*  weekly research (li-01/03/05/06/11): Trends, Hooks, Topics, Peer voices, Audience questions, Timing,
                 Sources (at least 3 URLs). Never linkedin.com, lnkd.in or a proxy copy of them as a source (LF-15, D-30:
                 a LinkedIn URL is an identifier only); no scraping or logged-in sources (LC-04).
  LI_keywords_*  monthly buyer phrases (li-04): a Keywords table (| phrase | intent | source | use |, at least 5 rows), Sources.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

LOGGED_IN = re.compile(r"\b(scrap(ed|ing|e)|logged[- ]in|signed[- ]in|my linkedin session|sales navigator export|phantombuster|"
                       r"browser extension|chrome extension)\b", re.I)
LI_URL = re.compile(r"https?://([\w-]+\.)*(linkedin\.com|lnkd\.in|linkedin\.cn|licdn\.com)\b|r\.jina\.ai/|web\.archive\.org/|translate\.goog", re.I)


def sec(text: str, name: str) -> str | None:
    from smm_core import checker
    for k, v in checker.sections(text).items():
        if k.lower().startswith(name.lower()):
            return v
    return None


def urls(s: str) -> list[str]:
    return re.findall(r"https?://[^\s)\]>]+", s or "")


def _common_fails(text: str) -> list[str]:
    f = []
    if any(LI_URL.search(u) for u in urls(sec(text, "Sources") or "")):
        f.append("a linkedin.com / lnkd.in (or proxy) URL in ## Sources: never fetched, never a source (LF-15, D-30)")
    for line in text.splitlines():
        if LOGGED_IN.search(line) and not re.search(r"\b(never|no|not|without)\b", line, re.I):
            f.append("no scraping, extensions or logged-in sources (LC-04): official docs, public web and the owner's hand-in only")
            break
    return f


def check_weekly(text: str) -> list[str]:
    f = []
    for n in ("Trends", "Hooks", "Topics", "Peer voices", "Audience questions", "Timing", "Sources"):
        if sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    if len(urls(sec(text, "Sources") or "")) < 3:
        f.append("at least 3 source URLs in ## Sources")
    tr = sec(text, "Trends") or ""
    if tr and not re.search(r"\((early|rising|peaked)\)", tr, re.I):
        f.append("each trend needs a stage: (early), (rising) or (peaked)")
    return f + _common_fails(text)


def check_keywords(text: str) -> list[str]:
    f = []
    kw = sec(text, "Keywords")
    if kw is None:
        f.append("missing section: ## Keywords")
    elif len([ln for ln in kw.splitlines() if ln.startswith("|") and "---" not in ln]) < 6:
        f.append("keywords table needs at least 5 rows (| phrase | intent | source | use |)")
    if not urls(sec(text, "Sources") or ""):
        f.append("## Sources needs at least one URL")
    return f + _common_fails(text)


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if n.startswith("LI_keywords_"):
        return check_keywords(text)
    if n.startswith("LI_research_"):
        return check_weekly(text)
    return [f"unknown research file {n}"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    from li import community
    if p.name.startswith("LI_audience_questions_"):
        return _common.report("RESEARCH CHECK", community.check_audience(p))
    fails = check(p, p.read_text(encoding="utf-8"))
    for q in sorted(p.parent.glob("LI_audience_questions_*.md"))[-3:]:
        bad = community.check_audience(q)
        if bad:
            print(f"WARN {q.name}: not de-identified ({len(bad)} problem(s)); not used for LI-06")
            print(f"NEED li-community: fix {q.name} (python3 06_LinkedIn/tools/community_check.py --file research/{q.name})")
    return _common.report("RESEARCH CHECK", fails)


if __name__ == "__main__":
    sys.exit(main())
