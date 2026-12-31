"""The LinkedIn post-pack checker (platform.json hook "post_check"; constitution LC-01..LC-14, playbook LP-01..LP-16).

One post = one file `accounts/<a>/linkedin/pack/<week>/<date>/post_<n>.md` (format: agents/li-writer.md "Post pack file";
good examples in examples/LI-14-host-text-posts/ and examples/LI-15-document-carousels/). check(text) returns the
problems (empty = pass); the approval list, the publisher, the Postiz sender, the API fallback, the by-hand list and
tools/pack_check.py all call it, so a failing post never reaches the owner and is never sent.

Header lines (before the first '## '):
  Author: HOST | PAGE                 (LD-01: every item says which profile it is for; never mixed)
  Kind: text | document | image | multi_image | video | poll | newsletter
  Media: <file(s) in INPUT/02_EDITED/linkedin, or designs/<folder>/carousel.pdf> | none
  AI media: yes | no                  Talent: host + guest | guest | host | none
  Guest: <name> | none                Guest consent: yes | pending | n/a
  Mentions: <exact Company Page name>=<organization id>, ... | none   (only Pages really in the post, LP-08)
  Link: none | <the profile's episode link>   (LD-06: only a PAGE 'episode out' post or a newsletter)
  Crosspost of: <IG/YT/FB file> | none        Episode: <id>          Publish at: YYYY-MM-DD HH:MM (optional, the author's slot)
Sections: ## Post (the commentary), ## Topic (the lane keyword phrase), ## Specific (the first-hand specific with its
transcript time or source), ## Keywords, ## Hashtags, ## Host line (HOST posts: the host's own point of view), ## Title
(document, video, newsletter), ## Alt text (image, multi_image), ## Poll (poll), ## First comment (optional, same author).

Account facts only from the profile (D-27): host names, name keywords and hashtags (D-25, LC-07), the niche pack, the
episode link, the Page name and the senders. Limits: rules/PLATFORM_FACTS.md (LF-xx).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from smm_core import checker, fileio, modes, niche, profile

AUTHORS = ("host", "page")
KINDS = ("text", "document", "image", "multi_image", "video", "poll", "newsletter")
VIDEO_EXT = (".mp4",)
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".gif")
DOC_EXT = (".pdf",)
extra_media_types = DOC_EXT                       # the engine lets .pdf documents through as media (D-37)
MAX_CHARS = 3000                                  # LF-02: the commentary limit
LENGTH = {"text": (900, 2200), "document": (300, 1200), "image": (300, 1200), "multi_image": (300, 1200),
          "video": (300, 1200), "poll": (150, 1200), "newsletter": (1500, 20000)}     # LP-04 (L3 R1)
LINE1_WORDS = 10                                  # LP-03 (L3 R3)
HOOK_CHARS = 140                                  # LP-03: claim + topic keyword in the first 140 characters (L3 R2)
EMOJI_MAX = 3                                     # LP-05 (L3 R6)
TOPIC_TAGS_MAX = 2                                # LP-07: 0-2 neutral topic tags; the host's name tags do not count
                                                  # are required and never count (V3 LI-3)
MENTIONS_MAX = 5                                  # LP-08 (L3 R9)
MULTI_MAX = 20                                    # LF-04
POLL_Q, POLL_OPT = 140, 30                        # LF-05
POLL_DAYS = {"1": "ONE_DAY", "3": "THREE_DAYS", "7": "SEVEN_DAYS", "14": "FOURTEEN_DAYS"}
FIRST_COMMENT_MAX = 1250
PARA_FAIL = 450                                   # LP-05: about 3 lines at mobile width (warn above 300)
TITLE_MAX = 150

URL = re.compile(r"https?://\S+|\bwww\.\S+|\blnkd\.in/\S+", re.I)
ORG_MENTION = re.compile(r"@\[([^\]]{1,100})\]\((urn:li:organization:\d{1,20})\)")
PERSON_MENTION = re.compile(r"urn:li:(person|member):", re.I)
BAD_AT = re.compile(r"(?<![\w\[])@(?!\[)[A-Za-z][\w.-]{1,}")
BAIT = re.compile(r"\b(like|repost|share) (this|if)\b|\bfollow (me|us)\b|\btag (a|your) (friend|colleague|mate|boss)\b|"
                  r"\bcomment ['\"]?\w+['\"]? (below )?(to|and) (get|receive)\b|\bcomment ['\"]?(yes|agree|me|interested)['\"]?\b|"
                  r"\bagree\s*\?|\bdm me\b|\bsend me a dm\b|\bmessage me for\b|\bthoughts\s*\?\s*$|\b(giveaway|sweepstakes?|contest|raffle)\b|"
                  r"\bwin (a|an|free)\b|\bsmash (that|the) like\b", re.I | re.M)          # LC-06 (L3 R11; L1 F8, §5 items 2, 9)
AI_PHRASES = ["here's the thing", "here’s the thing", "here's why:", "let that sink in", "game-changer", "game changer", "delve",
              "leverage", "unlock", "landscape", "in today's fast-paced", "in today’s fast-paced", "navigate the complexities",
              "it's not just", "not just about", "buckle up", "a testament to", "in the ever-evolving", "seamlessly", "elevate your"]
CONTRAST = re.compile(r"\b(it'?s|this is|that'?s) not (just )?(about )?[^.?!\n]{1,40}[,;:]\s*(it'?s|but)\b|\bnot just [^.?!\n]{1,40} but\b", re.I)
TRIPLE_NO = re.compile(r"(?:^|\n|\.\s)No [^.\n]{1,30}\.\s*No [^.\n]{1,30}\.\s*No [^.\n]{1,30}\.", re.I)
GREETING = re.compile(r"^\s*(hi|hey|hello|welcome( back)?|namaste|good (morning|evening)|happy \w+day)\b", re.I)
SENSITIVE_POLL = re.compile(r"\b(election|vote for|party|religion|abortion|immigra\w*|health|disease|covid|vaccine|gender|"
                            r"sexual\w*|race|ethnic\w*|war|politic\w*|addict\w*|gambling problem|salary of)\b", re.I)
ACRONYM_OK = {"API", "CEO", "COO", "CTO", "CFO", "CMO", "B2B", "B2C", "SEO", "KPI", "ROI", "EU", "UK", "US", "USA", "UAE", "GDPR", "SAAS",
              "LATAM", "CRM", "ICP", "PDF", "AI", "SDK", "OTT", "FAQ", "HR", "SLA", "NPS", "ARPU", "LTV", "CAC", "ESG", "CSR", "SME", "QA", "BD", "PR"}
# niche acronyms (KYC, GGR, ...) come from the niche pack (niche.acronyms, D-27)
MONTHS = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\b|\bq[1-4]\b|\b(19|20)\d\d\b", re.I)


def fields(text: str) -> dict:
    f = {k: checker.field(text, k) for k in ("Author", "Kind", "Media", "AI media", "Talent", "Guest", "Guest consent", "Mentions",
                                              "Link", "Crosspost of", "Publish at", "Episode")}
    for k in ("Author", "Kind", "AI media", "Guest consent"):
        f[k] = f[k].strip().lower()
    return f


def _none(v: str) -> bool:
    return (v or "").strip().lower() in ("", "none", "-", "n/a")


def media_list(f: dict) -> list[str]:
    return [] if _none(f["Media"]) else [x.strip() for x in f["Media"].split(",") if x.strip()]


def hashtags(s: str) -> list[str]:
    return re.findall(r"(?<![\w&])#\w+", s or "")


def lines(body: str) -> list[str]:
    return [ln for ln in (body or "").splitlines() if ln.strip()]


def words(s: str) -> int:
    return len(re.findall(r"[\w'’-]+", re.sub(r"#\w+", " ", s or "")))


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", (s or "").lower()).split())


def emojis(s: str) -> int:
    n = 0
    for ch in s or "":
        o = ord(ch)
        if 0x1F300 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF or 0x1F000 <= o <= 0x1F2FF:
            n += 1
    return n


def unicode_styled(s: str) -> bool:
    """Unicode 'bold'/'italic' letters (Mathematical Alphanumeric Symbols): unreadable for screen readers and search (LP-05)."""
    return any(0x1D400 <= ord(ch) <= 0x1D7FF for ch in s or "") or any(unicodedata.name(ch, "").startswith("MATHEMATICAL") for ch in s or "")


def name_tags() -> set[str]:
    prof = profile.current()
    return {t.lower() for t in profile.host_tags(prof)} | {"#" + "".join(k.split()).lower() for k in profile.host_keywords(prof)}


def episode_link() -> str:
    return str((profile.current().get("episode_link") or {}).get("url") or "").strip()


def mentions_header(f: dict) -> dict[str, str]:
    """'Mentions: Acme Payments=12345, Other Co=678' -> {name: org id}."""
    out = {}
    if _none(f["Mentions"]):
        return out
    for part in f["Mentions"].split(","):
        name, _, oid = part.rpartition("=")
        if name.strip() and oid.strip():
            out[name.strip()] = oid.strip()
    return out


def poll_spec(s: dict) -> dict:
    """## Poll: 'Question: ...', '- option' lines (2-4), 'Duration: 1|3|7|14 days'."""
    body = s.get("Poll", "")
    q = re.search(r"^\s*Question\s*:\s*(.+)$", body, re.M | re.I)
    d = re.search(r"^\s*Duration\s*:\s*(\d+)", body, re.M | re.I)
    opts = [re.sub(r"^\s*[-*]\s*", "", ln).strip() for ln in body.splitlines() if re.match(r"^\s*[-*]\s+\S", ln)]
    return {"question": q.group(1).strip() if q else "", "options": opts, "days": d.group(1) if d else ""}


