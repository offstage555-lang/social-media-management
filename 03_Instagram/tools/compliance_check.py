#!/usr/bin/env python3
"""compliance_check.py — the gate every post passes before it goes to the owner for approval (no AI, no network).

Checks a post file (caption / post pack .md or .txt) and optionally the video:
  - hashtags: at most 5 (PLATFORM_FACTS F4; we use 0-2, PLAYBOOK §6)
  - regulated niche (the account profile's niche_pack, 02_Common_Teams/niche_packs, or --niche): blocked hashtags and phrases
    (bonus codes, free spins, win claims ...) and an 18+ / industry-talk disclaimer when gambling words appear (F22, C7)
  - reel length: at most 180 s if --video is given or "Duration:" is in the file (F14)
  - AI media: if the file says "AI media: yes", it must also say "AI label: yes" (F15, C5)
  - engagement bait ("tag 3 friends", "comment YES") is a warning (Meta lowers distribution of engagement bait)
  - self-promotional links planned as comments (YouTube etc. under "Comment:") fail (F25, RR-75, PLAYBOOK §6)

--root is the repo root (where accounts/ lives; default: the HIVE_ROOT env var, else the current folder). SMM_ROOT is not read here.

Usage:
  python3 03_Instagram/tools/compliance_check.py --file <post.md> [--video clip.mp4] [--account <a>] [--niche <pack id>] [--json]
Exit code 0 = PASS (warnings allowed), 1 = FAIL. The IG Manager runs it on every post before it goes to the owner (pack job).
Standard library only (ffprobe used for --video if installed).
"""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEAM = HERE.parent                             # 03_Instagram
DEFAULT_LIST = TEAM / "rules" / "COMPLIANCE_BLOCKLIST.json"
HASHTAG = re.compile(r"(?<![\w&])#([A-Za-z0-9_]+)")


def load_rules(root, account):
    """Platform rules (COMPLIANCE_BLOCKLIST.json) + every niche pack's compliance block (D-27) + the account's own
    accounts/<a>/instagram/compliance.json (same keys)."""
    import _common  # noqa: F401
    from smm_core import niche as _niche
    rules = json.loads(DEFAULT_LIST.read_text(encoding="utf-8"))
    rules.setdefault("regulated_niches", {})
    for pid in _niche.available():
        comp = _niche.pack(pid).get("compliance") or {}
        if any(comp.values()):
            rules["regulated_niches"].setdefault(pid, comp)
    if root and account:
        extra = Path(root) / "accounts" / account / "instagram" / "compliance.json"
        if extra.exists():
            e = json.loads(extra.read_text(encoding="utf-8"))
            for k, v in e.items():
                if isinstance(v, dict) and isinstance(rules.get(k), dict):
                    rules[k].update(v)
                else:
                    rules[k] = v
    return rules


def niches_for(root, account, forced):
    if forced:
        return [n.strip().lower() for n in forced.split(",") if n.strip()]
    import _common  # noqa: F401
    from smm_core import niche as _niche, profile as _profile
    if root and account:                               # the profile's niche_pack; an old account: its PROFILE.md words
        acc = Path(root) / "accounts" / account
        _profile.activate(acc)
        pid = _niche.active_id()
        if pid:
            return [pid]
        prof = acc / "PROFILE.md"
        if prof.exists() and not (acc / "config.json").exists():
            found = _niche.detect(prof.read_text(encoding="utf-8", errors="ignore"))
            return [found] if found else []
        return []
    pid = _niche.active_id()
    return [pid] if pid else []


def video_seconds(path):
    fp = shutil.which("ffprobe")
    if not fp or not Path(path).exists():
        return None
    try:
        out = subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        return float(out)
    except Exception:
        return None


def check(text, rules, niches, video=None):
    fails, warns = [], []
    low = text.lower()
    secs = {m.group(1).strip(): m.group(2) for m in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    scope = (secs.get("Caption", "") + " " + secs.get("Hashtags", "")) if ("Caption" in secs or "Hashtags" in secs) else text
    tags = [t.lower() for t in HASHTAG.findall(scope)]                # only the Caption and Hashtags (a "#5" in a title is no tag)
    uniq = list(dict.fromkeys(tags))
    if len(uniq) > rules["max_hashtags"]:
        fails.append(f"{len(uniq)} hashtags; at most {rules['max_hashtags']} hashtags: 0-2 topic tags + the host's 2 name tags (F4, PLAYBOOK §6a)")
    for n in niches:
        cfg = rules.get("regulated_niches", {}).get(n)
        if not cfg:
            continue
        bad = [t for t in uniq if t in cfg["blocked_hashtags"]]
        if bad:
            fails.append(f"blocked {n} hashtags: {', '.join('#' + b for b in bad)} (F22)")
        ph = [p for p in cfg["blocked_phrases"] if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low)]
        if ph:
            fails.append(f"blocked {n} phrases: {', '.join(ph)} (F22, C7)")
        if any(re.search(r"(?<!\w)" + re.escape(w), low) for w in cfg["needs_disclaimer_if"]):
            if not any(d.lower() in low for d in cfg["disclaimer_patterns"]):
                fails.append("gambling words used without a disclaimer (add '18+ | industry discussion, not gambling advice') (C7, PLAYBOOK §14)")
    dur = None
    m = re.search(r"^\s*duration\s*:\s*(\d+(?:\.\d+)?)\s*(s|sec|seconds)?\s*$", text, re.I | re.M)
    if m:
        dur = float(m.group(1))
    if video:
        v = video_seconds(video)
        if v is not None:
            dur = v
        else:
            warns.append("could not read video length (ffprobe missing or file not found)")
    if dur is not None and dur > rules["max_reel_seconds"]:
        fails.append(f"reel is {dur:.0f} s; reels over {rules['max_reel_seconds']} s are not recommended (F14)")
    if re.search(r"^\s*ai media\s*:\s*yes", text, re.I | re.M) and not re.search(r"^\s*ai label\s*:\s*yes", text, re.I | re.M):
        fails.append("AI media without 'AI label: yes' (F15, C5)")
    comment_block = "\n".join(l for l in text.splitlines() if re.match(r"^\s*(first )?comment\s*:", l, re.I))
    if any(p in comment_block.lower() for p in rules["self_promo_comment_patterns"]):
        fails.append("own link planned as a comment; put it in the bio link instead (F25, RR-75)")
    bait = [p for p in rules["engagement_bait_phrases"] if p in low]
    if bait:
        warns.append(f"engagement-bait wording: {', '.join(bait)} (lowered distribution risk)")
    return fails, warns, {"hashtags": uniq, "duration_s": dur, "niches": niches}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", required=True)
    ap.add_argument("--video")
    ap.add_argument("--account", default=os.environ.get("HIVE_ACCOUNT", ""))
    ap.add_argument("--root", default=os.environ.get("HIVE_ROOT", ""), help="repo root that holds accounts/ (SMM_ROOT is not read; pass --root)")
    ap.add_argument("--niche", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    p = Path(a.file)
    if not p.is_file():
        sys.exit(f"compliance_check: file not found: {p}")
    rules = load_rules(a.root, a.account)
    fails, warns, info = check(p.read_text(encoding="utf-8", errors="ignore"), rules, niches_for(a.root, a.account, a.niche), a.video)
    res = {"result": "FAIL" if fails else "PASS", "fails": fails, "warnings": warns, **info}
    if a.json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print(f"COMPLIANCE {res['result']}: {p.name}")
        for f in fails:
            print(f"  FAIL  {f}")
        for w in warns:
            print(f"  WARN  {w}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
