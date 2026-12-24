#!/usr/bin/env python3
"""script_check.py — IG-22 Script Writer checker (Master v1, owner clause C-54). Standard library only.

  python3 03_Instagram/tools/script_check.py --file accounts/<a>/instagram/scripts/IG_reel_<date>_<slug>.md [--account <a>] [--json]

Checks a reel or carousel script against the IG-22 playbook. Exit 1 when any FAIL; WARN lines never block.
smm.runner runs it on every script the writer hands off (jobs.json "check") and marks the job check_failed on FAIL.

Reel checks: header fields; 3 hook options with 3 different archetypes; a HOOK beat that ends by 3 s with <= 12 spoken words,
no greeting/intro opener, on-screen text, and the main keyword on screen or spoken in the hook; on-screen text on every
beat (<= 7 words); a PAYOFF beat that starts before 70% of the length; length <= 180 s and near the target; speaking speed;
one CTA; a send reason; compliance (compliance_check.py rules).
Carousel checks: header fields; 3 slide-1 hook options; 7-10 slides (5-12 warn, >20 fail); slide 1 <= 8 words; one idea per
slide (<= 35 words warn); last slide asks for a save or send; a send reason; compliance.
"""
import argparse, json, re, sys
from pathlib import Path

ARCHETYPES = {"CONTRARIAN", "NUMBER", "MISTAKE", "QUESTION", "INSIDER", "PREDICTION", "MYTH", "CALLOUT", "STORY", "PROOF"}
GREETINGS = re.compile(r"^\s*(hi|hello|hey|namaste|namaskar|welcome|good (morning|evening)|aaj (hum|ke)|in this (video|episode)|"
                       r"so,? today|dosto|guys|is video|is episode|my name is|before we (start|begin)|quick intro)\b", re.I)
# Round 3 research (02_Common_Teams/knowledge/retention/RETENTION_RULES.md)
CONSUMER_HOOK = re.compile(r"\b(bet|bets|betting|jackpot|odds|casino bonus|free spins?|slots?|win big|payout)\b", re.I)
B2B_WORDS = re.compile(r"\b(operator|operators|payment|payments|gateway|psp|licen[cs]e|licensing|regulat\w*|compliance|kyc|aml|"
                       r"affiliate|platform|b2b|market|markets|supplier|igaming|acquisition|chargeback|bank|banks)\b", re.I)
VAGUE_CURIOSITY = re.compile(r"(you won'?t believe|craziest thing|this insane|what happened next|wait for it|watch till the end)", re.I)
WEAK_END = re.compile(r"(thanks for watching|that'?s (it|all)( for (today|now))?|to recap|in conclusion|hope (this|you) (helped|enjoyed)|see you next)", re.I)
AI_SLOP = [
    (re.compile(r"\b(it'?s|this is) not (just )?(about )?[^.,;]{1,40}[,;—-]+ (it'?s|this is)\b", re.I), "fake contrast 'it's not X, it's Y'"),
    (re.compile(r"\b(here'?s the thing|let'?s dive in|in today'?s fast-paced|game[- ]changer|unlock (the|your)|delve)\b", re.I), "stock AI phrase"),
    (re.compile(r"\b(the result|the answer|the catch|the twist)\?\s", re.I), "asks and answers its own question"),
]
HEADER = ["Hook", "Hook source", "Main keyword", "Audio", "Format", "Length target", "Language"]
TIME = re.compile(r"^\s*(\d+):(\d{2})\s*[-–]\s*(\d+):(\d{2})\s*$")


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