def specific_in(s: str) -> bool:
    """LP-03 (L3 R4): a number, a named person or company (a capitalised word after the first), a date or a quarter."""
    if re.search(r"\d", s or "") or MONTHS.search(s or ""):
        return True
    toks = re.findall(r"[A-Za-z][\w'’&.-]*", s or "")
    return any(t[0].isupper() for t in toks[1:])


# ---------- the checker ----------

def host_problems(text: str, s: dict, kind: str) -> list[str]:
    """LC-07 (owner rule D-25 via the profile): a post the host hosts or appears in (every HOST post) carries every host name
    keyword in ## Keywords, one full name in the post and every name hashtag in ## Hashtags (they do not count as topic tags)."""
    f = fields(text)
    if not (checker.host_appears(text) or f["Author"] == "host"):
        return []
    prof = profile.current()
    if not profile.hosts(prof):
        return []
    out = []
    kw = _norm(s.get("Keywords", ""))
    miss = [k for k in profile.host_keywords(prof) if _norm(k) not in kw]
    if miss:
        out.append(f"host name keywords missing in ## Keywords: {', '.join(miss)} (LC-07, profile hosts)")
    body = s.get("Post", "") + "\n" + s.get("Title", "")
    full = profile.host_full_names(prof)
    if full and not any(re.search(r"\b" + re.escape(n) + r"\b", body, re.I) for n in full):
        out.append(f"host name missing in the post: add '{full[0]}' once where natural (LC-07)")
    have = {h.lower() for h in hashtags(s.get("Hashtags", "") + " " + s.get("Post", ""))}
    miss_t = [t for t in profile.host_tags(prof) if t.lower() not in have]
    if miss_t:
        out.append(f"host name hashtags missing: {' '.join(miss_t)} (LC-07; they do not count in the 0-2 topic tags)")
    return out


