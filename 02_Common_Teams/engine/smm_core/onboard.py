"""Onboarding (D-27): ask each account question once, from one question bank, sheet first.

    python3 -m smm.onboard --account A [--platform youtube]            interactive: asks only what is missing, one at a time
    python3 -m smm.onboard --account A --next [--json]                 CUE in chat: print the ONE next missing question
    python3 -m smm.onboard --account A --answer <id>=<value> [...]     CUE in chat: store the owner's own answer(s)
    python3 -m smm.onboard --account A --status                        what is filled, what is missing (0 tokens)

Order of sources: accounts/<a>/config.json (already answered) -> the Input Master sheet cache (accounts/<a>/cache/
input_master.json, Account Brief tab: the question's section + field; `input_master.py pull` refreshes it) -> the
owner. Answers go to accounts/<a>/config.json (smm_core.profile) and a summary block in accounts/<a>/PROFILE.md.
Never a password, token or key: a value that looks like one is refused (use set_secret.py's hidden prompt).
Question bank: 02_Common_Teams/onboarding/questions.json (simple English + a Hinglish hint per question).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from smm_core import fileio, niche, platforms, profile

BANK = Path(__file__).resolve().parents[2] / "onboarding" / "questions.json"
SECRETISH = re.compile(r"(?:^|\b)(?:EAA[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|xox[abp]-[A-Za-z0-9-]{10,})"
                       r"|password|passwort|api[_ -]?key|token\s*[:=]", re.I)
BEGIN, END = "<!-- onboarding:begin (written by smm.onboard; edit with smm.onboard --answer) -->", "<!-- onboarding:end -->"
PLATFORM_IDS = ["instagram", "youtube", "facebook", "linkedin", "x", "others"]


def bank(path: Path | None = None) -> list[dict]:
    return json.loads(Path(path or os.environ.get("SMM_QUESTION_BANK") or BANK).read_text(encoding="utf-8"))["questions"]


def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or platforms.REPO)


def acc_dir(account: str, root: Path | None = None) -> Path:
    return Path(root or root_dir()) / "accounts" / fileio.check_account(account)


def _key(q: dict) -> str:
    return q["store"].split(":", 1)[1]


def _raw_config(d: Path) -> dict:
    return fileio.load_json(profile.config_path(d), {}) or {}


def current_value(q: dict, cfg: dict):
    """The stored answer from config.json itself (never a default: a default is not an answer)."""
    if q["type"] == "platforms":
        p = cfg.get("platforms") or {}
        on = [k for k in PLATFORM_IDS if isinstance(p.get(k), dict) and "enabled" in p[k] and p[k]["enabled"]]
        return on or None
    miss = object()
    v = profile.get(cfg, _key(q), miss)
    if v is miss:
        return None
    if q["type"] in ("hosts", "list") and isinstance(v, list):
        return v                                       # an empty list stored on purpose ('none') is an answer
    return None if v in (None, "", []) else v


def enabled_platforms(cfg: dict) -> list[str]:
    prof = profile._merge(profile.DEFAULTS, cfg)
    return [k for k in PLATFORM_IDS if (prof["platforms"].get(k) or {}).get("enabled")]


def applies(q: dict, cfg: dict, only: str | None) -> bool:
    if only:
        return q["platform"] in ("all", only)
    return q["platform"] == "all" or q["platform"] in enabled_platforms(cfg)


def sheet_answers(d: Path) -> dict[str, str]:
    """Account Brief rows of the sheet cache: field name (lower case) -> answer."""
    cache = fileio.load_json(d / "cache" / "input_master.json", {}) or {}
    out = {}
    for r in cache.get("Account Brief", []) if isinstance(cache, dict) else []:
        f, a = str(r.get("Field", "")).strip().lower(), str(r.get("Your answer", "")).strip()
        if f and a:
            out[f] = a
    return out


class Invalid(ValueError):
    pass


def parse(q: dict, raw: str):
    """The owner's words -> the stored value, or Invalid with a plain reason."""
    v = (raw or "").strip()
    if SECRETISH.search(v):
        raise Invalid("this looks like a password, token or key: never in chat or the sheet. Use set_secret.py (hidden prompt).")
    t = q["type"]
    if not v:
        if "default" in q:
            v = profile.machine_tz_name() or "UTC" if q["default"] == "<machine>" else q["default"]
            return v if not isinstance(v, str) or t not in ("bool", "int") else parse(q, str(v))
        if q.get("required"):
            raise Invalid("an answer is needed")
        return "" if t not in ("list", "hosts") else []
    if t in ("text",):
        return v[:300]
    if t == "url":
        if not re.match(r"^https?://\S+$", v):
            raise Invalid("a link starting with http:// or https://")
        return v
    if t == "handle":
        h = v if v.startswith("@") else "@" + v
        if not re.fullmatch(r"@[A-Za-z0-9_.-]{1,60}", h):
            raise Invalid("a handle like @name (letters, digits, _ . -)")
        return h
    if t == "list":
        items = [] if v.lower() in ("none", "-", "no") else [x.strip() for x in re.split(r"[,\n]", v) if x.strip()]
        if len(items) < int(q.get("min_items", 0)):
            raise Invalid(f"at least {q['min_items']} items, comma separated")
        return items
    if t == "bool":
        low = v.lower()
        if low in ("yes", "y", "haan", "ha", "true", "1"):
            return True
        if low in ("no", "n", "nahi", "false", "0"):
            return False
        raise Invalid("yes or no")
    if t == "int":
        try:
            n = int(v)
        except ValueError:
            raise Invalid("a number") from None
        if not q.get("min", n) <= n <= q.get("max", n):
            raise Invalid(f"a number from {q.get('min')} to {q.get('max')}")
        return n
    if t == "choice":
        opts = niche.available() if q.get("choices_from") == "niche_packs" else q.get("choices", [])
        low = v.lower()
        for o in opts:
            if o.lower() == low:
                return o
        raise Invalid("one of: " + ", ".join(opts))
    if t == "timezone":
        if not profile._zone(v):
            raise Invalid("an IANA timezone such as Europe/London, America/New_York, Asia/Dubai")
        return v
    if t == "window":
        m = re.fullmatch(r"(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})", v)
        if not m or not (0 <= int(m[1]) < 24 and 0 <= int(m[3]) < 24 and int(m[2]) < 60 and int(m[4]) < 60) or \
                int(m[1]) * 60 + int(m[2]) >= int(m[3]) * 60 + int(m[4]):
            raise Invalid("HH:MM-HH:MM with the start before the end, e.g. 10:00-23:00")
        return f"{int(m[1]):02d}:{m[2]}-{int(m[3]):02d}:{m[4]}"
    if t == "platforms":
        ids = [x.strip().lower() for x in re.split(r"[,\s]+", v) if x.strip()]
        ids = ["x" if i in ("twitter", "x_twitter") else i for i in ids]
        bad = [i for i in ids if i not in PLATFORM_IDS]
        if bad or not ids:
            raise Invalid("one or more of: " + ", ".join(PLATFORM_IDS))
        return ids
    if t == "hosts":
        if v.lower() in ("none", "-", "no"):
            return []
        out = []
        for line in [x for x in v.splitlines() if x.strip()]:
            parts = [p.strip() for p in line.split("|")]
            name = parts[0]
            if not name:
                raise Invalid("each line starts with the host's name")
            kws = [k.strip() for k in parts[1].split(",") if k.strip()] if len(parts) > 1 else [name]
            tags = [("#" + t.strip().lstrip("#")) for t in re.split(r"[,\s]+", parts[2]) if t.strip()] if len(parts) > 2 else []
            if any(not re.fullmatch(r"#\w{2,60}", t) for t in tags):
                raise Invalid("hashtags like #FirstLast (letters and digits only)")
            out.append({"name": name, "keywords": kws or [name], "hashtags": tags or ["#" + "".join(name.split())]})
        return out
    raise Invalid(f"unknown question type {t}")


