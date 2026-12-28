#!/usr/bin/env python3
"""Checker for the YouTube team's scripts (skills yt-09, yt-10, yt-22, yt-23, yt-31). No AI, read-only. Exit 0 = PASS.

  python3 04_YouTube/tools/script_check.py --file accounts/<a>/youtube/scripts/YT_interview_<date>_<slug>.md
By file name:
  YT_interview_*  the 1-hour interview script: episode promise, cold open in the first 30 s (a Hook line, guest
                  speaking by 0:10, no greeting, no subscribe ask), segment plan with a retention beat at least every
                  5 minutes (and none closer than 3) up to the planned length, 25-40 numbered questions each with a
                  follow-up, at least 3 story prompts, tension -> payoff pairs, CTAs only after 1:00 (at most 3),
                  a chapters plan (00:00 first, at least 3), sources (no LinkedIn page used as a source, YC-04).
  YT_record_*     the host prep sheet: '# Host prep — <slug> — record by YYYY-MM-DD', the first 30 seconds to say,
                  recording tips, do-not-say list, guest logistics.
  YT_short_*      a Short script from an episode moment (D-21: in/out timestamps only, the owner's model cuts it):
                  hook <= 12 words in 0-3 s, 15-60 s by reading speed (hard max 180 s), on-screen text, source moment,
                  a loop line or one ask (not both).
  YT_community_*  a community post: type text|poll|image, text <= 1,500 characters, poll 2-5 options.
  clips/<episode>.md  the moment list of a transcript: at least 3 moments with in/out times and a score.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

TS = r"(?:(\d{1,2}):)?(\d{1,2}):(\d{2})"
FILLER = re.compile(r"^\W*(so|and|um+|uh+|yeah|okay|ok|i think)\b[\s,]", re.I)   # RR-20: never the first spoken word
GREETING = re.compile(r"\b(hi everyone|hello everyone|welcome back|welcome to (the|our|my) (show|channel|podcast)|what'?s up)\b", re.I)
SUB_ASK = re.compile(r"\b(subscribe|like (and|&) subscribe|hit the bell|smash (that|the) like)\b", re.I)
WPS = 2.5


def secs(m) -> int:
    h, mi, s = m.groups() if hasattr(m, "groups") else m
    return int(h or 0) * 3600 + int(mi) * 60 + int(s)


def times_in(text: str) -> list[int]:
    return [secs(m) for m in re.finditer(TS, text)]


def section(text: str, name: str) -> str | None:
    from smm_core import checker
    s = checker.sections(text)
    for k, v in s.items():
        if k.lower().startswith(name.lower()):
            return v
    return None


def check_interview(text: str) -> list[str]:
    f = []
    need = ["Episode promise", "Cold open", "Segment plan", "Questions", "Story prompts", "Tension and payoff", "CTA placement",
            "Chapters plan", "Sources"]
    for n in need:
        if section(text, n) is None:
            f.append(f"missing section: ## {n}")
    m = re.search(r"^Length:\s*(\d+)\s*min", text, re.M | re.I)
    length = int(m.group(1)) * 60 if m else 3600
    if not m:
        f.append("missing 'Length: <minutes> min' header line (planned episode length)")
    cold = section(text, "Cold open") or ""
    if cold:
        if not re.search(r"^\s*[-*]?\s*Hook\s*:", cold, re.M | re.I):
            f.append("cold open has no 'Hook:' line (the promise in the first 30 s)")
        head = next((ln for ln in text.splitlines() if re.match(r"^##\s+Cold open", ln, re.I)), "")
        t = times_in(cold) + times_in(head)                      # the heading's own range counts too: "(0:00-1:30)" (B10)
        if t and max(t) > 30:
            f.append(f"cold open runs past 0:30 ({max(t)} s): the hook must land in the first 30 seconds")
        if GREETING.search(cold):
            f.append("cold open has a greeting or 'welcome back' (start with the guest's strongest line)")
        if SUB_ASK.search(cold):
            f.append("cold open asks to subscribe (no ask in the first minute)")
        g = re.search(r"guest speaks by\s*" + TS, cold, re.I)
        if not g:
            f.append("cold open must say when the guest speaks ('Guest speaks by 0:10')")
        elif secs(g.groups()) > 10:
            f.append("the guest must speak by 0:10")
    seg = section(text, "Segment plan") or ""
    beats = sorted({secs(mm) for mm in re.finditer(r"^\s*\|\s*" + TS, seg, re.M)})
    if seg:
        if len(beats) < 8:
            f.append(f"segment plan has {len(beats)} timed rows; a 1-hour episode needs a retention beat every 3-5 min")
        pts = [0] + beats + [length]
        for a, b in zip(pts, pts[1:], strict=False):
            if b - a > 300:
                f.append(f"no retention beat between {a // 60}:{a % 60:02d} and {b // 60}:{b % 60:02d} (more than 5 min)")
                break
        for a, b in zip(beats, beats[1:], strict=False):
            if 0 < b - a < 180 and a >= 60:
                f.append(f"beats at {a // 60}:{a % 60:02d} and {b // 60}:{b % 60:02d} are under 3 min apart (merge them)")
                break
        if not re.search(r"\bbeat\b|\breset\b|\breveal\b|\bstory\b|\bpayoff\b|\btension\b", seg, re.I):
            f.append("segment plan rows must name their retention beat (story, reveal, tension, payoff, reset)")
    qs = section(text, "Questions") or ""
    q = re.findall(r"^\s*Q(\d{1,2})[.):]\s+\S", qs, re.M)
    if qs and not 25 <= len(q) <= 40:
        f.append(f"{len(q)} questions (25-40 for a 1-hour interview)")
    if qs:
        blocks = re.split(r"^\s*Q\d{1,2}[.):]\s+", qs, flags=re.M)[1:]
        nofu = sum(1 for b in blocks if not re.search(r"follow[- ]?up\s*:", b, re.I))
        if nofu:
            f.append(f"{nofu} question(s) without a 'Follow-up:' line")
        if re.search(r"\b(tell us about yourself|introduce yourself)\b", qs, re.I):
            f.append("no 'tell us about yourself': open on the guest's strongest story (the research has it)")
    sp = section(text, "Story prompts") or ""
    if sp is not None and len([l for l in sp.splitlines() if l.strip().startswith(("-", "*", "1", "2", "3", "4", "5", "6"))]) < 3:
        f.append("at least 3 story prompts")
    tp = section(text, "Tension and payoff") or ""
    if tp and (len(re.findall(r"tension\s*:", tp, re.I)) < 2 or len(re.findall(r"payoff\s*:", tp, re.I)) < 2):
        f.append("at least 2 'Tension:' -> 'Payoff:' pairs")
    cta = section(text, "CTA placement") or ""
    ct = times_in(cta)
    if cta:
        if not ct:
            f.append("CTA placement needs a time for each ask")
        elif min(ct) < 60:
            f.append("no ask (subscribe, sponsor, link) before 1:00")
        if len(ct) > 3:
            f.append(f"{len(ct)} CTAs (at most 3 in an episode)")
    ch = section(text, "Chapters plan") or ""
    cht = times_in(ch)
    if ch and (len(cht) < 3 or cht[0] != 0 or cht != sorted(cht)):
        f.append("chapters plan: at least 3 chapters, the first at 00:00, in order")
    src = section(text, "Sources") or ""
    f += source_problems(src)
    return f


def source_problems(src: str) -> list[str]:
    f = []
    for line in src.splitlines():
        if "linkedin.com" in line.lower() and not re.search(r"identifier only", line, re.I):
            f.append("a LinkedIn page is listed as a source: LinkedIn is an identifier only, never opened or scraped (YC-04)")
            break
    n = len(re.findall(r"https?://", re.sub(r"\S*linkedin\.com\S*", "", src))) + len(re.findall(r"owner file", src, re.I))
    if src is not None and n < 1:
        f.append("no public source (URL) or owner file in ## Sources")
    return f


def check_record(text: str, name: str) -> list[str]:
    f = []
    head = (text.splitlines() or [""])[0]
    if not re.match(r"^# Host prep\b.*\brecord by\s+\d{4}-\d{2}-\d{2}", head, re.I):
        f.append("first line must be '# Host prep — <slug> — record by YYYY-MM-DD'")
    for n in ("First 30 seconds", "Recording tips", "Do not say", "Guest logistics"):
        if section(text, n) is None:
            f.append(f"missing section: ## {n}")
    first = section(text, "First 30 seconds") or ""
    if GREETING.search(first) or SUB_ASK.search(first):
        f.append("the first 30 seconds have a greeting or a subscribe ask")
    tips = section(text, "Recording tips") or ""
    if tips and len([l for l in tips.splitlines() if l.strip().startswith(("-", "*"))]) < 5:
        f.append("at least 5 recording tips (audio, framing for the thumbnail frames, room tone, backup, consent)")
    return f


def check_short(text: str) -> list[str]:
    f = []
    for n in ("Hook", "Script", "On-screen text", "Source moment", "End"):
        if section(text, n) is None:
            f.append(f"missing section: ## {n}")
    hook = (section(text, "Hook") or "").strip().splitlines()
    if hook:
        w = len(hook[0].split())
        if not 3 <= w <= 12:
            f.append(f"hook has {w} words (3-12)")
        if GREETING.search(hook[0]):
            f.append("hook starts with a greeting")
    first = re.sub(r"^\[[^\]]*\]\s*", "", ((section(text, "Script") or "").strip().splitlines() or [""])[0])
    if first and (GREETING.search(first) or FILLER.match(first) or SUB_ASK.search(first)):
        f.append("the first spoken line is a greeting, filler or subscribe ask: the first word belongs to the hook (RR-20, RR-14)")
    words = len(re.sub(r"\[[^\]]*\]", " ", section(text, "Script") or "").split())
    est = words / WPS
    if words and est > 180:
        f.append(f"script reads in about {est:.0f} s (a Short is at most 180 s)")
    elif words and not 15 <= est <= 60 and not re.search(r"^Long short:\s*yes", text, re.M | re.I):
        f.append(f"script reads in about {est:.0f} s (default 15-60 s; 'Long short: yes' for a full story up to 180 s)")
    sm = section(text, "Source moment") or ""
    if sm and not re.search(r"in\s*:?\s*" + TS + r".*out\s*:?\s*" + TS, sm, re.I | re.S):
        f.append("source moment needs 'in: MM:SS' and 'out: MM:SS' from the episode transcript (D-21: the owner's model cuts)")
    end = (section(text, "End") or "").lower()
    if end and ("loop" in end) == ("ask" in end):
        f.append("end on a loop line OR one ask, not both and not neither ('Loop: ...' or 'Ask: ...')")
    return f


def check_community(text: str) -> list[str]:
    f = []
    m = re.search(r"^Type:\s*(text|poll|image)\s*$", text, re.M | re.I)
    if not m:
        f.append("missing 'Type: text|poll|image'")
    post = section(text, "Post") or ""
    if not post.strip():
        f.append("missing section: ## Post")
    elif len(post) > 1500:
        f.append(f"post is {len(post)} characters (keep under 1,500)")
    if m and m.group(1).lower() == "poll":
        opts = [l for l in (section(text, "Options") or "").splitlines() if l.strip()]
        if not 2 <= len(opts) <= 5:
            f.append(f"a poll needs 2-5 options, found {len(opts)}")
    return f


def check_clips(text: str) -> list[str]:
    rows = re.findall(r"^\s*\|\s*\d+\s*\|\s*" + TS + r"\s*\|\s*" + TS, text, re.M)
    f = []
    if len(rows) < 3:
        f.append(f"{len(rows)} moments with in/out times (at least 3: | # | in | out | ... |)")
    if not re.search(r"score", text, re.I):
        f.append("moments need a score column")
    if re.search(r"\b(ffmpeg|cut the clip|i cut|exported)\b", text, re.I):
        f.append("the team never cuts clips (D-21): list moments only, the owner's model cuts")
    return f


def check(path: Path, text: str) -> list[str]:
    n = path.name
    if n.startswith("YT_interview_"):
        return check_interview(text)
    if n.startswith("YT_record_"):
        return check_record(text, n)
    if n.startswith("YT_short_"):
        return check_short(text)
    if n.startswith("YT_community_"):
        return check_community(text)
    if path.parent.name == "clips":
        return check_clips(text)
    return [f"unknown script file name {n} (YT_interview_, YT_record_, YT_short_, YT_community_ or clips/<episode>.md)"]


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file)
    fails = check(p, p.read_text(encoding="utf-8"))
    from smm_core import niche
    reg = niche.active_id() if a.niche is None else (a.niche or None)
    if reg:
        fails += niche.phrase_problems(p.read_text(encoding="utf-8"), reg)
    return _common.report("SCRIPT CHECK", fails)


if __name__ == "__main__":
    sys.exit(main())
