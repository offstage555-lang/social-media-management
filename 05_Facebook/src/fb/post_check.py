"""The Facebook post-pack checker (platform.json hook "post_check"; constitution FC-04..FC-10, playbook FP-04..FP-09).

One post = one file `accounts/<a>/facebook/pack/<week>/<date>/post_<n>.md` (format: agents/fb-writer.md "Post pack
file"; good examples in examples/FB-14-reel-captions/). check(text) returns the problems (empty = pass); the approval
list, the publisher, the Postiz sender, the Graph API fallback and tools/pack_check.py all call it, so a failing post
never reaches the owner and is never sent.

Header lines (before the first '## '):
  Kind: reel | video | text | photo | album | story
  Media: <file(s) in INPUT/02_EDITED/facebook, or designs/<folder>/slide_NN.png> | none (text only)
  Cover: <jpg/png> | none          AI media: yes | no            Talent: host + guest | guest | host | none
  Guest: <name> | none             Guest consent: yes | pending | n/a
  Collab invite: yes | no          Collab page: <the guest's Page id> | none
  Link: none | <the profile's episode link>   (FD-05: only on the 2 big posts a month)
  Background: none | <text_format_preset_id>  (text posts of 130 characters or fewer)
  Region: <one of the profile's regions> | all      Crosspost of: <IG/YT pack file> | none
  Publish at: YYYY-MM-DD HH:MM (account time; optional)                Episode: <id>
Sections: ## Caption (not for a story), ## Search phrase, ## Hashtags, ## Keywords, ## Title (video), ## Alt text
(photo, album), ## Chapters (video, optional), ## Cover text (optional).

Account facts only from the profile (D-27): host names, name keywords and hashtags (D-25, FC-07), the niche pack, the
episode link and the link allowance (platforms.facebook.links_per_month, default 2). Limits: rules/PLATFORM_FACTS.md.
"""
from __future__ import annotations

import re
from pathlib import Path

from smm_core import checker, fileio, modes, niche, profile

KINDS = ("reel", "video", "text", "photo", "album", "story")
VIDEO_EXT = (".mp4", ".mov", ".m4v")
IMAGE_EXT = (".jpg", ".jpeg", ".png")
LINE1_MAX = 125                                  # FP-04: the full hook before "See more", with the search phrase
WORDS = {"reel": (15, 120, 30, 60), "video": (15, 150, 30, 80), "album": (15, 120, 30, 60),   # (hard min, hard max, aim min, aim max)
         "photo": (0, 80, 0, 30), "text": (3, 80, 0, 30)}
BACKGROUND_MAX = 130                             # Postiz FACEBOOK_PRESET_MAX_CHARS; Facebook's background posts
TOPIC_TAGS_MAX = 3                               # FP-07: 0-3 CamelCase topic hashtags (the host's name tags do not count)
ALBUM_MAX = 10
TITLE_MAX = 100
MENTIONS_MAX = 3
STORY_SLOTS = 1                                  # one story a day on top of the ramp's feed posts
DEFAULT_LINKS_PER_MONTH = 2                      # FD-05 / FF-09: free Pages ~2 external links a month
GREETING = re.compile(r"^\s*(hi|hey|hello|welcome( back)?|namaste|what'?s up|good (morning|evening))\b", re.I)
BAIT = re.compile(r"\b(comment|type|reply|drop)\s+(yes|yes!|a\s+\S+|['\"]?\w+['\"]?\s+(below|if))\b|\bshare (this )?if\b|\btag (a|your) "
                  r"(friend|mate|colleague|boss)\b|\blike (this )?if\b|\bwatch (till|until|to) the end\b|\breact with\b|"
                  r"\bvote (with|using) (a )?(reaction|like|heart)|\bsmash (that|the) like\b|\bshare (this|it) with (\w+ )?friends?\b|"
                  r"\bcomment ['\"]?\w+['\"]? (and|to) (get|receive)\b", re.I)          # FC-06: Meta's engagement-bait list