def author_problems(f: dict) -> list[str]:
    from li import cadence
    a = f["Author"]
    if a not in AUTHORS:
        return ["missing 'Author: HOST|PAGE' line (LD-01: every LinkedIn item names its profile)"]
    if a == "host" and not cadence.host_on():
        return ["Author HOST but the profile has no host (hosts) and the lead profile is not host"]
    if a == "page" and not cadence.page_on():
        return ["Author PAGE but the profile has no company Page (platforms.linkedin.company_page)"]
    if f["Kind"] == "newsletter" and a != "host":
        return ["a newsletter is published from the host's profile (LD-07): Author HOST"]
    return []


def media_problems(f: dict) -> list[str]:
    p = []
    kind = f["Kind"]
    media = media_list(f)
    for n in media:
        if not (checker.safe_name(n) or checker.safe_design_ref(n)):
            p.append(f"media name '{n[:40]}' must be a plain file name or designs/<folder>/carousel.pdf")
    vids = [m for m in media if m.lower().endswith(VIDEO_EXT)]
    imgs = [m for m in media if m.lower().endswith(IMAGE_EXT)]
    docs = [m for m in media if m.lower().endswith(DOC_EXT)]
    if kind == "video" and (len(media) != 1 or len(vids) != 1):
        p.append("a video post is one MP4 in 'Media:' from INPUT/02_EDITED/linkedin, cut by the owner's model (LF-03, D-21)")
    if kind == "image" and (len(media) != 1 or len(imgs) != 1):
        p.append("an image post is one jpg/png/gif in 'Media:'")
    if kind == "multi_image" and not (2 <= len(imgs) == len(media) <= MULTI_MAX):
        p.append(f"a multi-image post is 2-{MULTI_MAX} images in 'Media:' (LF-04)")
    if kind == "document" and (len(media) != 1 or len(docs) != 1):
        p.append("a document carousel is one PDF in 'Media:' (designs/<folder>/carousel.pdf rendered by CUE, or a PDF in the edited inbox; LF-04)")
    if kind in ("text", "poll") and media:
        p.append(f"a {kind} post has 'Media: none'")
    if kind == "newsletter" and len(media) > 1:
        p.append("a newsletter has at most one cover image in 'Media:'")
    return p


