"""Post-pack checker: every rule here runs before a post reaches the owner (constitution C5, C7).

check() reads one POST PACK file, `accounts/<a>/instagram/pack/<week>/post_<n>.md` (format in agents/writer.md,
"Post pack file"), and returns a list of problems. An empty list means the post passes. The publisher runs it too.

It does NOT check scripts. Scripts (`scripts/IG_reel_*.md`, `scripts/IG_carousel_*.md`, ig-22 section 7 format) have
one checker, tools/script_check.py. Given a file under a `scripts/` folder, main() hands it to script_check.py
(with --root taken from the path, or SMM_ROOT if the path has no accounts/ folder in it) and returns its exit code.

    python -m smm.checker accounts/<account>/instagram/pack/<week>/post_1.md [--niche <pack id>|""]

Account facts come from the active profile (smm_core.profile, D-27): the host names and name hashtags (D-25) and the
niche pack (smm_core.niche: blocked phrases and hashtag families). Nothing here names a user or a niche.
    python -m smm.checker accounts/<account>/instagram/scripts/IG_reel_<date>_<slug>.md   (delegates to script_check.py)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from smm_core import niche, platforms, profile

REQUIRED_SECTIONS = ["Hooks", "On-screen text", "First frame", "Script", "Caption", "Hashtags", "Alt text", "Share trigger"]
MAX_HASHTAGS = 2            # PLAYBOOK §6: 0-2 TOPIC hashtags (Instagram allows 5 in all)
# PLAYBOOK §6a (D-25, generalised by D-27): every post where a host appears carries the host's name as keywords and as
# hashtags, both from the account profile ("hosts"). The name tags are NOT topic tags: they do not count in MAX_HASHTAGS;
# at most MAX_NAME_TAGS of them, so a post has at most 2 + 2 = 4 hashtags, under Instagram's limit of 5.


def host_names() -> list[str]:
    return profile.host_keywords(profile.current())


def name_tags() -> list[str]:
    return profile.host_tags(profile.current())


def name_tag_set() -> set[str]:
    prof = profile.current()
    return {x.lower() for x in profile.host_tags(prof)} | {"#" + "".join(k.split()).lower() for k in profile.host_keywords(prof)}


MAX_NAME_TAGS = 2
MAX_ONSCREEN_LINES = 2      # PLAYBOOK §3
HOOK_WORDS = (3, 12)        # PLAYBOOK §3: aim 5-8, hard limits 3-12
MAX_CAPTION_CHARS = 2200    # Instagram limit
GREETINGS = re.compile(r"^\s*(hi|hey|hello|welcome|namaste|what'?s up)\b", re.I)

ACTIVE = "<active>"          # check(regulated=ACTIVE): the active account's niche pack (smm_core.niche)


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


def _hook():
    """The active platform's own upload checker (platform.json hooks.post_check), or None (Instagram: the rules below)."""
    p = platforms.active()
    return platforms._import(p, p.hooks["post_check"]) if p.hooks.get("post_check") else None


def check(text: str, regulated: str | None = ACTIVE) -> list[str]:
    h = _hook()
    if h is not None:                                   # e.g. YouTube: Title/Description/Chapters/Tags, not Hooks/Caption
        return h.check(text, regulated)
    if regulated == ACTIVE:
        regulated = niche.active_id()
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
    nset = name_tag_set()
    names = tags & nset
    topic = tags - nset
    if len(topic) > MAX_HASHTAGS:
        problems.append(f"{len(topic)} topic hashtags (at most 4 hashtags: 0-2 topic tags + the host's 2 name tags)")
    if len(names) > MAX_NAME_TAGS:
        problems.append(f"{len(names)} name hashtags (max {MAX_NAME_TAGS}: {' '.join(name_tags())})")

    caption = s.get("Caption", "")
    if len(caption) > MAX_CAPTION_CHARS:
        problems.append(f"caption is {len(caption)} characters (max {MAX_CAPTION_CHARS})")
    if caption and not caption.rstrip().endswith("?"):
        problems.append("caption should end with one question")

    alt = s.get("Alt text", "")
    if alt.count(",") >= 6:
        problems.append("alt text looks like a keyword list; describe the post instead")

    if regulated:                                   # the niche pack's rule 1 (was C7 iGaming), whole words
        problems += niche.phrase_problems(text, regulated)
        rx, allow = niche.blocked_tags(regulated), niche.tag_allow(regulated)
        for m in (rx.finditer(text) if rx else ()):
            if m.group(0).lower() not in allow:
                problems.append(f"blocked hashtag family (C7): '{m.group(0)}'")

    return problems


