#!/usr/bin/env python3
"""script_check.py — IG-22 Script Writer checker (Master v1, owner clause C-54). Standard library only.

  python3 tools/script_check.py --file ../accounts/<a>/instagram/scripts/IG_reel_<date>_<slug>.md --account <a> --root .. [--json]
  (from 03_Instagram; from the repo root use --file accounts/... --root .)

The one checker for scripts (scripts/IG_reel_*.md, scripts/IG_carousel_*.md), in the ig-22 section 7 format. The post pack
(pack/<week>/post_<n>.md) is checked by src/smm/checker.py, which hands any scripts/*.md file to this tool.
Exit 1 when any FAIL; WARN lines never block. smm.runner runs it on every script the writer hands off (jobs.json "check")
and marks the job check_failed on FAIL. --root is the repo root (where accounts/ lives); SMM_ROOT is NOT read here.

Rule IDs: RR = 02_Common_Teams/knowledge/retention/RETENTION_RULES.md, HK = .../hooks/HOOK_BANK.md, F = rules/PLATFORM_FACTS.md,
C = rules/CONSTITUTION.md, PLAYBOOK §n = rules/PLAYBOOK.md section n.
Reel checks: header fields (Job, End type ...); 3 hook options with 3 different archetypes; Hook source is an HK-ID or "own";
a HOOK beat that ends by 3 s with <= 12 spoken words, no greeting/intro opener, on-screen text, the main keyword on screen or
spoken, no consumer-gambling words and a B2B topic word in the spoken line (RR-06); guest name + credential on screen by 0:05
for guest clips (RR-28); on-screen text on every beat (<= 7 words); the main PAYOFF starts after 30% of the length and before
the last 2 s (RR-68); length (default 30-60 s, target 45-60 s; RR-87, PLAYBOOK §5); speaking speed; exactly one of a loop
line or one ask (RR-72); no "link in bio" (RR-75); a send reason; compliance (compliance_check.py rules).
Carousel checks: header fields; 3 slide-1 hook options; 7-10 slides (5-12 warn, >20 fail); slide 1 <= 8 words; one idea per
slide (<= 35 words warn); last slide asks for a save or send; one CTA; a send reason; compliance.
"""
import argparse, json, re, sys
from pathlib import Path

ARCHETYPES = {"CONTRARIAN", "NUMBER", "MISTAKE", "QUESTION", "INSIDER", "PREDICTION", "MYTH", "CALLOUT", "STORY", "PROOF"}
GREETINGS = re.compile(r"^\s*(hi|hello|hey|namaste|namaskar|welcome|good (morning|evening)|aaj (hum|ke)|in this (video|episode)|"
                       r"so,? today|dosto|guys|is video|is episode|my name is|before we (start|begin)|quick intro)\b", re.I)
# Archetype -> HOOK_BANK IDs (same table as 02_Common_Teams/knowledge/hooks/HOOK_BANK.md "Archetypes")
ARCHETYPE_HK = {
    "MISTAKE": [1, 2, 11, 30], "NUMBER": [4, 20, 25, 47], "CONTRARIAN": [5, 23, 27, 31, 32, 34, 43],
    "QUESTION": [7, 8, 13, 18, 28, 46, 50], "INSIDER": [6, 10, 17, 19, 24, 26, 37], "PREDICTION": [3, 16, 29],
    "MYTH": [14, 41, 42], "CALLOUT": [15, 33, 39, 40], "STORY": [9, 35, 36, 38, 44, 45, 49], "PROOF": [12, 21, 22, 48],
}
# Hook word rules come from the account's niche pack (D-27): hooks.consumer_words_regex (FAIL: consumer words in a
# hook) and hooks.topic_words_regex (WARN: the first spoken line and the first 5 s name the topic). Default pack: none.


def _hook_rx(pid, key):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _common  # noqa: F401  (engine on the path)
    from smm_core import niche as _niche
    rx = (_niche.pack(pid).get("hooks") or {}).get(key) if pid else ""
    return re.compile(rx, re.I) if rx else None


