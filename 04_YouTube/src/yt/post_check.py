"""The YouTube upload-pack checker (platform.json hook "post_check"; constitution YC-05, YC-07).

One upload = one file `accounts/<a>/youtube/pack/<week>/<date>/post_<n>.md` (format: agents/yt-writer.md "Upload pack
file"). check(text) returns the problems (empty = pass); the approval list, the publisher and tools/pack_check.py all
call it, so a failing upload never reaches the owner and is never sent.

Header lines (before the first '## '):
  Kind: long | short                 Media: <video file in INPUT/02_EDITED/youtube>
  Cover: <thumbnail jpg/png>         (long: required; Shorts: optional, the owner picks the frame in the app)
  Captions: <file.srt|.vtt> | none   AI media: yes|no (+ AI label: yes)      Privacy: public|unlisted|private
  Made for kids: no                  Paid promotion: yes|no                  Talent: host + guest | guest | host
  Guest: <name> | none               Guest consent: yes|pending|n/a          Collab invite: yes|no
  Playlist: <name> | none            Publish at: YYYY-MM-DD HH:MM (account time; optional)   Episode: <id>
Sections: ## Title, ## Title B, ## Title C (long), ## Description, ## Chapters (long), ## Tags, ## Hashtags,
## Pinned comment (long), ## Thumbnail text (long), ## End screen and cards (long), ## Keywords.

Account facts only from the profile (D-27): host names, name keywords and tags (owner rule D-25 / PLAYBOOK §6), niche pack.
Limits (YouTube Help / Data API, rules/PLATFORM_FACTS.md): title 1-100 characters, no '<' or '>' in title or description,
description 5,000 bytes, tags 500 characters in all (a tag with a space counts 2 more), more than 60 hashtags = all
ignored, the first 3 show above the title; chapters: first 00:00, at least 3, ascending, each at least 10 s.
"""
from __future__ import annotations

import re

from smm_core import checker, niche, profile

KINDS = ("long", "short")
PRIVACY = ("public", "unlisted", "private")
TITLE_MAX, TITLE_AIM = 100, 70
DESC_MAX_BYTES = 5000
TAGS_MAX_CHARS = 500
HASHTAG_IGNORE_OVER, HASHTAGS_MAX = 60, 15
THUMB_WORDS_MAX = 3
CHAPTERS_MIN, CHAPTER_MIN_GAP_S = 3, 10
LONG_SECTIONS = ["Title", "Title B", "Description", "Chapters", "Tags", "Hashtags", "Pinned comment", "Thumbnail text",
                 "End screen and cards", "Keywords"]
SHORT_SECTIONS = ["Title", "Description", "Tags", "Hashtags", "Keywords"]
BAD_CHAPTER = re.compile(r"^(intro|introduction|outro|part\s*\d+|chapter\s*\d+|segment\s*\d+)$", re.I)
CHAPTER_LINE = re.compile(r"^\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\s+[-–—]?\s*(.+?)\s*$")
GREETING = re.compile(r"^\s*(hi|hey|hello|welcome( back)?|namaste)\b", re.I)


def fields(text: str) -> dict:
    """Every header field this checker knows, lower-cased values where they are choices."""
    f = {k: checker.field(text, k) for k in ("Kind", "Media", "Cover", "Captions", "AI media", "AI label", "Privacy",
                                              "Made for kids", "Paid promotion", "Talent", "Guest", "Guest consent",
                                              "Collab invite", "Playlist", "Publish at", "Episode")}
    for k in ("Kind", "AI media", "AI label", "Privacy", "Made for kids", "Paid promotion", "Guest consent", "Collab invite"):
        f[k] = f[k].strip().lower()
    return f


def tag_list(s: str) -> list[str]:
    return [t.strip() for t in re.split(r"[,\n]", s or "") if t.strip()]


def tags_chars(tags: list[str]) -> int:
    """YouTube's count (and Postiz's YoutubeSettingsDto): the labels' length, +2 for a tag with a space (quoted)."""
    return sum(len(t) + (2 if " " in t else 0) for t in tags)


def chapters(s: str) -> tuple[list[tuple[int, str]], list[str]]:
    out, bad = [], []
    for line in (s or "").splitlines():
        if not line.strip():
            continue
        m = CHAPTER_LINE.match(line)
        if not m:
            bad.append(line.strip()[:40])
            continue
        h, mi, se, label = m.groups()
        out.append((int(h or 0) * 3600 + int(mi) * 60 + int(se), label.strip()))
    return out, bad