def check(text: str, regulated: str | None = checker.ACTIVE) -> list[str]:
    if regulated == checker.ACTIVE:
        regulated = niche.active_id()
    f = fields(text)
    s = checker.sections(text)
    p: list[str] = []
    kind = f["Kind"]
    if kind not in KINDS:
        p.append(f"missing 'Kind: {'|'.join(KINDS)}' line in the header")
    p += author_problems(f)
    p += media_problems(f)
    if f["AI media"] not in ("yes", "no"):
        p.append("missing 'AI media: yes|no' line in the header (LC-05: synthetic media is disclosed)")
    if f["Publish at"]:
        from smm_core import publisher
        at = publisher.parse_at(f["Publish at"])
        if at is None:
            p.append(f"'Publish at: {f['Publish at'][:30]}' is not YYYY-MM-DD HH:MM")
        elif f["Author"] in AUTHORS and at.astimezone(profile.TZ).minute % 60 not in (45, 52):
            p.append("'Publish at' must be on the LinkedIn :45 lane, at the author's daily slot (LD-02: one author is never twice in 24 h)")

    need = ["Post", "Topic", "Specific", "Keywords", "Hashtags"]
    if f["Author"] == "host" and kind != "newsletter":
        need.append("Host line")
    if kind in ("document", "video", "newsletter"):
        need.append("Title")
    if kind in ("image", "multi_image"):
        need.append("Alt text")
    if kind == "poll":
        need.append("Poll")
    for name in need:
        if name not in s:
            p.append(f"missing section: ## {name}")

    body = s.get("Post", "")
    ls = lines(body)
    first = ls[0].strip() if ls else ""
    topic = " ".join(s.get("Topic", "").split())
    n = len(body.strip())
    if "Post" in s:
        if not first:
            p.append("## Post is empty")
        if n > MAX_CHARS:
            p.append(f"the post is {n} characters (LinkedIn's limit is {MAX_CHARS}, LF-02)")
        lo, hi = LENGTH.get(kind, (0, MAX_CHARS))
        if kind in LENGTH and not lo <= n <= hi:
            p.append(f"the post is {n} characters ({kind}: {lo}-{hi}, LP-04)")
    if first and kind != "newsletter":
        nw = len(re.findall(r"\S+", first))
        if nw > LINE1_WORDS:
            p.append(f"line 1 has {nw} words (max {LINE1_WORDS}: it decides the 'see more', LP-03)")
        if first.rstrip().endswith("?"):
            p.append("line 1 is a question: open on the claim (LP-03)")
        if emojis(first):
            p.append("an emoji in line 1 (LP-05)")
        if GREETING.search(first):
            p.append("line 1 opens with a greeting: open on the claim (LP-03)")
        head = body.strip()[:HOOK_CHARS]
        if not specific_in(head):
            p.append("the first 140 characters need one specific: a number, a named person or company, or a date (LP-03)")
        if topic and _norm(topic) not in _norm(head):
            p.append(f"the topic phrase '{topic[:40]}' must be in the first {HOOK_CHARS} characters (LP-03: the feed matches the opening)")
    if "Topic" in s and not topic:
        p.append("## Topic is empty (the lane keyword phrase the buyer knows, LI-04)")
    spec = s.get("Specific", "").strip()
    if "Specific" in s and not (re.search(r"\[\d{1,2}:\d{2}(:\d{2})?\]", spec) or re.search(r"\bsource\s*:", spec, re.I)):
        p.append("## Specific names its transcript time [HH:MM:SS] or 'Source: <file or URL>' (LC-12: no invented numbers)")
    if f["Author"] == "host" and "Host line" in s:
        hl = " ".join(s["Host line"].split())
        if len(re.findall(r"\w+", hl)) < 6:
            p.append("## Host line is the host's own point of view in his words (6+ words; LP-14: never generic AI text)")
        elif _norm(hl) not in _norm(body):
            p.append("the ## Host line must appear in the post (LP-14)")

    if emojis(body) > EMOJI_MAX:
        p.append(f"{emojis(body)} emojis (max {EMOJI_MAX}, LP-05)")
    if unicode_styled(body + s.get("Title", "")):
        p.append("Unicode bold or italic letters: plain text only (LP-05)")
    for para in re.split(r"\n\s*\n", body):
        if len(para.strip()) > PARA_FAIL:
            p.append(f"a paragraph of {len(para.strip())} characters: at most about 3 short lines (LP-05)")
            break
    low = body.lower()
    hit = [a for a in AI_PHRASES if a in low]
    if hit:
        p.append(f"stock AI phrasing: {', '.join(hit[:3])} (LP-14: LinkedIn demotes generic AI text)")
    if len(CONTRAST.findall(body)) > 1:
        p.append("more than one 'it's not X, it's Y' frame (LP-14)")
    if TRIPLE_NO.search(body):
        p.append("a 'No X. No Y. No Z.' fragment list (LP-14)")
    if body.count("—") > 1:
        p.append(f"{body.count('—')} em dashes (max 1, LP-14)")
    if body.count("?") > 1 and kind != "newsletter":
        p.append(f"{body.count('?')} questions: end with one specific question (LP-06)")
    m = BAIT.search(body + "\n" + s.get("First comment", ""))
    if m:
        p.append(f"engagement bait or banned CTA '{m.group(0).strip()}' (LC-06: no 'comment X to get', no 'DM me', no giveaways)")

    tags = {t.lower() for t in hashtags(s.get("Hashtags", "") + " " + body)}
    topic_tags = tags - name_tags()
    if len(topic_tags) > TOPIC_TAGS_MAX:
        p.append(f"{len(topic_tags)} topic hashtags (0-{TOPIC_TAGS_MAX}; the host's name tags do not count, LP-07)")
    early = hashtags("\n".join(ls[:-1]))
    if early and kind != "newsletter":
        p.append(f"hashtags inside the text ({early[0]}): only at the end, in ## Hashtags (LP-07)")

    if PERSON_MENTION.search(body):
        p.append("a person mention (urn:li:person): no API lookup for people; the owner tags people by hand after publish (LC-10)")
    orgs = ORG_MENTION.findall(body)
    if len(orgs) > MENTIONS_MAX:
        p.append(f"{len(orgs)} mentions (max {MENTIONS_MAX}, LP-08)")
    hdr = mentions_header(f)
    for name, urn in orgs:
        oid = urn.rsplit(":", 1)[-1]
        if hdr.get(name) != oid:
            p.append(f"mention @[{name}] is not in the 'Mentions:' header with the same id (exact, case-sensitive name, LF-08)")
    bad_at = BAD_AT.search(URL.sub(" ", ORG_MENTION.sub(" ", body)))
    if bad_at:
        p.append(f"'{bad_at.group(0)}': a mention is @[Exact Page name](urn:li:organization:<id>) (LF-08)")
    g = f["Guest"].strip()
    if hdr and not _none(g):
        if f["Guest consent"] != "yes":
            p.append("a Page mention in a guest post needs 'Guest consent: yes': the guest's permission first (LC-10, LQ-guest)")
    if f["Guest consent"] == "yes" and _none(g):
        p.append("'Guest consent: yes' without a 'Guest:' name")

    p += link_problems(f, s, kind)
    if kind == "poll":
        p += poll_problems(s)
    if kind in ("image", "multi_image") and "Alt text" in s and not s["Alt text"].strip():
        p.append("## Alt text is empty (1-2 sentences describing the image)")
    if kind in ("document", "video", "newsletter"):
        t = " ".join(s.get("Title", "").split())
        if not 1 <= len(t) <= TITLE_MAX:
            p.append(f"## Title is {len(t)} characters (1-{TITLE_MAX}; a document's title is what readers see, LP-09)")
    fc = s.get("First comment", "").strip()
    if fc:
        if len(fc) > FIRST_COMMENT_MAX:
            p.append(f"## First comment is {len(fc)} characters (max {FIRST_COMMENT_MAX})")
        if URL.search(fc):
            p.append("a link in the first comment: the episode link goes in the newsletter, Featured and the weekly Page post (LD-06)")
    p += host_problems(text, s, kind)

    if regulated:                                    # LC-08: the niche pack's phrases and hashtag families
        p += niche.phrase_problems(text, regulated, label="LC-08")
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for mt in (rx.finditer(text) if rx else ()):
            if mt.group(0).lower() not in allow:
                p.append(f"blocked hashtag family (LC-08): '{mt.group(0)}'")
    return p