VAGUE_CURIOSITY = re.compile(r"(you won'?t believe|craziest thing|this insane|what happened next|wait for it|watch till the end)", re.I)
WEAK_END = re.compile(r"(thanks for watching|that'?s (it|all)( for (today|now))?|to recap|in conclusion|hope (this|you) (helped|enjoyed)|see you next)", re.I)
AI_SLOP = [
    (re.compile(r"\b(it'?s|this is) not (just )?(about )?[^.,;]{1,40}[,;—-]+ (it'?s|this is)\b", re.I), "fake contrast 'it's not X, it's Y'"),
    (re.compile(r"\b(here'?s the thing|let'?s dive in|in today'?s fast-paced|game[- ]changer|unlock (the|your)|delve)\b", re.I), "stock AI phrase"),
    (re.compile(r"\b(the result|the answer|the catch|the twist)\?\s", re.I), "asks and answers its own question"),
]
HEADER = ["Job", "Hook", "Hook source", "Main keyword", "Audio", "Format", "Length target", "Language"]
LANES = ("payments", "licensing", "markets", "operators")
# m:ss-m:ss; hyphen or en dash, spaces allowed, optional trailing " s" (0:00-0:03, 0:00 – 0:03 s, 00:00-00:03)
TIME = re.compile(r"^\s*(\d+):(\d{2})\s*[-–—]\s*(\d+):(\d{2})\s*(?:s|sec)?\s*$", re.I)
LINK_IN_BIO = re.compile(r"link\s+in\s+(the\s+)?bio", re.I)
NONE = re.compile(r"^\s*(none|no|-|—|n/?a)\b", re.I)


def words(s):
    return len([w for w in re.split(r"\s+", re.sub(r"[\"“”'‘’(){}\[\]]", " ", s or "").strip()) if w])


def field(text, name):
    m = re.search(rf"^\s*{re.escape(name)}\s*:\s*(.+?)\s*$", text, re.M | re.I)
    return m.group(1).strip() if m else ""


def table(text, heading):
    """Rows (list of cell lists, header row removed) of the first markdown table under '## <heading>'."""
    m = re.search(rf"^##\s*{re.escape(heading)}\b.*?$(.*?)(?=^##\s|\Z)", text, re.M | re.S | re.I)
    if not m:
        return None
    rows = []
    for line in m.group(1).splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def is_set(value):
    return bool(value) and not NONE.match(value)