def chapter_problems(s: str) -> list[str]:
    ch, bad = chapters(s)
    p = [f"chapter line is not 'MM:SS Label': {b}" for b in bad[:3]]
    if len(ch) < CHAPTERS_MIN:
        p.append(f"needs at least {CHAPTERS_MIN} chapters, found {len(ch)}")
    if ch and ch[0][0] != 0:
        p.append("the first chapter must start at 00:00")
    for (a, _), (b, lab) in zip(ch, ch[1:], strict=False):
        if b <= a:
            p.append(f"chapters must go up in time ({lab[:30]})")
        elif b - a < CHAPTER_MIN_GAP_S:
            p.append(f"chapter '{lab[:30]}' is under {CHAPTER_MIN_GAP_S} s after the one before")
    for _, lab in ch:
        if BAD_CHAPTER.match(lab):
            p.append(f"chapter label '{lab}' says nothing: use a keyword-clear label")
    return p


def hashtags(text: str) -> list[str]:
    return re.findall(r"#\w+", text or "")


def host_problems(text: str, s: dict) -> list[str]:
    """Owner rule (D-25 via the profile, PLAYBOOK §6): a video a host hosts or appears in carries the host's name keywords
    in the tags, one full name in the description and every name hashtag. On YouTube this BLOCKS (the owner asked for it
    on every video), unlike Instagram's warning."""
    if not checker.host_appears(text):
        return []
    prof = profile.current()
    out = []
    tags = {t.lower() for t in tag_list(s.get("Tags", ""))}
    miss_kw = [k for k in profile.host_keywords(prof) if k.lower() not in tags]
    if miss_kw:
        out.append(f"host name keywords missing in ## Tags: {', '.join(miss_kw)} (PLAYBOOK §6, profile hosts)")
    desc = s.get("Description", "")
    full = profile.host_full_names(prof)
    if full and not any(re.search(r"\b" + re.escape(n) + r"\b", desc, re.I) for n in full):
        out.append(f"host name missing in ## Description: add '{full[0]}' in the first lines (PLAYBOOK §6)")
    have = {h.lower() for h in hashtags(s.get("Hashtags", "") + " " + desc)}
    miss_tag = [t for t in profile.host_tags(prof) if t.lower() not in have]
    if miss_tag:
        out.append(f"host name hashtags missing: {' '.join(miss_tag)} (put the topic tag first: the first 3 show above the title)")
    return out


def default_privacy() -> str:
    """The profile's platforms.youtube.default_privacy (public | unlisted | private), '' when unset or not valid."""
    v = str(profile.get(profile.current(), "platforms.youtube.default_privacy") or "").lower()
    return v if v in PRIVACY else ""


DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def preferred_slot(text: str, now, min_lead=None):
    """The fixed weekly slot for a long episode (profile platforms.youtube.long_slot, e.g. 'Tue 18:30', account time):
    the next one at least min_lead ahead. None for a Short, or when the profile has no valid long_slot (VERIFY_YT B5)."""
    from datetime import timedelta
    if fields(text)["Kind"] != "long":
        return None
    m = re.fullmatch(r"\s*([A-Za-z]{3})[a-z]*\s+(\d{1,2}):(\d{2})\s*", str(profile.get(profile.current(), "platforms.youtube.long_slot") or ""))
    if not m or m.group(1).lower() not in DAYS or int(m.group(2)) > 23 or int(m.group(3)) > 59:
        return None
    lead = min_lead or timedelta(minutes=15)
    local = now.astimezone(profile.TZ)
    for d in range(0, 15):
        day = (local + timedelta(days=d)).date()
        if DAYS[day.weekday()] != m.group(1).lower():
            continue
        from datetime import datetime as _dt
        t = _dt(day.year, day.month, day.day, int(m.group(2)), int(m.group(3)), tzinfo=profile.TZ)
        from datetime import timezone as _tz
        t = t.astimezone(_tz.utc)                             # a fixed instant (TZ follows the active account)
        if t >= now + lead:
            return t
    return None