def link_problems(f: dict, s: dict, kind: str) -> list[str]:
    p = []
    body = s.get("Post", "")
    link = "" if _none(f["Link"]) else f["Link"].strip()
    found = URL.findall(body)
    if kind == "newsletter":
        return p                                     # links inside a newsletter are not penalised (LF-06; LD-06)
    if link:
        ep = episode_link()
        if f["Author"] != "page":
            p.append("'Link:' only on a PAGE 'episode out' post (LD-06: host posts carry no link)")
        if not ep:
            p.append("'Link:' set but the profile has no episode link (episode_link.url): ask the owner through CUE")
        elif not link.rstrip("/").startswith(ep.rstrip("/")):
            p.append(f"'Link: {link[:40]}' is not the profile's episode link (LD-06)")
    stray = [u for u in found if not link or not u.rstrip(".,)").startswith(link.rstrip("/"))]
    if stray:
        p.append(f"a link in the post ({stray[0][:40]}): no link in the body (LD-06; about -19% reach in data, LF-12)")
    return p


def poll_problems(s: dict) -> list[str]:
    p = []
    ps = poll_spec(s)
    if not ps["question"] or len(ps["question"]) > POLL_Q:
        p.append(f"poll question is {len(ps['question'])} characters (1-{POLL_Q}, LF-05)")
    if not 2 <= len(ps["options"]) <= 4:
        p.append(f"{len(ps['options'])} poll options (2-4, LF-05)")
    for o in ps["options"]:
        if len(o) > POLL_OPT:
            p.append(f"poll option '{o[:20]}' is {len(o)} characters (max {POLL_OPT})")
    if ps["days"] not in POLL_DAYS:
        p.append("'Duration: 1|3|7|14' days (LF-05)")
    if SENSITIVE_POLL.search(ps["question"] + " " + " ".join(ps["options"])):
        p.append("a political, health or other sensitive poll question (LinkedIn's poll rules, LF-05)")
    return p