def check(text, account="", root=".", niche=""):
    fails, warns = [], []
    F = lambda m: fails.append(m)
    W = lambda m: warns.append(m)
    for h in HEADER:
        if not field(text, h):
            F(f"header line '{h}:' missing (ig-22 section 7 template)")
    fmt = field(text, "Format").lower()
    kw = field(text, "Main keyword").lower()
    target = re.search(r"\d+", field(text, "Length target") or "")
    target = int(target.group()) if target else 0
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _common  # noqa: F401
    from smm_core import niche as _niche, profile as _profile
    if account:
        _profile.activate(Path(root) / "accounts" / account)
    pid = (niche or "").lower() or _niche.active_id()
    CONSUMER_HOOK, TOPIC_WORDS = _hook_rx(pid, "consumer_words_regex"), _hook_rx(pid, "topic_words_regex")

    job = field(text, "Job").lower()
    if job and not re.match(r"(reach|convert)\b", job):
        F(f"'Job: {job}' must be reach or convert (RR-04, DIAGNOSIS A3)")
    lane = field(text, "Lane").lower()
    if not lane:
        W("'Lane:' missing: payments, licensing, markets or operators (RR-12)")
    elif not lane.startswith(LANES):
        W(f"'Lane: {lane}' is not one of {', '.join(LANES)} (RR-12)")
    src = field(text, "Hook source")
    if src and not re.search(r"\bHK-\d{2}\b|\bown\b", src, re.I):
        W("'Hook source:' names no HOOK_BANK ID (HK-01 to HK-50) and does not say 'own' (HOOK_BANK archetype table)")
    score = re.search(r"(\d+)\s*/\s*20", field(text, "Self-score"))
    if not score:
        W("'Self-score: x/20' missing (ig-22 section 8)")
    elif int(score.group(1)) < 16:
        W(f"self-score {score.group(1)}/20: under 16 means rewrite once before hand-off (ig-22 section 8)")

    # hook options (both formats)
    opts = table(text, "Hook options")
    if opts is None:
        F("section '## Hook options' missing")
    else:
        arch = [r[1].upper().strip() for r in opts if len(r) > 1 and r[1]]
        if len(opts) < 3:
            F(f"{len(opts)} hook option(s); need 3 (PLAYBOOK §3)")
        bad = [a for a in arch if a not in ARCHETYPES]
        if bad:
            F(f"unknown hook archetype(s) {bad}; use one of {sorted(ARCHETYPES)} (HOOK_BANK maps each HK-ID to one of these)")
        if len(set(arch)) < min(3, len(arch)):
            F("hook options must use 3 different archetypes, so a test can tell which kind works")
    if not re.search(r"^\s*Chosen\s*:", text, re.M | re.I):
        F("'Chosen: <option> — why' line missing under Hook options")

    audio = field(text, "Audio").lower()
    if re.search(r"trend|chart|bollywood|hit song|viral song", audio) and "sound collection" not in audio:
        F("audio: business accounts use the podcast's own audio or Meta Sound Collection, never trending chart songs (F18, C6)")
    send = field(text, "Send reason")
    if len(send) < 15:
        F("'Send reason:' missing or too thin: say who would send this to whom, and why (F1, PLAYBOOK §2)")
    if LINK_IN_BIO.search(text):
        F("'link in bio' is a generic ask: name the episode instead (\"Full talk: EP05, on our profile\"); no links in captions or comments, the bio link points to the latest episode (RR-75, F25)")

    loop, cta = field(text, "Loop"), field(text, "CTA")
    end_type = field(text, "End type").lower()

    if fmt.startswith("reel"):
        rows = table(text, "Timed script")
        if not rows:
            F("section '## Timed script' with a table is missing")
            rows = []
        beats = []
        for r in rows:
            if len(r) < 4:
                continue
            m = TIME.match(r[0])
            if not m:
                F(f"bad time '{r[0]}' (use m:ss-m:ss, e.g. 0:00-0:03; an en dash and a trailing ' s' are fine)")
                continue
            a = int(m.group(1)) * 60 + int(m.group(2)); b = int(m.group(3)) * 60 + int(m.group(4))
            if b <= a:
                F(f"time range {r[0]} ends before it starts")
            beats.append(dict(a=a, b=b, beat=r[1].upper().strip(), say=r[2], screen=r[3], rest=" ".join(r[4:])))
        if beats:
            beats.sort(key=lambda x: x["a"])
            length = max(x["b"] for x in beats)
            h = beats[0]
            if h["beat"] != "HOOK" or h["a"] != 0:
                F("the first beat must be HOOK starting at 0:00")
            if h["b"] > 3:
                F(f"hook runs to {h['b']} s; it must land by 3 s (skip rate is decided there)")
            if words(h["say"]) > 12:
                F(f"hook has {words(h['say'])} spoken words; max 12")
            elif words(h["say"]) > 8:
                W(f"hook has {words(h['say'])} spoken words; aim for 5-8 (PLAYBOOK §3)")
            if GREETINGS.search(h["say"]) or GREETINGS.search(h["screen"]):
                F("hook opens with a greeting/intro; start on the boldest line (cold open)")
            if not h["screen"] or h["screen"] in ("-", "—"):
                F("hook has no on-screen text (most people watch muted)")
            hook_text = h["say"] + " " + h["screen"]
            if CONSUMER_HOOK and CONSUMER_HOOK.search(hook_text):
                rule = (_niche.pack(pid).get("hooks") or {}).get("consumer_rule") or f"hook uses the {pid} pack's consumer words; open with topic words instead"
                F(f"{rule} ('{CONSUMER_HOOK.search(hook_text).group(0)}', RR-06, PLAYBOOK §14)")
            if TOPIC_WORDS and h["say"].strip() and not TOPIC_WORDS.search(h["say"]):
                W(f"spoken line 1 has no topic word of the {pid} pack: say the topic plainly in the first spoken line (RR-06)")
            first5 = " ".join(x["say"] + " " + x["screen"] for x in beats if x["a"] < 5)
            if TOPIC_WORDS and not TOPIC_WORDS.search(first5):
                W(f"no topic word of the {pid} pack in the first 5 s: the platform may show it to the wrong audience (RR-06, PLAYBOOK §14)")
            if VAGUE_CURIOSITY.search(hook_text):
                F("hook is curiosity without context ('you won't believe...'): name the topic for a stranger first (PLAYBOOK §3, HOOK_BANK backfire list)")
            if re.search(r"\bbecause\b|\bkyunki\b", h["say"], re.I):
                W("hook says 'because': it may give the answer away before the payoff")
            if kw and kw not in (h["screen"] + " " + h["say"]).lower():
                F(f"main keyword '{kw}' is not on screen or spoken in the hook (search, F23)")
            guest = field(text, "Guest")
            if is_set(guest):
                name = re.split(r"[,(|]", guest)[0].strip().lower()
                early = " ".join(x["say"] + " " + x["screen"] + " " + x["rest"] for x in beats if x["a"] < 5).lower()
                if not name or name not in early:
                    W("guest clip: put the guest's name and one credential on screen by 0:05 (a lower third in a beat row that starts before 0:05) (RR-28, DIAGNOSIS A14)")
            for x in beats:
                if not x["screen"] or x["screen"] in ("-", "—"):
                    F(f"beat {x['beat']} at {x['a']} s has no on-screen text")
                elif words(x["screen"]) > 7:
                    F(f"on-screen text at {x['a']} s has {words(x['screen'])} words; max 7")
            for x in beats:
                if x["b"] - x["a"] > 8 and x["beat"] not in ("PAYOFF",):
                    W(f"beat {x['beat']} at {x['a']} s runs {x['b'] - x['a']} s with one line: add a new point, question or visual change (mid-video drop)")
            last = beats[-1]
            if WEAK_END.search(last["say"] + " " + last["screen"]):
                F("ending sounds like a sign-off ('thanks for watching', 'to recap'): viewers leave there; end on the payoff or a loop line (RR-71)")
            pay = [x for x in beats if x["beat"] == "PAYOFF"]
            if len(pay) > 1 and length <= 60:
                W(f"{len(pay)} PAYOFF beats in a {length} s reel: one payoff per short holds better; list points go in VALUE beats (PLAYBOOK §4)")
            if not pay:
                F("no PAYOFF beat: the promise of the hook must be paid")
            else:
                main_pay = pay[-1]  # the main payoff is the last PAYOFF beat; list content pays progressively in VALUE beats
                if main_pay["a"] < 0.3 * length:
                    F(f"main payoff starts at {main_pay['a']} s = {main_pay['a'] / length:.0%} of {length} s; it must start after 30% (a reveal before 30% is a BAD flag, RR-68)")
                elif main_pay["a"] > length - 2:
                    F(f"main payoff starts at {main_pay['a']} s of {length} s; it must start before the last 2 s so it can land (RR-68)")
            if length > 180:
                F(f"reel is {length} s; over 180 s is not recommended to new viewers (F14, PLAYBOOK §5)")
            if target and abs(length - target) > max(5, 0.2 * target):
                W(f"length {length} s vs target {target} s")
            if length > 90:
                W(f"{length} s: 90-180 s only as a test once retention passes; default 30-60 s, target 45-60 s (RR-87, PLAYBOOK §5)")
            elif length > 60:
                W(f"{length} s: 60-90 s only for a strong story; default 30-60 s, target 45-60 s (RR-87, PLAYBOOK §5)")
            elif length < 30:
                W(f"{length} s: under the 30-60 s default (target 45-60 s); fine only if the point is complete (RR-87, PLAYBOOK §5)")
            spoken = sum(words(x["say"]) for x in beats)
            wps = spoken / length if length else 0
            if wps > 3.6:
                F(f"{spoken} words in {length} s = {wps:.1f} words/s; too dense to follow (max ~3.5)")
            elif wps and wps < 1.2:
                W(f"{wps:.1f} words/s is slow; check for dead air")
            if length > 20 and not re.search(r"^\s*Re-hooks? at\s*:\s*\S", text, re.M | re.I) and not any(x["beat"] == "REHOOK" for x in beats):
                W("no re-hook planned (a change every 7-10 s keeps people watching)")
            for i in range(1, len(beats)):
                if beats[i]["a"] != beats[i - 1]["b"]:
                    W(f"gap/overlap between {beats[i-1]['b']} s and {beats[i]['a']} s")
            if not field(text, "Last line"):
                W("'Last line:' missing: write the final line, target emotion and loop seam first (RR-73)")
        # ending: exactly one of a loop line or one ask (RR-72)
        has_loop, has_ask = is_set(loop), is_set(cta)
        if end_type not in ("loop", "ask"):
            F("'End type: loop|ask' line missing or wrong (RR-72: a reel ends on a loop line or one specific ask)")
        if has_loop and has_ask:
            F("ending has both a 'Loop:' and a 'CTA:' ask; pick one: never both, never neither (RR-72, DIAGNOSIS A38)")
        elif not has_loop and not has_ask:
            F("ending has neither a 'Loop:' line nor a 'CTA:' ask; pick one: never both, never neither (RR-72, DIAGNOSIS A38)")
        elif end_type == "loop" and not has_loop:
            F("'End type: loop' but no 'Loop:' line saying how the last line runs into the first (RR-72, RR-73)")
        elif end_type == "ask" and not has_ask:
            F("'End type: ask' but no 'CTA:' line with the one ask (RR-72, RR-75)")
        cin, cout = field(text, "Clip in"), field(text, "Clip out")
        if field(text, "Source") and not (cin and cout):
            W("clip reel from a source: add 'Clip in:' and 'Clip out:' timestamps for the editor")
    elif fmt.startswith("carousel"):
        rows = table(text, "Slides") or []
        n = len(rows)
        if n == 0:
            F("section '## Slides' with a table is missing")
        else:
            if n > 20 or n < 3:
                F(f"{n} slides; Instagram allows up to 20 and fewer than 3 is not a carousel")
            elif not 7 <= n <= 10:
                (W if 5 <= n <= 12 else F)(f"{n} slides; our default is 7-10")
            if words(rows[0][1] if len(rows[0]) > 1 else "") > 8:
                F(f"slide 1 has {words(rows[0][1])} words; max 8 (it is the cover/hook)")
            for i, r in enumerate(rows, 1):
                if len(r) > 1 and words(r[1]) > 35:
                    W(f"slide {i} has {words(r[1])} words; one idea per slide")
            last = rows[-1][1].lower() if len(rows[-1]) > 1 else ""
            if not re.search(r"save|send|share|bookmark", last):
                F("last slide must ask for a save or a send (saves are the carousel's main number)")
        if not is_set(cta):
            F("'CTA:' line missing: a carousel ends on one ask (save or send) (RR-75, PLAYBOOK §5)")
    else:
        F("'Format:' must be reel or carousel")

    for rx, name in AI_SLOP:
        if rx.search(text):
            W(f"reads like AI writing: {name} (RR-107); rewrite in the guest's or owner's own words")
    if text.count("—") > 6:
        W("many dashes: reads like AI writing (RR-107)")

    if is_set(cta):
        c = cta.lower()
        if "," in c or " and " in c:
            F("one CTA only; two asks halve both (RR-75)")
        elif c.startswith("comment") and "approved" not in c:
            W("comment-keyword CTA only on posts approved for keyword-DM (PLAYBOOK §11: not on every post)")

    # compliance rules shared with the post gate
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import compliance_check as cc
        rules = cc.load_rules(root, account)
        niches = cc.niches_for(root, account, niche)
        cf, cw, _ = cc.check(text, rules, niches)
        # the 18+ / industry-talk disclaimer lives in the caption (IG-26), so for a script it is a note, not a block
        fails += [f"compliance: {x}" for x in cf if "disclaimer" not in x.lower()]
        warns += [f"compliance (for IG-26 caption): {x}" for x in cf if "disclaimer" in x.lower()]
        warns += [f"compliance: {x}" for x in cw]
    except Exception as e:  # never silently skip: report
        W(f"compliance check not run: {e}")
    # PLAYBOOK §6a (D-25, the host names from the profile): the host's name travels with every video they are in (WARN)
    from smm import checker as _ck
    prof = _profile.current()
    full = _profile.host_full_names(prof)
    hay = field(text, "Name keywords") + " " + field(text, "Main keyword")
    if full and _ck.host_appears(text) and not any(re.search(r"\b" + re.escape(n) + r"\b", hay, re.I) for n in full):
        W(f"'Name keywords: {', '.join(_profile.host_keywords(prof))}' missing (the host is in this video: caption, description "
          f"and tags carry the host's name, {' '.join(_profile.host_tags(prof))}; PLAYBOOK §6a)")
    return fails, warns