def check(text: str, regulated: str | None = checker.ACTIVE) -> list[str]:
    if regulated == checker.ACTIVE:
        regulated = niche.active_id()
    f = fields(text)
    s = checker.sections(text)
    p: list[str] = []
    kind = f["Kind"]
    if kind not in KINDS:
        p.append("missing 'Kind: long|short' line in the header")
    media = [x.strip() for x in f["Media"].split(",") if x.strip()]
    if not media or media[0].lower() in ("none", "-", "<file>"):
        p.append("missing 'Media: <video file in INPUT/02_EDITED/youtube>' line in the header (D-16, D-21)")
    elif len(media) != 1:
        p.append("one upload = one video file in 'Media:'")
    elif not media[0].lower().endswith((".mp4", ".mov", ".m4v")):
        p.append(f"Media '{media[0][:40]}' is not a video (mp4, mov, m4v)")
    cover = f["Cover"] if f["Cover"].lower() not in ("", "none", "-") else ""
    for n in media + ([cover] if cover else []):
        if not checker.safe_name(n):
            p.append(f"media name '{n[:40]}' must be a plain file name (no '/', '\\' or '..')")
    if cover and not cover.lower().endswith((".jpg", ".jpeg", ".png")):
        p.append("Cover (the thumbnail) must be a jpg or png")
    if kind == "long" and not cover:
        p.append("a long video needs 'Cover: <thumbnail jpg/png>' (real faces from the episode frames, PLAYBOOK §5)")
    cap = f["Captions"]
    if cap and cap.lower() not in ("none", "-") and not (checker.safe_name(cap) and cap.lower().endswith((".srt", ".vtt", ".sbv"))):
        p.append("Captions must be a plain .srt, .vtt or .sbv file name, or 'none'")
    if f["AI media"] not in ("yes", "no"):
        p.append("missing 'AI media: yes|no' line in the header (YC-05)")
    elif f["AI media"] == "yes" and f["AI label"] != "yes":
        p.append("AI media without 'AI label: yes' (YouTube's altered or synthetic content disclosure, YC-05)")
    if not f["Privacy"] and default_privacy():
        pass                                                  # the profile's default (onboarding yt_default_privacy) applies
    elif f["Privacy"] not in PRIVACY:
        p.append("missing 'Privacy: public|unlisted|private' line")
    if f["Made for kids"] != "no":
        p.append("'Made for kids: no' is required (our channel is never made for kids, PLATFORM_FACTS)")
    if f["Paid promotion"] not in ("yes", "no"):
        p.append("missing 'Paid promotion: yes|no' (tick it for any sponsored or supplier-paid episode, YC-08)")
    if f["Collab invite"] == "yes" and f["Guest consent"] != "yes":
        p.append("Collab invite without 'Guest consent: yes' (the profile's guest_permission_by confirms it first, D-10)")
    if f["Publish at"]:
        from smm_core import publisher
        if publisher.parse_at(f["Publish at"]) is None:
            p.append(f"'Publish at: {f['Publish at'][:30]}' is not YYYY-MM-DD HH:MM")

    need = LONG_SECTIONS if kind == "long" else SHORT_SECTIONS
    for name in need:
        if name not in s:
            p.append(f"missing section: ## {name}")

    for key in [k for k in ("Title", "Title B", "Title C") if k in s]:
        t = " ".join(s[key].split())
        if not 1 <= len(t) <= TITLE_MAX:
            p.append(f"{key} is {len(t)} characters (1-{TITLE_MAX})")
        if "<" in t or ">" in t:
            p.append(f"{key} has '<' or '>' (YouTube refuses them)")
        if hashtags(t):
            p.append(f"{key} has a hashtag: hashtags go at the end of the description, never in the title")
        if GREETING.search(t):
            p.append(f"{key} starts with a greeting")
    if kind == "long" and "Title" in s and "Title B" in s and " ".join(s["Title"].split()).lower() == " ".join(s["Title B"].split()).lower():
        p.append("Title B is the same as Title: A/B titles must differ in the angle, not a word")

    desc = s.get("Description", "")
    if len(desc.encode("utf-8")) > DESC_MAX_BYTES:
        p.append(f"description is {len(desc.encode('utf-8'))} bytes (max {DESC_MAX_BYTES})")
    if "<" in desc or ">" in desc:
        p.append("description has '<' or '>' (YouTube refuses them)")
    if kind == "long" and "Chapters" in s:
        p += chapter_problems(s["Chapters"])

    tags = tag_list(s.get("Tags", ""))
    if tags_chars(tags) > TAGS_MAX_CHARS:
        p.append(f"tags are {tags_chars(tags)} characters in all (max {TAGS_MAX_CHARS}, a tag with a space counts 2 more)")
    if any(t.startswith("#") for t in tags):
        p.append("## Tags are video tags (no '#'); hashtags go in ## Hashtags")
    all_tags = hashtags(s.get("Hashtags", "") + " " + desc)
    if len(set(x.lower() for x in all_tags)) > HASHTAG_IGNORE_OVER:
        p.append(f"more than {HASHTAG_IGNORE_OVER} hashtags: YouTube ignores all of them")
    elif len(set(x.lower() for x in all_tags)) > HASHTAGS_MAX:
        p.append(f"{len(set(all_tags))} hashtags (team limit {HASHTAGS_MAX}; 2-3 topic tags + the host name tags)")

    if kind == "long" and "Thumbnail text" in s:
        words = [w for w in re.split(r"\s+", s["Thumbnail text"].strip()) if w]
        if s["Thumbnail text"].strip().lower() not in ("none", "-") and len(words) > THUMB_WORDS_MAX:
            p.append(f"thumbnail text has {len(words)} words (max {THUMB_WORDS_MAX}; 1-2 preferred)")
        title_words = " ".join(s.get("Title", "").lower().split()).split()
        tw = [w.lower() for w in words]
        runs = {" ".join(title_words[i:i + 3]) for i in range(max(0, len(title_words) - 2))}
        if len(tw) >= 3 and any(" ".join(tw[i:i + 3]) in runs for i in range(len(tw) - 2)):
            p.append("thumbnail text repeats 3 words of the title: say something the title does not")
    if kind == "long" and "Pinned comment" in s and not s["Pinned comment"].strip():
        p.append("## Pinned comment is empty")

    p += host_problems(text, s)

    if regulated:
        p += niche.phrase_problems(text, regulated)
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for m in (rx.finditer(text) if rx else ()):
            if m.group(0).lower() not in allow:
                p.append(f"blocked hashtag family (YC-07): '{m.group(0)}'")
    return p