def check(text, account="", root=".", niche=""):
    fails, warns = [], []
    F = lambda m: fails.append(m)
    W = lambda m: warns.append(m)
    for h in HEADER:
        if not field(text, h):
            F(f"header line '{h}:' missing (IG-22 skill template)")
    fmt = field(text, "Format").lower()
    kw = field(text, "Main keyword").lower()
    target = re.search(r"\d+", field(text, "Length target") or "")
    target = int(target.group()) if target else 0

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
            F(f"unknown hook archetype(s) {bad}; use one of {sorted(ARCHETYPES)}")
        if len(set(arch)) < min(3, len(arch)):
            F("hook options must use 3 different archetypes, so a test can tell which kind works")
    if not re.search(r"^\s*Chosen\s*:", text, re.M | re.I):
        F("'Chosen: <option> — why' line missing under Hook options")

    audio = field(text, "Audio").lower()
    if re.search(r"trend|chart|bollywood|hit song|viral song", audio) and "sound collection" not in audio:
        F("audio: business accounts use the podcast's own audio or Meta Sound Collection, never trending chart songs (F18, R79)")
    send = field(text, "Send reason")
    if len(send) < 15:
        F("'Send reason:' missing or too thin: say who would send this to whom, and why (F1, R77)")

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
                F(f"bad time '{r[0]}' (use m:ss-m:ss)")
                continue
            a = int(m.group(1)) * 60 + int(m.group(2)); b = int(m.group(3)) * 60 + int(m.group(4))
            if b <= a:
                F(f"time range {r[0]} ends before it starts")
            beats.append(dict(a=a, b=b, beat=r[1].upper(), say=r[2], screen=r[3]))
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
            if GREETINGS.search(h["say"]) or GREETINGS.search(h["screen"]):
                F("hook opens with a greeting/intro; start on the boldest line (cold open)")
            if not h["screen"] or h["screen"] in ("-", "—"):
                F("hook has no on-screen text (most people watch muted)")
            hook_text = h["say"] + " " + h["screen"]
            if CONSUMER_HOOK.search(hook_text):
                F("hook uses consumer-gambling words (bet/jackpot/odds/slots); open with B2B words instead (IG-D, PLAYBOOK §14)")
            first5 = " ".join(x["say"] + " " + x["screen"] for x in beats if x["a"] < 5)
            if (niche or "").lower() in ("", "igaming") and not B2B_WORDS.search(first5):
                W("no B2B word (operator, payments, licensing, regulator...) in the first 5 s: Instagram may show it to gamblers, not industry people (IG-D)")
            if VAGUE_CURIOSITY.search(hook_text):
                F("hook is curiosity without context ('you won't believe...'): name the topic for a stranger first (RETENTION_RULES opening)")
            if re.search(r"\bbecause\b|\bkyunki\b", h["say"], re.I):
                W("hook says 'because': it may give the answer away before the payoff")
            if kw and kw not in (h["screen"] + " " + h["say"]).lower():
                F(f"main keyword '{kw}' is not on screen or spoken in the hook (search, F23)")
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
                F("ending sounds like a sign-off ('thanks for watching', 'to recap'): viewers leave there; end on the payoff or a loop line")
            pay = [x for x in beats if x["beat"] == "PAYOFF"]
            if len(pay) > 1 and length <= 60:
                W(f"{len(pay)} PAYOFF beats in a {length} s reel: one payoff per short holds better; viewers leave after the first")
            if not pay:
                F("no PAYOFF beat: the promise of the hook must be paid")
            elif pay[0]["a"] > 0.7 * length:
                F(f"payoff starts at {pay[0]['a']} s = {pay[0]['a'] / length:.0%} of {length} s; must start before 70%")
            if length > 180:
                F(f"reel is {length} s; over 180 s is not recommended to new viewers (F14, R78)")
            if target and abs(length - target) > max(5, 0.2 * target):
                W(f"length {length} s vs target {target} s")
            if length > 90:
                W(f"{length} s: over 90 s only as a test once retention passes (IG-C); default 30-60 s, target 45-60 s")
            elif length > 60:
                W(f"{length} s: 60-90 s only for a strong story (IG-C); default 30-60 s, target 45-60 s")
            if length <= 60 and not re.search(r"^\s*Loop\s*:\s*\S", text, re.M | re.I) and "loop" not in (last.get("say", "") + last.get("screen", "")).lower():
                W("no loop planned: add 'Loop:' (how the last frame or line leads back into the first)")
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
    else:
        F("'Format:' must be reel or carousel")

    for rx, name in AI_SLOP:
        if rx.search(text):
            W(f"reads like AI writing: {name} (G4); rewrite in the guest's or owner's own words")
    if text.count("—") > 6:
        W("many dashes: reads like AI writing (G4)")

    cta = field(text, "CTA").lower()
    if not cta:
        F("'CTA:' line missing (one CTA: save / follow / send / comment-keyword / none)")
    elif "," in cta or " and " in cta:
        F("one CTA only; two asks halve both")
    elif cta.startswith("comment") and "approved" not in cta:
        W("comment-keyword CTA only on posts approved for keyword-DM (R82: not on every post)")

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
    return fails, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true"); ap.add_argument("--niche", default="", help="force niche, e.g. igaming")
    a = ap.parse_args()
    text = Path(a.file).read_text(encoding="utf-8")
    fails, warns = check(text, a.account, a.root, a.niche)
    if a.json:
        print(json.dumps(dict(ok=not fails, fails=fails, warns=warns), indent=1))
    else:
        for f in fails: print("FAIL", f)
        for w in warns: print("WARN", w)
        print("SCRIPT CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