# ---------- recording briefs (B10 of the final test): one per reel that needs new footage, matching its script ----------

QUOTE = re.compile(r"[\"“”'‘’]")
BRIEF_FIELDS = ["For", "Say first (exactly)", "First frame", "Language", "For post", "Length", "Upload to"]


def slug_of(path):
    """IG_reel_<date>_<slug>.md -> <slug> (IG_reel_<date>_1.md -> '1')."""
    m = re.match(r"IG_(?:reel|carousel|record)_\d{4}-\d{2}-\d{2}_(.+)\.md$", Path(path).name)
    return m.group(1) if m else Path(path).stem


def date_of(path):
    m = re.match(r"IG_(?:reel|carousel|record)_(\d{4}-\d{2}-\d{2})_", Path(path).name)
    return m.group(1) if m else ""


def _norm(s):
    return re.sub(r"\s+", " ", QUOTE.sub("", s or "")).strip().rstrip(".!?").lower()


def chosen_hook(text):
    """(spoken line, other spoken lines) of the chosen hook option."""
    opts = table(text, "Hook options") or []
    m = re.search(r"^\s*Chosen\s*:\s*([A-Z0-9]+)", text, re.M | re.I)
    pick = (m.group(1).upper() if m else "A")
    chosen, rest = "", []
    for r in opts:
        if len(r) <= 2:
            continue
        if r[0].strip().upper() == pick:
            chosen = r[2]
        else:
            rest.append(r[2])
    return chosen, rest


