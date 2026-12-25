"""Post-pack checker: every rule here runs before a post reaches the owner (constitution C5, C7).

check() reads one POST PACK file, `accounts/<a>/instagram/pack/<week>/post_<n>.md` (format in agents/writer.md,
"Post pack file"), and returns a list of problems. An empty list means the post passes. The publisher runs it too.

It does NOT check scripts. Scripts (`scripts/IG_reel_*.md`, `scripts/IG_carousel_*.md`, ig-22 section 7 format) have
one checker, tools/script_check.py. Given a file under a `scripts/` folder, main() hands it to script_check.py
(with --root taken from the path, or SMM_ROOT if the path has no accounts/ folder in it) and returns its exit code.

    python -m smm.checker accounts/<account>/instagram/pack/<week>/post_1.md [--niche igaming|""]
    python -m smm.checker accounts/<account>/instagram/scripts/IG_reel_<date>_<slug>.md   (delegates to script_check.py)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ["Hooks", "On-screen text", "First frame", "Script", "Caption", "Hashtags", "Alt text", "Share trigger"]
MAX_HASHTAGS = 2            # PLAYBOOK §6: 0-2 TOPIC hashtags (Instagram allows 5 in all)
# PLAYBOOK §6a (owner preference, 25 Dec 2026): every post where the host appears carries his name as keywords and as
# hashtags. The name tags are NOT topic tags: they do not count in MAX_HASHTAGS; at most MAX_NAME_TAGS of them, so a post
# has at most 2 + 2 = 4 hashtags, under Instagram's limit of 5.
HOST_NAMES = ("Harsh Raj Pandey", "Harsh Pandey", "Harsh")
NAME_TAGS = ("#HarshRajPandey", "#HarshPandey")
NAME_TAG_SET = {t.lower() for t in NAME_TAGS} | {"#harsh"}
MAX_NAME_TAGS = 2
MAX_ONSCREEN_LINES = 2      # PLAYBOOK §3
HOOK_WORDS = (3, 12)        # PLAYBOOK §3: aim 5-8, hard limits 3-12
MAX_CAPTION_CHARS = 2200    # Instagram limit
GREETINGS = re.compile(r"^\s*(hi|hey|hello|welcome|namaste|what'?s up)\b", re.I)

# Constitution C7 (iGaming). Matched as whole words, case-insensitive.
IGAMING_BLOCKED = [
    "bonus code", "promo code", "free spins", "play now", "bet now", "deposit now", "guaranteed win",
    "sure win", "jackpot", "odds boost", "sign up bonus", "welcome bonus",
]
# whole-word families: #casino, #onlinecasino, #bet, #sportsbetting, #bet365 ... but not #alphabet, #better, #diabetes
IGAMING_BLOCKED_TAGS = re.compile(r"#(?:\w*?)(?:casino|betting|gambling|gamble|slots|poker|jackpot)\w*|#(?:\w*_)?bets?(?:\d+|_\w*)?\b|#(?:sports|online|live)bet\w*", re.I)
TAG_ALLOW = {"#alphabet", "#better", "#betterment", "#diabetes", "#beta", "#between", "#betrayal"}


def sections(text: str) -> dict[str, str]:
    """Split a post file into '## Section' -> body."""
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def header(text: str) -> str:
    """The lines before the first '## ' section (format fields: Script file, Media, Cover, AI media, AI label)."""
    return re.split(r"^##\s", text, maxsplit=1, flags=re.M)[0]


def field(text: str, name: str) -> str:
    m = re.search(rf"^\s*{re.escape(name)}\s*:\s*(.*?)\s*$", header(text), re.M | re.I)
    return m.group(1).strip() if m else ""


DESIGN_REF = re.compile(r"^designs/[A-Za-z0-9][A-Za-z0-9_.-]{0,80}/(slide|story|cover)_\d{1,2}\.(png|jpg|jpeg)$")


def safe_design_ref(n: str) -> bool:
    """A rendered slide made by tools/render.py for this account: designs/<folder>/slide_NN.png (no '..', no other path)."""
    return bool(DESIGN_REF.match(n or "")) and ".." not in n


def safe_name(n: str) -> bool:
    """A media name is a plain file name in the edited inbox: no path parts (D-16)."""
    return bool(n) and "/" not in n and "\\" not in n and ".." not in n and not n.startswith(".")


def check(text: str, regulated: str | None = "igaming") -> list[str]:
    s = sections(text)
    problems: list[str] = []

    # D-16: the post names its media file(s) in the edited inbox; C5: AI media carries the AI label
    if not field(text, "Media") or field(text, "Media").lower() in ("none", "-", "<file>"):
        problems.append("missing 'Media: <file in INPUT/02_EDITED>' line in the header (D-16)")
    for n in [x.strip() for x in (field(text, "Media") + "," + field(text, "Cover")).split(",") if x.strip()]:
        if not (safe_name(n) or safe_design_ref(n)):
            problems.append(f"media name '{n[:40]}' must be a plain file name (no '/', '\\' or '..')")
    ai = field(text, "AI media").lower()
    if ai not in ("yes", "no"):
        problems.append("missing 'AI media: yes|no' line in the header (C5)")
    elif ai == "yes" and field(text, "AI label").lower() != "yes":
        problems.append("AI media without 'AI label: yes' (C5, F15)")

    for name in REQUIRED_SECTIONS:
        if name not in s:
            problems.append(f"missing section: ## {name}")

    hooks = [re.sub(r"^\d+[.)]\s*", "", l).strip() for l in s.get("Hooks", "").splitlines() if l.strip()]
    if s.get("Hooks") is not None and len(hooks) < 3:
        problems.append(f"needs 3 hook options, found {len(hooks)}")
    for h in hooks:
        n = len(h.split())
        if not HOOK_WORDS[0] <= n <= HOOK_WORDS[1]:
            problems.append(f"hook has {n} words (keep {HOOK_WORDS[0]}-{HOOK_WORDS[1]}): {h[:60]}")
        if GREETINGS.search(h):
            problems.append(f"hook starts with a greeting: {h[:60]}")

    onscreen = [l for l in s.get("On-screen text", "").splitlines() if l.strip()]
    if len(onscreen) > MAX_ONSCREEN_LINES:
        problems.append(f"on-screen text has {len(onscreen)} lines (max {MAX_ONSCREEN_LINES})")
    if any(re.search(r"[.,;:!?]", l) for l in onscreen):
        problems.append("on-screen text has punctuation")

    tags = {t.lower() for t in re.findall(r"#\w+", s.get("Hashtags", "") + " " + s.get("Caption", ""))}
    names = tags & NAME_TAG_SET
    topic = tags - NAME_TAG_SET
    if len(topic) > MAX_HASHTAGS:
        problems.append(f"{len(topic)} topic hashtags (at most 4 hashtags: 0-2 topic tags + the host's 2 name tags)")
    if len(names) > MAX_NAME_TAGS:
        problems.append(f"{len(names)} name hashtags (max {MAX_NAME_TAGS}: {' '.join(NAME_TAGS)})")

    caption = s.get("Caption", "")
    if len(caption) > MAX_CAPTION_CHARS:
        problems.append(f"caption is {len(caption)} characters (max {MAX_CAPTION_CHARS})")
    if caption and not caption.rstrip().endswith("?"):
        problems.append("caption should end with one question")

    alt = s.get("Alt text", "")
    if alt.count(",") >= 6:
        problems.append("alt text looks like a keyword list; describe the post instead")

    if regulated == "igaming":
        body = text.lower()
        for phrase in IGAMING_BLOCKED:
            if re.search(r"\b" + re.escape(phrase) + r"\b", body):
                problems.append(f"blocked phrase (C7): '{phrase}'")
        for m in IGAMING_BLOCKED_TAGS.finditer(text):
            if m.group(0).lower() not in TAG_ALLOW:
                problems.append(f"blocked hashtag family (C7): '{m.group(0)}'")

    return problems


def host_appears(text: str) -> bool:
    """The host (Harsh) is in this post or video: a 'Talent:' / 'For:' / 'Host:' header naming the host or Harsh, or (the
    OFFSTAGE default: he hosts every episode) no such header at all. 'Talent: guest' or 'Host on screen: no' = not him."""
    if field(text, "Host on screen").lower() in ("no", "n"):
        return False
    who = " ".join(field(text, k) for k in ("Talent", "For", "Host")).lower()
    if not who.strip():
        return True
    return "host" in who or "harsh" in who


def name_warnings(text: str) -> list[str]:
    """WARN (never blocks): a post where the host appears must carry his name as keywords (caption) and as hashtags
    (PLAYBOOK §6a): 'Harsh Raj Pandey' or 'Harsh Pandey' in the caption and #HarshRajPandey #HarshPandey."""
    if not host_appears(text):
        return []
    s = sections(text)
    cap = s.get("Caption", "")
    out = []
    if not re.search(r"\bHarsh( Raj)? Pandey\b", cap + " " + s.get("SEO", "") + " " + s.get("Keywords", ""), re.I):
        out.append("host name missing as a keyword: add 'Harsh Raj Pandey' (or 'Harsh Pandey') to the caption (PLAYBOOK §6a)")
    tags = {t.lower() for t in re.findall(r"#\w+", s.get("Hashtags", "") + " " + cap)}
    miss = [t for t in NAME_TAGS if t.lower() not in tags]
    if miss:
        out.append(f"host name hashtags missing: {' '.join(miss)} (PLAYBOOK §6a; they do not count in the 2 topic tags)")
    return out


def run_script_check(path: Path) -> int:
    """Hand a scripts/*.md file to tools/script_check.py (the one script checker)."""
    import os
    import subprocess
    tool = Path(__file__).resolve().parents[2] / "tools" / "script_check.py"
    parts = path.resolve().parts
    account, root = "", os.environ.get("SMM_ROOT", ".")
    if "accounts" in parts:
        i = len(parts) - 1 - parts[::-1].index("accounts")
        root = str(Path(*parts[:i]))
        account = parts[i + 1] if i + 1 < len(parts) else ""
    cmd = [sys.executable, str(tool), "--file", str(path), "--root", root]
    if account:
        cmd += ["--account", account]
    return subprocess.run(cmd).returncode


def main(argv: list[str]) -> int:
    niche = "igaming"
    if "--niche" in argv:
        i = argv.index("--niche")
        niche = argv[i + 1] or None
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 2:
        print(__doc__)
        return 2
    if "scripts" in Path(argv[1]).parts:
        return run_script_check(Path(argv[1]))
    problems = check(Path(argv[1]).read_text(encoding="utf-8"), regulated=niche)
    if problems:
        print("FAIL")
        for p in problems:
            print(f"- {p}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