def host_appears(text: str) -> bool:
    """A host from the profile is in this post or video: a 'Talent:' / 'For:' / 'Host:' header naming the host (the word
    'host' or one of the profile's host keywords), or no such header at all when the profile says the host is on screen
    by default (host_on_screen_default, a solo-host show). 'Talent: guest' or 'Host on screen: no' = not the host.
    No hosts in the profile = never (no name rule)."""
    prof = profile.current()
    if not profile.hosts(prof):
        return False
    if field(text, "Host on screen").lower() in ("no", "n"):
        return False
    who = " ".join(field(text, k) for k in ("Talent", "For", "Host")).lower()
    if not who.strip():
        return bool(prof.get("host_on_screen_default", True))
    return "host" in who or any(k.lower() in who for k in profile.host_keywords(prof))


def name_warnings(text: str) -> list[str]:
    """WARN (never blocks): a post where the host appears carries the host's name as keywords (caption) and as hashtags
    (PLAYBOOK §6a, D-25): one of the profile's full host names in the caption and every host name hashtag."""
    h = _hook()
    if h is not None and hasattr(h, "warnings"):
        return h.warnings(text)
    if not host_appears(text):
        return []
    prof = profile.current()
    s = sections(text)
    cap = s.get("Caption", "")
    out = []
    full = profile.host_full_names(prof)
    hay = cap + " " + s.get("SEO", "") + " " + s.get("Keywords", "")
    if full and not any(re.search(r"\b" + re.escape(n) + r"\b", hay, re.I) for n in full):
        out.append(f"host name missing as a keyword: add '{full[0]}'" + (f" (or '{full[1]}')" if len(full) > 1 else "")
                   + " to the caption (PLAYBOOK §6a)")
    tags = {t.lower() for t in re.findall(r"#\w+", s.get("Hashtags", "") + " " + cap)}
    miss = [t for t in name_tags() if t.lower() not in tags]
    if miss:
        out.append(f"host name hashtags missing: {' '.join(miss)} (PLAYBOOK §6a; they do not count in the 2 topic tags)")
    return out


def run_script_check(path: Path) -> int:
    """Hand a scripts/*.md file to tools/script_check.py (the one script checker)."""
    import os
    import subprocess
    tool = platforms.active().path("tools_dir") / "script_check.py"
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


def activate_for(file: str | Path, root: str = "", account: str = "") -> None:
    """Make the file's own account profile active (host names, niche pack, D-27): from --root/--account, else from an
    accounts/<a>/ part of the file's path. Without it, a checker run by the runner saw an empty profile and the host-name
    WARN (PLAYBOOK §6a, D-25) never fired (E2E 28 Dec 2026)."""
    import os
    if account:
        d = Path(root or os.environ.get("SMM_ROOT") or platforms.REPO) / "accounts" / account
        if d.is_dir():
            profile.activate(d)
            return
    parts = Path(file).resolve().parts
    if "accounts" in parts:
        i = len(parts) - 1 - parts[::-1].index("accounts")
        if i + 1 < len(parts):
            profile.activate(Path(*parts[:i + 2]))


def main(argv: list[str]) -> int:
    pack = ACTIVE
    if "--niche" in argv:
        i = argv.index("--niche")
        pack = argv[i + 1] or None
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 2:
        print(__doc__)
        return 2
    activate_for(argv[1])                            # the account's own profile (host names, niche pack, D-27)
    if "scripts" in Path(argv[1]).parts:
        return run_script_check(Path(argv[1]))
    problems = check(Path(argv[1]).read_text(encoding="utf-8"), regulated=pack)
    if problems:
        print("FAIL")
        for p in problems:
            print(f"- {p}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