def needs_brief(text):
    """A reel needs a recording brief when it needs new footage: 'Recording: new' (or 'host'/'guest'), or a planned
    topic with no transcript yet. A clip cut from an episode already recorded needs none."""
    rec = field(text, "Recording").lower()
    if rec:
        return not NONE.match(rec)
    return bool(re.search(r"planned topic|new footage|to record", field(text, "Source"), re.I))


def brief_fields(text):
    out = {}
    for name in BRIEF_FIELDS + ["Also record (test hooks)", "Ask the guest", "To confirm on recording", "Do", "Don't", "B-roll", "Then say", "On screen (clip model adds)"]:
        v = field(text, name)
        if v:
            out[name] = v
    return out


def check_brief(script_text, brief_text, slug):
    """FAIL lines when the brief does not match its script (talent, first spoken line, length, file naming)."""
    fails = []
    b = brief_fields(brief_text)
    for f in BRIEF_FIELDS:
        if f not in b:
            fails.append(f"brief: '{f}:' line missing (ig-22 section 7 brief template)")
    if not re.match(r"^#\s*Recording brief\s*[—-]\s*" + re.escape(slug) + r"\b", brief_text.strip(), re.I):
        fails.append(f"brief: title must be '# Recording brief — {slug} — record by <date>'")
    lang = b.get("Language", "")
    if lang and not lang.lower().startswith("english"):
        fails.append("brief: Language must be English (C18); CUE explains in Hinglish but the lines are said as written")
    who = b.get("For", "").lower()
    guest = is_set(field(script_text, "Guest"))
    talent = field(script_text, "Talent").lower()
    if who.startswith("guest") and not guest:
        fails.append("brief: For says guest interview but the script has no 'Guest:'")
    if talent and not who.startswith(talent.split()[0].split("+")[0]):
        fails.append(f"brief: For '{b.get('For', '')}' does not match the script's 'Talent: {talent}'")
    say = b.get("Say first (exactly)", "")
    hook, others = chosen_hook(script_text)
    if who.startswith(("host", "owner")):
        if hook and _norm(say) != _norm(hook):
            fails.append(f"brief: 'Say first' is not the script's chosen hook ({hook[:60]})")
    elif say and not re.match(r"^\W*none", say, re.I):
        fails.append("brief: a guest brief never scripts the guest's words (Say first: none, the guest speaks in their own words)")
    m1 = re.search(r"\d+", b.get("Length", ""))
    m2 = re.search(r"\d+", field(script_text, "Length target") or "")
    if m1 and m2 and abs(int(m1.group()) - int(m2.group())) > 5:
        fails.append(f"brief: Length {m1.group()} s differs from the script's Length target {m2.group()} s")
    up = b.get("Upload to", "")
    if up and not re.search(re.escape(slug) + r"_hook[A-C]_take\d+\.mp4", up):
        fails.append(f"brief: Upload to must name the takes '{slug}_hookA_take1.mp4' (one name per hook and take)")
    return fails