URL = re.compile(r"https?://\S+|\bwww\.\S+", re.I)
MENTION = re.compile(r"(?<![\w@])@[A-Za-z0-9_.]{2,}")


def fields(text: str) -> dict:
    f = {k: checker.field(text, k) for k in ("Kind", "Media", "Cover", "AI media", "Talent", "Guest", "Guest consent", "Collab invite",
                                              "Collab page", "Link", "Background", "Region", "Crosspost of", "Publish at", "Episode")}
    for k in ("Kind", "AI media", "Guest consent", "Collab invite"):
        f[k] = f[k].strip().lower()
    return f


def _none(v: str) -> bool:
    return (v or "").strip().lower() in ("", "none", "-", "n/a")


def media_list(f: dict) -> list[str]:
    return [] if _none(f["Media"]) else [x.strip() for x in f["Media"].split(",") if x.strip()]


def hashtags(s: str) -> list[str]:
    return re.findall(r"#\w+", s or "")


def caption_lines(caption: str) -> list[str]:
    return [ln for ln in (caption or "").splitlines() if ln.strip()]


def words(s: str) -> int:
    return len(re.findall(r"[\w'’-]+", re.sub(r"#\w+", " ", s or "")))


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", (s or "").lower()).split())


def name_tags() -> set[str]:
    prof = profile.current()
    return {t.lower() for t in profile.host_tags(prof)} | {"#" + "".join(k.split()).lower() for k in profile.host_keywords(prof)}


def episode_link() -> str:
    return str((profile.current().get("episode_link") or {}).get("url") or "").strip()


def links_per_month() -> int:
    v = profile.get(profile.current(), "platforms.facebook.links_per_month")
    try:
        return max(0, int(v)) if v not in (None, "") else DEFAULT_LINKS_PER_MONTH
    except (TypeError, ValueError):
        return DEFAULT_LINKS_PER_MONTH


def regions() -> list[str]:
    prof = profile.current()
    r = profile.get(prof, "platforms.facebook.regions") or []
    if not r or [str(x).strip().lower() for x in (r if isinstance(r, list) else [r])] == ["same"]:
        r = prof.get("audience_regions") or []
    return [str(x).strip() for x in (r if isinstance(r, list) else str(r).split(",")) if str(x).strip()]


# ---------- the link allowance (FD-05): links already used this month, from the senders' own logs ----------

_LINKS: dict = {}


def _fb_dir() -> Path | None:
    d = profile._ACTIVE.get("dir")
    return Path(d) / "facebook" if d else None


def links_used(fb: Path | None = None, month: str = "", except_sha: str = "") -> list[str]:
    """Post files with a Link that went (or are going) out in this calendar month (account time): board/published.csv,
    postiz_log.csv and fb_api_log.csv, latest row per version, modes queue/published/sending. Python logs only."""
    fb = fb or _fb_dir()
    if fb is None or not (fb / "board").is_dir():
        return []
    month = month or fileio.utcnow().astimezone(profile.TZ).strftime("%Y-%m")
    logs = [fb / "board" / n for n in ("published.csv", "postiz_log.csv", "fb_api_log.csv", "published_dryrun.csv")]
    key = (str(fb), month, except_sha, tuple((p.stat().st_mtime_ns if p.exists() else 0) for p in logs))
    if _LINKS.get("k") == key:
        return list(_LINKS["v"])
    last: dict[str, dict] = {}
    for p in logs:
        for r in fileio.read_rows(p):
            last[(p.name, r.get("sha256", ""))] = r
    out = set()
    for (_, sha), r in last.items():
        if sha == except_sha or not modes.taken(r, dry=True):        # the shared list (V3 R7-2)
            continue
        when = fileio.parse_time(r.get("scheduled_at") or r.get("time") or "")
        if not when or when.astimezone(profile.TZ).strftime("%Y-%m") != month:
            continue
        rel = r.get("path") or r.get("file") or ""
        if "/pack/" in rel:
            rel = "pack/" + rel.split("/pack/", 1)[1]
        f = fb / rel
        try:
            if not _none(checker.field(f.read_text(encoding="utf-8", errors="ignore"), "Link")):
                out.add(rel)
        except OSError:
            continue
    _LINKS.update(k=key, v=sorted(out))
    return sorted(out)