def warnings(text: str) -> list[str]:
    """Never blocks; shown to the reviewer and the owner."""
    f = fields(text)
    s = checker.sections(text)
    w = []
    body = s.get("Post", "")
    if f["Kind"] != "newsletter" and body and "?" not in body:
        w.append("no question at the end: one specific question invites real comments (LP-06)")
    for para in re.split(r"\n\s*\n", body):
        if 300 < len(para.strip()) <= PARA_FAIL:
            w.append("a long paragraph: aim for 1-3 short lines (LP-05)")
            break
    ok = ACRONYM_OK | niche.acronyms(niche.active_id())
    caps = [x for x in re.findall(r"\b[A-Z]{4,}\b", body) if x.upper() not in ok]
    if caps:
        w.append(f"ALL CAPS word '{caps[0]}' (LP-05)")
    if f["Kind"] == "video" and _none(f["Talent"]):
        w.append("a video with no 'Talent:' line: name who is on screen (guest + host, LC-11)")
    n_names = len(profile.host_tags(profile.current()))
    if n_names > 4:
        w.append(f"the profile has {n_names} host name tags: LinkedIn reads more than a few tags as spam; keep 2-3 (LP-07)")
    if not _none(f["Guest"]) and f["Guest consent"] == "yes":
        w.append("guest tags and Collaborative Post invites go by hand after publish (owner step, LF-07)")
    return w


