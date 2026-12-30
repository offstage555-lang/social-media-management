#!/usr/bin/env python3
"""Checker for the LinkedIn writer's drafts and the clip picks. No AI, read-only. Exit 0 = PASS.

  python3 06_LinkedIn/tools/script_check.py --file accounts/<a>/linkedin/scripts/LI_text_<date>_<slug>.md

By file name (each draft runs the same rules as a pack post where they apply: li.post_check):
  LI_text_*        HOST text post (li-14): '## Post' 900-2,200 characters, '## Topic', '## Specific' (transcript time),
                   '## Host line'; line 1 <= 10 words, not a question, the topic and one specific in the first 140
                   characters, no stock AI phrasing, no link, no bait.
  LI_doc_*         document carousel (li-15): '## Slides' with 6-12 '### Slide <n>' blocks (60 words or fewer each; slide 1
                   states the claim; the last slide holds the one CTA), '## Title', '## Post' 300-1,200 characters.
  LI_page_*        PAGE post (li-17): '## Post' 300-1,200 characters, '## Topic', '## Specific'.
  LI_poll_*        poll (li-19): '## Poll' (Question <= 140, 2-4 options <= 30, Duration 1|3|7|14) and '## Post'.
  LI_newsletter_*  newsletter edition (li-18): '## Title', '## Post' 1,500-20,000 characters, '## Cover brief'.
  clips/<episode>.md  clip picks (li-13): '## Picks' rows | # | From | In | Out | Length s | Kind | Hook | Topic |, video
                   picks 45-120 s (LP-11), at least 2 picks; the team never cuts (D-21): the owner's model cuts in 4:5.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

TIME = re.compile(r"^(?:(\d{1,2}):)?(\d{1,2}):(\d{2})$")
DROP = ("## Keywords", "## Hashtags", "## Title", "## Alt text", "## Poll", "host name", "'Author", "media", "Media")


def secs(t: str) -> int | None:
    m = TIME.match(t.strip())
    if not m:
        return None
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))


def _sec(text: str, name: str) -> str | None:
    from smm_core import checker
    return checker.sections(text).get(name)


def as_post(text: str, author: str, kind: str, keep: tuple = ()) -> list[str]:
    """Run the pack rules on a draft (header added; name keywords and tags are packaging's work)."""
    from smm_core import checker, profile
    from li import post_check
    prof = profile.current()
    head = (f"Author: {author}\nKind: {kind}\nMedia: none\nAI media: no\nTalent: {'host' if author == 'HOST' else 'none'}\n"
            "Guest: none\nGuest consent: n/a\nMentions: none\nLink: none\n\n")
    extra = f"\n## Keywords\n{', '.join(profile.host_keywords(prof))}\n\n## Hashtags\n{' '.join(profile.host_tags(prof))}\n"
    p = post_check.check(head + text + extra, checker.ACTIVE)
    return [x for x in p if not any(d in x for d in DROP) or any(k in x for k in keep)]


def check_text(text: str) -> list[str]:
    need = [n for n in ("Post", "Topic", "Specific", "Host line") if _sec(text, n) is None]
    return [f"missing section: ## {n}" for n in need] or as_post(text, "HOST", "text")


def check_page(text: str) -> list[str]:
    need = [n for n in ("Post", "Topic", "Specific") if _sec(text, n) is None]
    return [f"missing section: ## {n}" for n in need] or as_post(text, "PAGE", "image")


def check_doc(text: str) -> list[str]:
    f = []
    for n in ("Slides", "Title", "Post", "Topic", "Specific"):
        if _sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    sl = _sec(text, "Slides") or ""
    slides = re.split(r"^###\s+Slide\s+\d+.*$", sl, flags=re.M)[1:]
    if not 6 <= len(slides) <= 12:
        f.append(f"{len(slides)} slides (6-12, LP-09)")
    for i, s in enumerate(slides, 1):
        if len(re.findall(r"[\w'’-]+", s)) > 60:
            f.append(f"slide {i}: over 60 words (LP-09)")
    if slides and not re.search(r"\d|[A-Z][a-z]+ [A-Z]", slides[0]):
        f.append("slide 1 states the claim with a specific (a number or a name, LP-09)")
    if slides and not re.search(r"\b(CTA|question|follow the|subscribe|full (episode|conversation)|comment)\b", slides[-1], re.I):
        f.append("the last slide holds the takeaway and ONE call to action (LP-09)")
    if f:
        return f
    return as_post(text, "HOST", "document", keep=("## Title",)) if "## Host line" in text else as_post(text, "PAGE", "document", keep=("## Title",))


def check_poll(text: str) -> list[str]:
    if _sec(text, "Poll") is None or _sec(text, "Post") is None:
        return ["needs '## Poll' and '## Post'"]
    from smm_core import checker
    from li import post_check
    f = post_check.poll_problems(checker.sections(text))
    body = _sec(text, "Post") or ""
    if post_check.URL.search(body):
        f.append("a link in a poll post (LD-06)")
    if post_check.BAIT.search(body):
        f.append(f"banned CTA '{post_check.BAIT.search(body).group(0)}' (LC-06)")
    if not re.search(r"\b(because|why we ask|feeds?|for (the|our) (next )?episode|share the results)\b", body, re.I):
        f.append("say why we ask (the episode it feeds, or that we share the results; L3 4.6)")
    return f


def check_newsletter(text: str) -> list[str]:
    f = [f"missing section: ## {n}" for n in ("Title", "Post", "Cover brief") if _sec(text, n) is None]
    if f:
        return f
    from li import post_check
    body = _sec(text, "Post") or ""
    lo, hi = post_check.LENGTH["newsletter"]
    if not lo <= len(body.strip()) <= hi:
        f.append(f"the edition is {len(body.strip())} characters ({lo}-{hi})")
    hit = [a for a in post_check.AI_PHRASES if a in body.lower()]
    if hit:
        f.append(f"stock AI phrasing: {', '.join(hit[:3])} (LP-14)")
    if not 1 <= len(" ".join((_sec(text, "Title") or "").split())) <= post_check.TITLE_MAX:
        f.append(f"## Title is 1-{post_check.TITLE_MAX} characters")
    if not re.search(r"\[\d{1,2}:\d{2}(:\d{2})?\]|source\s*:", body + (_sec(text, "Specific") or ""), re.I):
        f.append("at least one first-hand specific with its transcript time or source (LC-12)")
    return f


def check_clips(text: str) -> list[str]:
    f = []
    pk = _sec(text, "Picks")
    if pk is None:
        return ["missing section: ## Picks"]
    rows = [r for r in pk.splitlines() if r.startswith("|") and not set(r) <= set("|- :") and "Length" not in r]
    if len(rows) < 2:
        return ["at least 2 pick rows"]
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) < 8:
            f.append(f"pick row needs 8 columns: {r[:60]}")
            continue
        kind = c[5].lower()
        if kind not in ("video", "quote", "document"):
            f.append(f"pick {c[0]}: Kind is video, quote or document")
        a, b = secs(c[2]), secs(c[3])
        if a is None or b is None or b <= a:
            f.append(f"pick {c[0]}: In/Out must be times (MM:SS or HH:MM:SS) with Out after In")
            continue
        if kind == "video" and not 45 <= b - a <= 120:
            f.append(f"pick {c[0]}: a LinkedIn clip is 45-120 s ({b - a} s, LP-11)")
        if not c[7]:
            f.append(f"pick {c[0]}: no topic phrase")
    if re.search(r"\b(we|I) (will )?(cut|trim|edit)\b", text, re.I):
        f.append("the team never cuts (D-21): name the times; the owner's model cuts in 4:5")
    if re.search(r"\b9:16\b", text) and not re.search(r"\b(never|not|no)\b[^.\n]*9:16|9:16[^.\n]*\b(never|not)\b", text, re.I):
        f.append("LinkedIn cuts are 4:5, not 9:16 (LP-11)")
    return f


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if path.parent.name == "clips":
        return check_clips(text)
    for pre, fn in (("LI_text_", check_text), ("LI_doc_", check_doc), ("LI_page_", check_page), ("LI_poll_", check_poll),
                    ("LI_newsletter_", check_newsletter)):
        if n.startswith(pre):
            return fn(text)
    return [f"unknown draft file {n}"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    return _common.report("SCRIPT CHECK", check(p, p.read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main())