def link_problems(text: str, f: dict, s: dict) -> list[str]:
    p = []
    body = "\n".join(v for k, v in s.items() if k not in ("Keywords", "Search phrase"))
    link = "" if _none(f["Link"]) else f["Link"].strip()
    stray = [u for u in URL.findall(body) if not link or not u.rstrip(".,)").startswith(link.rstrip("/"))]
    if stray:
        p.append(f"a link in the text ({stray[0][:40]}): links only through the 'Link:' header, and only the episode link (FC-09, FD-05)")
    if link:
        ep = episode_link()
        if not ep:
            p.append("'Link:' set but the profile has no episode link (episode_link.url): ask the owner through CUE (FC-09)")
        elif not link.rstrip("/").startswith(ep.rstrip("/")):
            p.append(f"'Link: {link[:40]}' is not the profile's episode link: no other external links (FD-05)")
        if not URL.fullmatch(link):
            p.append("'Link:' must be one https:// URL")
        cap = links_per_month()
        from smm_core import approval
        here = _fb_dir()
        sha = ""
        try:
            sha = approval.text_hash(text)
        except Exception:
            pass
        used = [u for u in links_used(here) if not (here and (here / u).is_file() and approval.file_hash(here / u) == sha)]
        if len(used) >= cap:
            p.append(f"link allowance used: {len(used)} of {cap} this month ({', '.join(used[:3])}); drop the Link line "
                     "(the Page button and the pinned post carry the episode link, FD-05)")
    return p


# ---------- the checker ----------

def host_problems(text: str, s: dict) -> list[str]:
    """FC-07 (owner rule D-25 via the profile): a post a host hosts or appears in carries every host name keyword in
    ## Keywords, one full name in the caption and every name hashtag in ## Hashtags. Blocks on Facebook."""
    if not checker.host_appears(text):
        return []
    prof = profile.current()
    out = []
    kw = _norm(s.get("Keywords", ""))
    miss = [k for k in profile.host_keywords(prof) if _norm(k) not in kw]
    if miss:
        out.append(f"host name keywords missing in ## Keywords: {', '.join(miss)} (FC-07, profile hosts)")
    if (fields(text).get("Kind") or "").strip() == "story":
        return out                                   # a story has no caption or hashtags: FC-07 is its ## Keywords (V3 C-6)
    cap = s.get("Caption", "") + "\n" + s.get("Title", "")
    full = profile.host_full_names(prof)
    if full and not any(re.search(r"\b" + re.escape(n) + r"\b", cap, re.I) for n in full):
        out.append(f"host name missing in the caption: add '{full[0]}' (FC-07)")
    have = {h.lower() for h in hashtags(s.get("Hashtags", "") + " " + s.get("Caption", ""))}
    miss_t = [t for t in profile.host_tags(prof) if t.lower() not in have]
    if miss_t:
        out.append(f"host name hashtags missing: {' '.join(miss_t)} (FC-07; they do not count in the 0-3 topic tags)")
    return out