def warnings(text: str) -> list[str]:
    """Never blocks; shown to the reviewer and the owner."""
    s = checker.sections(text)
    f = fields(text)
    w = []
    t = " ".join(s.get("Title", "").split())
    if len(t) > TITLE_AIM:
        w.append(f"title is {len(t)} characters: aim for {TITLE_AIM} or fewer (it is cut on most surfaces)")
    g = f.get("Guest", "") if isinstance(f, dict) else ""
    if g and g.lower() not in ("none", "-") and t.lower().startswith(g.split()[0].lower()):
        w.append("title opens with the guest's name: package the idea, use a role (RR-07)")
    if t.rstrip().endswith("?"):
        w.append("question titles did worse in 2026 data: prefer a statement (PLAYBOOK §4)")
    if f["Kind"] == "long" and (not f["Captions"] or f["Captions"].lower() in ("none", "-")):
        w.append("no caption file: upload a corrected caption file (names of companies and regulators right)")
    n = len(hashtags(s.get("Hashtags", "")))
    if n and n < 2:
        w.append("use 2-3 precise topic hashtags")
    return w


def youtube_fields(text: str) -> dict:
    """What the senders need: Postiz settings (title, privacy, made for kids, tags) and the API fallback's snippet/status."""
    s = checker.sections(text)
    f = fields(text)
    desc = s.get("Description", "").strip()
    tags_h = " ".join(hashtags(s.get("Hashtags", "")))
    if tags_h and not all(h in desc for h in hashtags(s.get("Hashtags", ""))):
        desc = (desc + "\n\n" + tags_h).strip()
    if s.get("Chapters") and s["Chapters"].strip() not in desc:
        desc = (desc + "\n\n" + s["Chapters"].strip()).strip()
    return {"kind": f["Kind"], "title": " ".join(s.get("Title", "").split())[:TITLE_MAX],
            "titles_ab": [" ".join(s[k].split()) for k in ("Title B", "Title C") if s.get(k, "").strip()],
            "description": desc, "tags": tag_list(s.get("Tags", "")), "privacy": f["Privacy"] or default_privacy() or "private",
            "made_for_kids": False, "paid_promotion": f["Paid promotion"] == "yes", "thumbnail": f["Cover"] if f["Cover"].lower() not in ("", "none", "-") else "",
            "captions": f["Captions"] if f["Captions"].lower() not in ("", "none", "-") else "",
            "playlist": f["Playlist"] if f["Playlist"].lower() not in ("", "none", "-") else "",
            "pinned_comment": s.get("Pinned comment", "").strip(), "ai_media": f["AI media"] == "yes",
            "end_screen": s.get("End screen and cards", "").strip()}


sender_fields = youtube_fields          # the generic name the engine's publisher asks the post_check hook for
extra_media_fields = ("Captions",)      # approval.media_names hashes the caption file into the owner's yes (media_sha256)