def store(d: Path, q: dict, value) -> None:
    if q["type"] == "platforms":
        upd = {"platforms": {k: {"enabled": k in value} for k in PLATFORM_IDS}}
    else:
        upd = profile.set_path({}, _key(q), value)
    profile.save(d, upd)


def missing(d: Path, only: str | None = None, required_only: bool = True) -> list[dict]:
    cfg = _raw_config(d)
    return [q for q in bank() if applies(q, cfg, only) and current_value(q, cfg) is None and (q.get("required") or not required_only)]


def from_sheet(d: Path, only: str | None = None) -> list[str]:
    """Fill every unanswered question that the sheet already answers. Returns the ids filled."""
    sheet = sheet_answers(d)
    done = []
    for q in missing(d, only, required_only=False):
        raw = sheet.get(q["sheet"]["field"].lower())
        if raw:
            try:
                store(d, q, parse(q, raw))
                done.append(q["id"])
            except Invalid:
                pass                                   # a bad sheet answer is asked again in chat
    return done


def write_profile_md(d: Path) -> None:
    """A readable summary of config.json inside PROFILE.md (between markers), for the agents."""
    prof = profile.load(d)
    lines = [BEGIN, "## Account profile (from onboarding; source of truth: config.json)"]
    hosts = profile.hosts(prof)
    lines += [f"- Brand: {prof.get('brand_name') or '-'}", f"- Niche: {prof.get('niche') or '-'} (rules pack: {prof.get('niche_pack')})",
              f"- Hosts: {'; '.join(h['name'] + ' (' + ', '.join(h['keywords']) + ' ' + ' '.join(h['hashtags']) + ')' for h in hosts) or 'none'}",
              f"- Audience regions: {', '.join(prof.get('audience_regions') or []) or '-'}; language: {prof.get('language')}"
              + (f" (also {', '.join(prof['other_languages'])})" if prof.get("other_languages") else ""),
              f"- Timezone: {profile.tz_name(prof)}; posting window {prof.get('posting_window')}, up to {prof.get('posts_per_day')} a day",
              f"- Approval mode: {prof.get('approval_mode')}; guest tag/collab permission by: {prof.get('guest_permission_by') or '-'}",
              f"- Episode link: {(prof.get('episode_link') or {}).get('destination') or '-'} {(prof.get('episode_link') or {}).get('url') or ''}".rstrip(),
              f"- Platforms: {', '.join(k for k in PLATFORM_IDS if (prof['platforms'].get(k) or {}).get('enabled')) or '-'}"]
    comps = {k: v for k, v in (prof.get("competitors") or {}).items() if v}
    if comps:
        lines.append("- Competitors: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in comps.items()))
    lines.append(f"- Owner language: {prof.get('owner_language') or 'en'}")
    for k in PLATFORM_IDS:
        p = prof["platforms"].get(k) or {}
        if p.get("enabled"):
            facts = ", ".join(f"{a}: {b}" for a, b in p.items() if a != "enabled" and b not in ("", [], None))
            if facts:
                lines.append(f"  - {k}: {facts}")
    lines.append(END)
    md = d / "PROFILE.md"
    text = md.read_text(encoding="utf-8") if md.exists() else f"# Account profile: {d.name}\n"
    block = "\n".join(lines)
    if BEGIN in text and END in text:
        text = text.split(BEGIN, 1)[0] + block + text.split(END, 1)[1]
    else:
        text = text.rstrip("\n") + "\n\n" + block + "\n"
    fileio.atomic_write_text(md, text)


def ask_line(q: dict) -> str:
    extra = f" (choices: {', '.join(niche.available() if q.get('choices_from') == 'niche_packs' else q['choices'])})" if q["type"] == "choice" else ""
    dflt = q.get("default")
    if dflt == "<machine>":
        dflt = profile.machine_tz_name() or "UTC"
    tail = f" [Enter = {dflt}]" if dflt not in (None, "") else ""
    return f"{q['question']}{extra}{tail}\n  ({q['hint_hinglish']})"


def status(d: Path, only: str | None = None) -> dict:
    cfg = _raw_config(d)
    rows = [{"id": q["id"], "platform": q["platform"], "required": q.get("required", False),
             "answered": current_value(q, cfg) is not None} for q in bank() if applies(q, cfg, only)]
    return {"account": d.name, "missing_required": [r["id"] for r in rows if r["required"] and not r["answered"]], "questions": rows}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="smm.onboard", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--platform", choices=PLATFORM_IDS)
    ap.add_argument("--next", action="store_true", help="print the one next missing question and stop")
    ap.add_argument("--answer", action="append", default=[], metavar="ID=VALUE", help="store the owner's answer (repeatable)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--all", action="store_true", help="also ask the optional questions")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-sheet", action="store_true", help="do not read the Input Master sheet cache")
    a = ap.parse_args(argv)
    d = acc_dir(a.account)
    d.mkdir(parents=True, exist_ok=True)
    byid = {q["id"]: q for q in bank()}
    filled = [] if a.no_sheet else from_sheet(d, a.platform)
    if filled:
        print(f"from the Input Master sheet: {', '.join(filled)}")
    if a.answer:
        rc = 0
        for item in a.answer:
            qid, sep, raw = item.partition("=")
            q = byid.get(qid.strip())
            if not sep or not q:
                print(f"REFUSED {qid}: unknown question id (see 02_Common_Teams/onboarding/questions.json)")
                rc = 2
                continue
            try:
                store(d, q, parse(q, raw))
                print(f"saved {qid}")
            except Invalid as e:
                print(f"REFUSED {qid}: {e}")
                rc = 2
        write_profile_md(d)
        return rc
    if a.status:
        s = status(d, a.platform)
        print(json.dumps(s, indent=1) if a.json else f"{s['account']}: {sum(r['answered'] for r in s['questions'])}/{len(s['questions'])} "
              f"answered; missing required: {', '.join(s['missing_required']) or 'none'}")
        return 0
    todo = missing(d, a.platform, required_only=not a.all)
    if a.next:
        if not todo:
            print(json.dumps({"done": True}) if a.json else "DONE: every required question is answered.")
            return 0
        q = todo[0]
        print(json.dumps({"id": q["id"], "ask": ask_line(q), "left": len(todo)}) if a.json else f"[{q['id']}] ({len(todo)} left) {ask_line(q)}")
        return 0
    if not todo:
        write_profile_md(d)
        print("DONE: every required question is answered.")
        return 0
    if not sys.stdin.isatty() and not os.environ.get("SMM_ONBOARD_STDIN"):
        print(f"NEED ANSWERS: {', '.join(q['id'] for q in todo)}. In chat: --next, then --answer <id>=<owner's words>.")
        return 1
    for q in todo:
        while True:
            print(ask_line(q))
            try:
                raw = input("> ")
            except EOFError:
                write_profile_md(d)
                return 1
            try:
                store(d, q, parse(q, raw))
                break
            except Invalid as e:
                print(f"  {e}")
        if q["type"] == "platforms":               # new platforms bring their own questions
            todo += [x for x in missing(d, a.platform, required_only=not a.all) if x not in todo]
    write_profile_md(d)
    print("DONE: saved to accounts/<a>/config.json and PROFILE.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