def check(text: str, regulated: str | None = checker.ACTIVE) -> list[str]:
    if regulated == checker.ACTIVE:
        regulated = niche.active_id()
    f = fields(text)
    s = checker.sections(text)
    p: list[str] = []
    kind = f["Kind"]
    if kind not in KINDS:
        p.append(f"missing 'Kind: {'|'.join(KINDS)}' line in the header")
    media = media_list(f)
    for n in media + ([] if _none(f["Cover"]) else [f["Cover"].strip()]):
        if not (checker.safe_name(n) or checker.safe_design_ref(n)):
            p.append(f"media name '{n[:40]}' must be a plain file name (no '/', '\\' or '..') or designs/<folder>/slide_NN.png")
    vids = [m for m in media if m.lower().endswith(VIDEO_EXT)]
    imgs = [m for m in media if m.lower().endswith(IMAGE_EXT)]
    if kind in ("reel", "video") and (len(media) != 1 or len(vids) != 1):
        p.append(f"a {kind} is one video file in 'Media:' (mp4, mov, m4v) from INPUT/02_EDITED/facebook (D-16, D-21)")
    if kind == "photo" and (len(media) != 1 or len(imgs) != 1):
        p.append("a photo post is one jpg/png in 'Media:'")
    if kind == "album" and not (2 <= len(imgs) == len(media) <= ALBUM_MAX):
        p.append(f"an album is 2-{ALBUM_MAX} jpg/png files in 'Media:'")
    if kind == "story" and len(media) != 1:
        p.append("a story is exactly one photo or video (FF-05; each media is its own story)")
    if kind == "text" and media:
        p.append("a text post has 'Media: none' (use photo or album for images)")
    if f["AI media"] not in ("yes", "no"):
        p.append("missing 'AI media: yes|no' line in the header (FC-05: AI media goes out with Meta's AI label, made_with_ai)")
    if f["Collab invite"] == "yes":
        if f["Guest consent"] != "yes":
            p.append("Collab invite without 'Guest consent: yes': the profile's guest_permission_by confirms first (FC-10, D-10)")
        if not re.fullmatch(r"\d{5,25}", f["Collab page"].strip()):
            p.append("Collab invite needs 'Collab page: <the guest's numeric Page id>' (FC-10)")
        if kind not in ("reel", "video"):
            p.append("Collab invites are for reels and videos only (FF-11)")
    if f["Publish at"]:
        from smm_core import publisher
        if publisher.parse_at(f["Publish at"]) is None:
            p.append(f"'Publish at: {f['Publish at'][:30]}' is not YYYY-MM-DD HH:MM")
    bg = "" if _none(f["Background"]) else f["Background"].strip()
    if bg and kind != "text":
        p.append("'Background:' is only for text posts")
    if bg and not re.fullmatch(r"\d{6,20}", bg):
        p.append("'Background:' is a numeric text_format_preset_id (Postiz FACEBOOK_PRESETS) or none")

    if kind == "story":
        need = ["Keywords"]
    else:
        need = ["Caption", "Search phrase", "Hashtags", "Keywords"] + (["Title"] if kind == "video" else []) \
            + (["Alt text"] if kind in ("photo", "album") else [])
    for name in need:
        if name not in s:
            p.append(f"missing section: ## {name}")

    caption = s.get("Caption", "")
    lines = caption_lines(caption)
    if kind != "story" and "Caption" in s:
        first = lines[0].strip() if lines else ""
        phrase = " ".join(s.get("Search phrase", "").split())
        if not first:
            p.append("## Caption is empty")
        else:
            if len(first) > LINE1_MAX:
                p.append(f"caption line 1 is {len(first)} characters (max {LINE1_MAX}: the whole hook shows before 'See more', FP-04)")
            if GREETING.search(first):
                p.append("caption line 1 starts with a greeting: open on the topic (FP-03)")
            if phrase and _norm(phrase) not in _norm(first):
                p.append(f"caption line 1 must contain the search phrase '{phrase[:50]}' (FP-04: Facebook search and AI answers read line 1)")
        if "Search phrase" in s and not phrase:
            p.append("## Search phrase is empty (the phrase people type into Facebook search, FB-04)")
        n = words(caption)
        lo, hi, _, _ = WORDS.get(kind, (0, 9999, 0, 0))
        if bg:
            if len(caption.strip()) > BACKGROUND_MAX:
                p.append(f"a background post is {BACKGROUND_MAX} characters at most ({len(caption.strip())})")
        elif kind in WORDS and not lo <= n <= hi:
            p.append(f"caption has {n} words ({kind}: {lo}-{hi}; aim {WORDS[kind][2]}-{WORDS[kind][3]}, FP-05)")
        if caption.count("?") > 1:
            p.append(f"caption asks {caption.count('?')} questions: at most one honest, specific question (FP-05)")
    if kind == "video":
        t = " ".join(s.get("Title", "").split())
        if not 1 <= len(t) <= TITLE_MAX:
            p.append(f"## Title is {len(t)} characters (1-{TITLE_MAX})")
        if hashtags(t):
            p.append("## Title has a hashtag (hashtags go at the end of the caption)")
    if kind in ("photo", "album") and "Alt text" in s:
        alt = s["Alt text"].strip()
        if not alt:
            p.append("## Alt text is empty (1-2 sentences describing the image, FP-08)")
        elif alt.count(",") >= 6:
            p.append("alt text looks like a keyword list; describe the image instead (FP-08)")

    allt = " ".join(s.get(k, "") for k in ("Caption", "Title", "Cover text", "Story text"))
    if BAIT.search(allt):
        p.append(f"engagement bait '{BAIT.search(allt).group(0)}' (FC-06: Meta demotes it; ask one real question instead)")
    tags = {t.lower() for t in hashtags(s.get("Hashtags", "") + " " + caption)}
    nset = name_tags()
    topic = tags - nset
    if len(topic) > TOPIC_TAGS_MAX:
        p.append(f"{len(topic)} topic hashtags (0-{TOPIC_TAGS_MAX}, CamelCase; the host's name tags do not count, FP-07)")
    if len(MENTION.findall(allt)) > MENTIONS_MAX:
        p.append(f"more than {MENTIONS_MAX} @mentions: only Pages that are in the content (FP-08)")

    p += link_problems(text, f, s)
    p += host_problems(text, s)

    if regulated:                                    # FC-08: the niche pack's phrases and hashtag families
        p += niche.phrase_problems(text, regulated, label="FC-08")
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for m in (rx.finditer(text) if rx else ()):
            if m.group(0).lower() not in allow:
                p.append(f"blocked hashtag family (FC-08): '{m.group(0)}'")
    return p


