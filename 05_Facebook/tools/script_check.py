#!/usr/bin/env python3
"""Checker for the Facebook writer's drafts and the clip picks. No AI, read-only. Exit 0 = PASS.

  python3 05_Facebook/tools/script_check.py --file accounts/<a>/facebook/scripts/FB_text_<date>_<slug>.md
By file name:
  FB_text_*   text / background post (fb-15): '## Post', '## Search phrase', optional 'Background: <id>|none'. Line 1 <= 125
              characters with the search phrase; 3-80 words (a background post 130 characters at most); at most one
              question; no engagement bait (FC-06); no links (FC-09).
  FB_card_*   quote card / album brief (fb-18): '## Card text' (<= 20 words, <= 3 lines), '## Frame' (a real frame,
              media/<video>/frames/<file>, or 'none: text only'), '## Caption' (line 1 rule), '## Search phrase', '## Alt text'.
  FB_story_*  story plan (fb-20): '## Frames' with 1-5 items, each <= 10 words; 'Media: photo|video' (video <= 60 s).
  clips/<episode>.md  clip picks (fb-13): '## Picks' rows | # | From | In | Out | Length s | Kind | Hook | Search phrase |,
              reels 15-90 s (FF-03), exactly one 'full' row for the whole episode as a native video (FD-03), at least one
              60-90 s cut for the length test; the team never cuts (D-21): picks name times, the owner's model cuts.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

TIME = re.compile(r"^(?:(\d{1,2}):)?(\d{1,2}):(\d{2})$")


def secs(t: str) -> int | None:
    m = TIME.match(t.strip())
    if not m:
        return None
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))


def _sec(text: str, name: str) -> str | None:
    from smm_core import checker
    return checker.sections(text).get(name)


def _line1(body: str, phrase: str) -> list[str]:
    from fb import post_check
    f = []
    lines = post_check.caption_lines(body)
    first = lines[0].strip() if lines else ""
    if not first:
        return ["the post text is empty"]
    if len(first) > post_check.LINE1_MAX:
        f.append(f"line 1 is {len(first)} characters (max {post_check.LINE1_MAX}, FP-04)")
    if phrase and post_check._norm(phrase) not in post_check._norm(first):
        f.append(f"line 1 must contain the search phrase '{phrase[:40]}' (FP-04)")
    if post_check.GREETING.search(first):
        f.append("line 1 opens with a greeting (FP-03)")
    if post_check.BAIT.search(body):
        f.append(f"engagement bait '{post_check.BAIT.search(body).group(0)}' (FC-06)")
    if post_check.URL.search(body):
        f.append("a link in a draft: links only through the post's 'Link:' header (FC-09)")
    if body.count("?") > 1:
        f.append("more than one question (FP-05)")
    return f


def check_text(text: str) -> list[str]:
    from smm_core import checker
    from fb import post_check
    post, phrase = _sec(text, "Post"), " ".join((_sec(text, "Search phrase") or "").split())
    if post is None or _sec(text, "Search phrase") is None:
        return ["needs '## Post' and '## Search phrase'"]
    f = _line1(post, phrase)
    bg = checker.field(text, "Background")
    if bg and bg.lower() not in ("none", "-"):
        if len(post.strip()) > post_check.BACKGROUND_MAX:
            f.append(f"a background post is {post_check.BACKGROUND_MAX} characters at most")
    elif not 3 <= post_check.words(post) <= 80:
        f.append(f"{post_check.words(post)} words (3-80; aim under 30, FP-05)")
    return f


def check_card(text: str) -> list[str]:
    f = []
    for n in ("Card text", "Frame", "Caption", "Search phrase", "Alt text"):
        if _sec(text, n) is None:
            f.append(f"missing section: ## {n}")
    card = _sec(text, "Card text") or ""
    if len(re.findall(r"\w+", card)) > 20 or len([ln for ln in card.splitlines() if ln.strip()]) > 3:
        f.append("card text: at most 20 words on at most 3 lines")
    fr = (_sec(text, "Frame") or "").strip()
    if fr and not (re.match(r"^media/[^/\s]+/frames/[^/\s]+\.jpe?g$", fr.splitlines()[0].strip()) or fr.lower().startswith("none")):
        f.append("## Frame names a real frame (media/<video>/frames/<file>.jpg) or 'none: text only' (FC-11)")
    if _sec(text, "Caption") is not None:
        f += _line1(_sec(text, "Caption") or "", " ".join((_sec(text, "Search phrase") or "").split()))
    return f


def check_story(text: str) -> list[str]:
    from smm_core import checker
    f = []
    fr = _sec(text, "Frames")
    if fr is None:
        return ["missing section: ## Frames"]
    items = [ln for ln in fr.splitlines() if ln.strip().startswith(("-", "*", "1", "2", "3", "4", "5"))]
    if not 1 <= len(items) <= 5:
        f.append(f"{len(items)} story frames (1-5)")
    for it in items:
        if len(re.findall(r"\w+", it)) > 11:
            f.append(f"frame text over 10 words: {it.strip()[:50]}")
    if checker.field(text, "Media").lower() not in ("photo", "video"):
        f.append("'Media: photo|video' in the header (a video story is 60 s at most, FF-05)")
    return f


def check_clips(text: str) -> list[str]:
    f = []
    pk = _sec(text, "Picks")
    if pk is None:
        return ["missing section: ## Picks"]
    rows = [r for r in pk.splitlines() if r.startswith("|") and not set(r) <= set("|- :") and "Length" not in r]
    if not rows:
        return ["no pick rows"]
    full = mid = 0
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) < 8:
            f.append(f"pick row needs 8 columns: {r[:60]}")
            continue
        kind = c[5].lower()
        if c[0].lower() in ("f", "full") or c[4].lower() == "full":
            full += 1
            if kind != "video":
                f.append("the full episode row is Kind 'video' (FD-03)")
            continue
        a, b = secs(c[2]), secs(c[3])
        if a is None or b is None or b <= a:
            f.append(f"pick {c[0]}: In/Out must be times (MM:SS or HH:MM:SS) with Out after In")
            continue
        n = b - a
        if kind == "reel" and not 15 <= n <= 90:
            f.append(f"pick {c[0]}: a reel is 15-90 s here ({n} s; the Reels API takes 3-90 s, FF-03)")
        if 60 <= n <= 90:
            mid += 1
        if not c[7]:
            f.append(f"pick {c[0]}: no search phrase")
    if full != 1:
        f.append(f"exactly one 'full' row (the whole episode as a native video, FD-03), found {full}")
    if not mid:
        f.append("at least one 60-90 s cut for the length test (FB-28)")
    if re.search(r"\b(we|I) (will )?(cut|trim|edit)\b", text, re.I):
        f.append("the team never cuts (D-21): name the times; the owner's model cuts")
    return f


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if path.parent.name == "clips":
        return check_clips(text)
    if n.startswith("FB_text_"):
        return check_text(text)
    if n.startswith("FB_card_"):
        return check_card(text)
    if n.startswith("FB_story_"):
        return check_story(text)
    return [f"unknown draft file {n}"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    return _common.report("SCRIPT CHECK", check(p, p.read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main())