# ---------- what the senders need ----------

def sender_fields(text: str) -> dict:
    """The senders' fields (the engine's publisher asks the post_check hook): commentary with the hashtags at the end,
    the author, the kind, title, alt text, poll, mentions, the first comment and the link (Page episode post only)."""
    s = checker.sections(text)
    f = fields(text)
    body = s.get("Post", "").strip()
    tags = " ".join(t for t in hashtags(s.get("Hashtags", "")) if t.lower() not in body.lower())
    if tags:
        body = (body + "\n\n" + tags).strip()
    link = "" if _none(f["Link"]) else f["Link"].strip()
    if link and f["Author"] == "page" and link not in body:
        body = (body + "\n\n" + link).strip()
    return {"author": f["Author"], "kind": f["Kind"], "description": body, "title": " ".join(s.get("Title", "").split())[:TITLE_MAX],
            "alt_text": " ".join(s.get("Alt text", "").split())[:4086], "poll": poll_spec(s) if f["Kind"] == "poll" else {},
            "mentions": mentions_header(f), "first_comment": s.get("First comment", "").strip(), "link": link,
            "made_with_ai": f["AI media"] == "yes", "media": media_list(f), "guest": "" if _none(f["Guest"]) else f["Guest"].strip(),
            "guest_consent": f["Guest consent"]}


def slot_group(text: str) -> str:
    """The publisher's per-day counter: the author ('host' | 'page'), or 'newsletter' (LD-02)."""
    f = fields(text)
    if f["Kind"] == "newsletter":
        return "newsletter"
    return f["Author"] if f["Author"] in AUTHORS else "host"


def route(text: str) -> str:
    """Which ONE sender sends this post (D-37; never two): 'postiz' (default), 'api' (the REST fallback) or 'hand' (the
    owner posts it himself; CUE lists it with the exact text and asks LQ-hand-...: posted|drop)."""
    f = fields(text)
    prof = profile.current()
    if f["Kind"] == "newsletter":
        return "hand"                                            # no newsletter API (LF-06)
    if f["Author"] == "page":
        ps = str(profile.get(prof, "platforms.linkedin.page_sender", "postiz") or "postiz").strip().lower()
        ps = ps if ps in ("postiz", "api", "hand") else "postiz"
        if f["Kind"] == "poll":
            return "api" if ps == "api" else "hand"              # Postiz has no polls (LF-05)
        return ps
    hs = str(profile.get(prof, "platforms.linkedin.sender", "postiz") or "postiz").strip().lower()
    hs = "api" if hs == "api" else "postiz"
    if f["Kind"] == "poll":
        polls = str(profile.get(prof, "platforms.linkedin.polls", "hand") or "hand").strip().lower()
        return "api" if polls == "api" or hs == "api" else "hand"
    return hs


def send_gate(li, text: str, sha: str, now=None) -> str:
    """'' when this exact version may go; else what it still waits for (D-37): the host's own yes for a HOST post when the
    host is not the owner (LD-03, LQ-host-<sha8>), a guest's recorded permission for a guest mention (LC-10, LQ-guest-...)."""
    from li import permissions
    f = fields(text)
    if f["Author"] == "host" and permissions.host_approves() == "host" and not permissions.host_yes(Path(li), sha, now):
        return f"the host's own yes for this HOST post (LQ-host-{sha[:8]}, LD-03)"
    g = f["Guest"].strip()
    if not _none(g) and f["Guest consent"] == "yes" and not permissions.guest_granted(Path(li), g):
        return f"the guest's permission to be tagged ({permissions.guest_qid(g)}, LC-10)"
    for name, oid in permissions.foreign_orgs(Path(li), text):     # read from the text itself, never the 'Guest:' line (V3 LI-M2)
        if not permissions.org_granted(Path(li), oid):
            return f"permission to mention the Page {name} ({permissions.org_qid(oid)}, LC-10)"
    return ""