def warnings(text: str) -> list[str]:
    """Never blocks; shown to the reviewer and the owner."""
    f = fields(text)
    s = checker.sections(text)
    w = []
    kind = f["Kind"]
    n = words(s.get("Caption", ""))
    if kind in WORDS and not ("" if _none(f["Background"]) else f["Background"]):
        _, _, a, b = WORDS[kind]
        if n and not a <= n <= b:
            w.append(f"caption has {n} words: aim {a}-{b} for a {kind} (FP-05)")
    if s.get("Caption") and "?" not in s.get("Caption", "") and kind in ("reel", "video", "album"):
        w.append("no question in the caption: one honest, specific question helps comments (FP-05)")
    for t in hashtags(s.get("Hashtags", "")):
        if t.lower() not in name_tags() and t[1:].islower() and len(t) > 12:
            w.append(f"{t}: write long hashtags in CamelCase (FP-07)")
    r = f["Region"].strip()
    if r and r.lower() != "all" and regions() and r.lower() not in [x.lower() for x in regions()]:
        w.append(f"Region '{r}' is not one of the profile's regions ({', '.join(regions())})")
    if f["Collab invite"] == "yes":
        w.append("a Collab invite goes out after the post is live, through tools/fb_collab.py (max 10 a day, FF-11)")
    if kind == "reel" and _none(f["Cover"]):
        w.append("no cover: name a real frame from the clip (FP-06, owner rule on faces)")
    return w


def sender_fields(text: str) -> dict:
    """What the senders need (the engine's publisher asks the post_check hook for it): the Postiz Facebook settings
    and the Graph API fallback's fields. The caption gets the hashtags (when not in it yet) and, for a non-text post,
    the episode link at the end (Facebook shows a link in a video caption as plain text)."""
    s = checker.sections(text)
    f = fields(text)
    cap = s.get("Caption", "").strip()
    tags = " ".join(t for t in hashtags(s.get("Hashtags", "")) if t.lower() not in cap.lower())
    if tags:
        cap = (cap + "\n\n" + tags).strip()
    link = "" if _none(f["Link"]) else f["Link"].strip()
    if s.get("Chapters", "").strip() and f["Kind"] == "video" and s["Chapters"].strip() not in cap:
        cap = (cap + "\n\n" + s["Chapters"].strip()).strip()
    if link and f["Kind"] != "text" and link not in cap:
        cap = (cap + "\n\n" + link).strip()
    return {"kind": f["Kind"], "description": cap if f["Kind"] != "story" else "", "title": " ".join(s.get("Title", "").split())[:TITLE_MAX],
            "link": link if f["Kind"] == "text" else "", "background": "" if _none(f["Background"]) else f["Background"].strip(),
            "made_with_ai": f["AI media"] == "yes", "post_type": "story" if f["Kind"] == "story" else "post",
            "collab_page": f["Collab page"].strip() if f["Collab invite"] == "yes" and f["Guest consent"] == "yes" else "",
            "alt_text": s.get("Alt text", "").strip(), "media": media_list(f), "region": f["Region"].strip()}