def brief_for(script_path):
    p = Path(script_path)
    return p.with_name(f"IG_record_{date_of(p)}_{slug_of(p)}.md")


def write_brief_for(script_path, brief_path, date, post_slot=""):
    """A brief that matches its script (dry-run fixtures and a template for the writer)."""
    text = Path(script_path).read_text(encoding="utf-8")
    slug = slug_of(brief_path)
    hook, others = chosen_hook(text)
    guest = is_set(field(text, "Guest"))
    length = re.search(r"\d+", field(text, "Length target") or "45")
    who = "host/owner to camera"
    from smm_core import profile as _profile
    lang = _profile.current().get("language") or "English"
    lines = [f"# Recording brief — {slug} — record by {date} 20:00 {_profile.tz_label()}",
             f"For: {who}",
             f"Language: {lang} (say the lines exactly as written)",
             f"For post: {post_slot or date + ' (slot from the weekly plan)'}",
             f'Say first (exactly): "{QUOTE.sub("", hook).strip()}"',
             "Also record (test hooks): " + " | ".join(f'"{QUOTE.sub("", o).strip()}"' for o in others[:2]),
             "First frame: close-up, you mid-sentence, no logo",
             f"On screen (clip model adds): {field(text, 'Hook')[:60]}",
             "Then say: the lock-in lines of the timed script, in order",
             "To confirm on recording: none" if not guest else "Ask the guest: the question of the clip moment -> aim: the payoff line",
             "B-roll: proof shots named in the script (no client data)",
             f"Length: {length.group() if length else 45} s | Takes: 2 of each hook, 1 of the rest",
             "Do: look at the lens; start mid-energy; one idea",
             "Don't: greet, introduce yourself, read from the phone",
             f"Upload to: INPUT/01_VIDEO as {slug}_hookA_take1.mp4, {slug}_hookB_take1.mp4, {slug}_hookC_take1.mp4"]
    Path(brief_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return brief_path


def check_file(path, account="", root=".", niche=""):
    """check() plus the script's recording brief (next to it) when the reel needs new footage."""
    text = Path(path).read_text(encoding="utf-8")
    fails, warns = check(text, account, root, niche)
    if field(text, "Format").lower().startswith("reel") and needs_brief(text):
        b = brief_for(path)
        if not b.exists():
            fails.append(f"brief: {b.name} missing: every reel that needs new footage gets its own recording brief")
        else:
            fails += check_brief(text, b.read_text(encoding="utf-8"), slug_of(path))
    return fails, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default=".", help="repo root that holds accounts/ (SMM_ROOT is not read; pass --root)")
    ap.add_argument("--json", action="store_true"); ap.add_argument("--niche", default="", help="force a niche pack id (02_Common_Teams/niche_packs)")
    a = ap.parse_args()
    fails, warns = check_file(a.file, a.account, a.root, a.niche)
    if a.json:
        print(json.dumps(dict(ok=not fails, fails=fails, warns=warns), indent=1))
    else:
        for f in fails: print("FAIL", f)
        for w in warns: print("WARN", w)
        print("SCRIPT CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