def group_times(li_dir, day, group, times):
    from li import cadence
    return cadence.group_times(Path(li_dir), day, group, times)


def day_cap(li_dir, day, group: str | None = None) -> int | None:
    from li import cadence
    try:
        return cadence.day_cap(Path(li_dir), day, group)
    except Exception:                      # fail closed: no slot that day (never more than 1 per author)
        return 0


LIVE = (*modes.TAKEN, "dry-run")


def newsletter_given(li_dir, dry: bool = False) -> list:
    """Days (account time) of the newsletter editions given so far (queued, sent or posted by hand), oldest first."""
    li = Path(li_dir)
    last: dict[str, dict] = {}
    for n in list(LOGS) + (["published_dryrun.csv"] if dry else []):
        for r in fileio.read_rows(li / "board" / n):
            if r.get("sha256"):
                last[r["sha256"]] = dict(r, mode=modes.mode_of(r))
    out = set()
    for r in last.values():
        t = fileio.parse_time(r.get("scheduled_at", ""))
        rel = r.get("path") or r.get("file") or ""
        rel = "pack/" + rel.split("/pack/", 1)[1] if "/pack/" in rel else rel
        if not t or r.get("mode") not in LIVE:
            continue
        try:
            text = (li / rel.partition("#")[0]).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if slot_group(text) == "newsletter":
            out.add(t.astimezone(profile.TZ).date())
    return sorted(out)
LOGS = ("published.csv", "postiz_log.csv", "li_api_log.csv", "li_hand_log.csv")


def day_used(li_dir, day, group: str, post=None, except_sha: str = "", dry: bool = False, now=None) -> int:
    """Posts of this author (group) already given that day: queued, sent, held or posted by hand (the senders' logs,
    latest row per version), plus approved posts with their own 'Publish at' that day before this one (LD-02).
    The newsletter (round 6, B R5-M1): editions given in the same 2-week cycle or fewer than NL_GAP days away."""
    from smm_core import approval, publisher
    from li import cadence
    li = Path(li_dir)
    if group == "newsletter":
        def same(d) -> bool:
            return cadence.nl_cycle(li, d) == cadence.nl_cycle(li, day) or abs((d - day).days) < cadence.NL_GAP
    else:
        def same(d) -> bool:
            return d == day
    names = list(LOGS) + (["published_dryrun.csv"] if dry else [])
    last: dict[str, dict] = {}
    for n in names:
        for r in fileio.read_rows(li / "board" / n):
            r = dict(r, mode=modes.mode_of(r))
            k = r.get("sha256", "")
            if k:
                last[k] = r if k not in last or r.get("mode") != "dry-run" or last[k].get("mode") == "dry-run" else last[k]
    counted: set[str] = set()

    def grp(rel: str) -> str:
        try:
            return slot_group((li / rel).read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            return group                   # unknown file: counted against this author (fail closed)
    for sha, r in last.items():
        if sha == except_sha or r.get("mode") not in LIVE:
            continue
        t = fileio.parse_time(r.get("scheduled_at", ""))
        rel = r.get("path") or r.get("file") or ""
        if "/pack/" in rel:
            rel = "pack/" + rel.split("/pack/", 1)[1]
        if t and same(t.astimezone(profile.TZ).date()) and grp(rel) == group:
            counted.add(sha)
    me_at, me_rel = None, ""
    if post is not None:
        me_rel = Path(post).relative_to(li).as_posix() if str(post).startswith(str(li)) else str(post)
        me_at = publisher.parse_at(checker.field(Path(post).read_text(encoding="utf-8", errors="ignore"), "Publish at") or "")
    for row in approval.approved(li, "post", now or fileio.utcnow()):
        sha = row["sha256"]
        if sha in counted or sha == except_sha or (sha in last and last[sha].get("mode") not in LIVE):
            continue
        try:
            text = (li / row["path"]).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        at = publisher.parse_at(checker.field(text, "Publish at") or "")
        if not at or not same(at.astimezone(profile.TZ).date()) or slot_group(text) != group:
            continue
        if me_at is None or (at, row["path"]) < (me_at, me_rel):
            counted.add(sha)
    return len(counted)