def slot_group(text: str) -> str:
    """The publisher's per-day counter for this post: 'story' (its own slot a day) or 'feed' (the ramp, FD-01)."""
    return "story" if fields(text)["Kind"] == "story" else "feed"


def day_cap(fb_dir, day, group: str | None = None) -> int | None:
    """The engine's publisher asks this for each day: the ramp's feed posts (FD-01) for 'feed' (and for no group), the
    story slots for 'story' (stories do not count in the ramp, FP-10). VERIFY_FB M3: never feed + 1 for any kind."""
    from fb import ramp
    try:
        return STORY_SLOTS if group == "story" else ramp.cap(Path(fb_dir), day)
    except Exception:                     # never stop a send over the ramp: the profile's posts_per_day applies
        return None


LIVE = (*modes.TAKEN, "dry-run")       # may be live: the engine's one shared list (smm_core.modes, V3 C-7/R7-2)


def day_used(fb_dir, day, group: str, post=None, except_sha: str = "", dry: bool = False, now=None) -> int:
    """Posts of this group already given that day: queued or sent (the senders' logs, latest row per version), plus the
    approved, unsent posts with their own 'Publish at' on that day that come before this one (by time, then path).
    The one count both slot sources use, so 'Publish at' cannot pass the ramp (VERIFY_FB M3)."""
    from smm_core import approval, publisher
    fb = Path(fb_dir)
    names = ["published.csv", "postiz_log.csv", "fb_api_log.csv"] + (["published_dryrun.csv"] if dry else [])
    last: dict[str, dict] = {}
    for n in names:
        for r in fileio.read_rows(fb / "board" / n):
            r = dict(r, mode=modes.mode_of(r))
            k = r.get("sha256", "")
            if k:
                last[k] = r if k not in last or r.get("mode") != "dry-run" or last[k].get("mode") == "dry-run" else last[k]
    counted: set[str] = set()

    def grp(rel: str) -> str:
        try:
            return slot_group((fb / rel).read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            return "feed"
    for sha, r in last.items():
        if sha == except_sha or r.get("mode") not in LIVE:
            continue
        t = fileio.parse_time(r.get("scheduled_at", ""))
        rel = r.get("path") or r.get("file") or ""
        if "/pack/" in rel:
            rel = "pack/" + rel.split("/pack/", 1)[1]
        if t and t.astimezone(profile.TZ).date() == day and grp(rel) == group:
            counted.add(sha)
    me_at, me_rel = None, ""
    if post is not None:
        me_rel = Path(post).relative_to(fb).as_posix() if str(post).startswith(str(fb)) else str(post)
        me_at = publisher.parse_at(checker.field(Path(post).read_text(encoding="utf-8", errors="ignore"), "Publish at") or "")
    for row in approval.approved(fb, "post", now or fileio.utcnow()):
        sha = row["sha256"]
        if sha in counted or sha == except_sha or (sha in last and last[sha].get("mode") not in LIVE):
            continue
        f = fb / row["path"]
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        at = publisher.parse_at(checker.field(text, "Publish at") or "")
        if not at or at.astimezone(profile.TZ).date() != day or slot_group(text) != group:
            continue
        if me_at is None or (at, row["path"]) < (me_at, me_rel):
            counted.add(sha)
    return len(counted)


