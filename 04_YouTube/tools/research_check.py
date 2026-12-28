#!/usr/bin/env python3
"""Checker for YouTube research files. No AI, read-only. Exit 0 = PASS.

  python3 04_YouTube/tools/research_check.py --file accounts/<a>/youtube/research/YT_guest_<date>_<slug>.md
By file name:
  YT_guest_*     guest research (yt-08): sections Guest, Identity check, Career and credentials, Public talks and
                 podcasts, Company and context, Angles for the interview, Missing info, Sources. At least 3 public
                 sources (URLs) or owner files; every claim line in Career cites a source [S<n>]; the LinkedIn URL only
                 as an identifier (YC-04): no linkedin.com source, no 'from his LinkedIn' claims without an owner file,
                 no scraped / logged-in wording; '## Missing info' lists what the owner must confirm (or '- none').
  YT_research_*  weekly research (yt-01/03/05/06): Trends, Competitor outliers, Hooks, Keywords, Audience questions,
                 Sources (at least 3 URLs).
  YT_keywords_*  monthly keywords (yt-04): Keywords table with a source column, Sources.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

LOGGED_IN = re.compile(r"\b(scrap(ed|ing|e)|logged[- ]in|signed[- ]in|my linkedin session|linkedin login|via (a )?linkedin (scraper|api))\b", re.I)
FROM_LI = re.compile(r"\b(from|on|per|according to) (his|her|their|the guest'?s?) linkedin\b", re.I)


def sec(text: str, name: str) -> str | None:
    from smm_core import checker
    for k, v in checker.sections(text).items():
        if k.lower().startswith(name.lower()):
            return v
    return None


def urls(s: str) -> list[str]:
    return re.findall(r"https?://[^\s)\]>]+", s or "")


def check_guest(text: str) -> list[str]:
    f = []
    for n in ("Guest", "Identity check", "Career and credentials", "Public talks and podcasts", "Company and context",
              "Angles for the interview", "Missing info", "Sources"):
        if sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    src = sec(text, "Sources") or ""
    pub = [u for u in urls(src) if "linkedin.com" not in u.lower()]
    owner = re.findall(r"owner file", src, re.I)
    if len(pub) + len(owner) < 3:
        f.append(f"{len(pub) + len(owner)} public sources or owner files (at least 3)")
    for line in src.splitlines():
        if "linkedin.com" in line.lower() and not re.search(r"identifier only", line, re.I):
            f.append("LinkedIn listed as a source: the URL is an identifier only, never opened or scraped (YC-04)")
            break
    if LOGGED_IN.search(text):
        f.append("scraping or logged-in access is never used (YC-04, C-21): public web search and owner files only")
    if FROM_LI.search(text) and not owner:
        f.append("a claim says it comes from the guest's LinkedIn, with no owner file: ask the owner, write it under ## Missing info")
    car = sec(text, "Career and credentials") or ""
    claims = [l for l in car.splitlines() if l.strip().startswith(("-", "*"))]
    nocite = [l for l in claims if not re.search(r"\[S\d+\]|\[owner file\]", l, re.I)]
    if not claims:
        f.append("## Career and credentials has no claim lines")
    elif nocite:
        f.append(f"{len(nocite)} career claim(s) without a source tag [S<n>]: {nocite[0].strip()[:60]}")
    ids = sec(text, "Identity check") or ""
    if ids is not None and not re.search(r"\b(match|matches|confirmed|same person|unsure|not sure)\b", ids, re.I):
        f.append("## Identity check must say whether the public sources are the same person as the LinkedIn id")
    mi = sec(text, "Missing info")
    if mi is not None and not mi.strip():
        f.append("## Missing info is empty: list what the owner must confirm, or '- none'")
    ang = sec(text, "Angles for the interview") or ""
    if len([l for l in ang.splitlines() if l.strip().startswith(("-", "*", "1", "2", "3"))]) < 3:
        f.append("at least 3 angles for the interview")
    return f


def check_weekly(text: str) -> list[str]:
    f = []
    for n in ("Trends", "Competitor outliers", "Hooks", "Keywords", "Audience questions", "Sources"):
        if sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    if len(urls(sec(text, "Sources") or "")) < 3:
        f.append("at least 3 source URLs in ## Sources")
    if LOGGED_IN.search(text):
        f.append("no scraping or logged-in sources (C-21)")
    return f


def check_keywords(text: str) -> list[str]:
    f = []
    kw = sec(text, "Keywords")
    if kw is None:
        f.append("missing section: ## Keywords")
    elif len([l for l in kw.splitlines() if l.startswith("|") and "---" not in l]) < 6:
        f.append("keywords table needs at least 5 rows (| keyword | intent | source | use |)")
    if not urls(sec(text, "Sources") or ""):
        f.append("## Sources needs at least one URL")
    return f


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if n.startswith("YT_guest_"):
        return check_guest(text)
    if n.startswith("YT_keywords_"):
        return check_keywords(text)
    if n.startswith("YT_research_"):
        return check_weekly(text)
    return [f"unknown research file {n}"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    return _common.report("RESEARCH CHECK", check(p, p.read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main())
