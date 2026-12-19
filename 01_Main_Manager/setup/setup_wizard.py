#!/usr/bin/env python3
"""Setup wizard (blueprint §21, owner clause C-66). CUE (the Main Manager) runs it and walks a NEW user through setup,
one step at a time, checking each step itself. The user does every login and types every secret in their own terminal;
this script never asks for, prints or stores a password.

  python3 01_Main_Manager/setup/setup_wizard.py status [--account A]     table of S01..S13 with OK / TODO
  python3 01_Main_Manager/setup/setup_wizard.py next   [--account A]     the next missing step, in plain words
  python3 01_Main_Manager/setup/setup_wizard.py verify --step S04        re-check one step (CUE calls it after the user says "done")
  python3 01_Main_Manager/setup/setup_wizard.py skip   --step S06 --why "publish by hand for now"   (optional steps only)

State: accounts/<A>/SETUP_STATE.json (no secrets in it). Standard library only.
"""
import argparse, json, os, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("HIVE_ROOT") or Path(__file__).resolve().parents[2])   # repo root
PY = "py" if os.name == "nt" else "python3"


def env(acct):
    p = ROOT / "accounts" / acct / ".env"; out = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1); out[k.strip()] = v.strip().strip('"')
    return out


def profile_ok(acct):
    p = ROOT / "accounts" / acct / "PROFILE.md"
    if not p.exists(): return False
    t = p.read_text(encoding="utf-8", errors="ignore")
    blank = [l for l in t.splitlines() if "(R)" in l and l.strip().startswith("-") and not l.split(":", 1)[-1].strip()]
    return not blank and "<account name>" not in t and len(t.strip()) > 200


def trusted():
    cj = Path(os.environ["CLAUDE_CONFIG_DIR"]) / ".claude.json" if os.environ.get("CLAUDE_CONFIG_DIR") else Path.home() / ".claude.json"
    try:
        pj = json.loads(cj.read_text(encoding="utf-8")).get("projects", {})
        return any(Path(k).resolve() == ROOT.resolve() and v.get("hasTrustDialogAccepted") for k, v in pj.items())
    except Exception:
        return False


def sched_ok(acct):
    s = ROOT / "teams" / "instagram" / "install" / "scripts" / "hive_schedule.py"
    if (ROOT / "accounts" / acct / "SETUP_STATE.json").exists() and json.loads((ROOT / "accounts" / acct / "SETUP_STATE.json").read_text()).get("cloud_task"):
        return True
    if not s.exists(): return False
    r = subprocess.run([sys.executable, str(s), "status", "--account", acct], capture_output=True, text=True, cwd=ROOT)
    return r.returncode == 0 and "present" in r.stdout and "not installed" not in r.stdout


def state_repo_ok(acct):
    return (ROOT / "accounts" / acct / ".git").exists()


# id: (title, required?, check(acct) -> bool, how (plain steps for the user), who needs it)
STEPS = [
    ("S01", "Python 3.9+ and Claude Code installed", True, lambda a: sys.version_info >= (3, 9) and bool(shutil.which("claude")),
     ["Install Python 3 from python.org (tick 'Add to PATH' on Windows).", "Install Claude Code: see 01_Main_Manager/setup/INSTALL_PROMPT_<your system>.md.",
      "Open a new terminal and type: claude --version"], "everything"),
    ("S02", "This folder trusted by Claude Code", True, lambda a: trusted(),
     ["In this folder run: claude", "Accept 'Do you trust the files in this folder?'", "Type /exit"], "unattended runs"),
    ("S03", "Account profile filled", True, profile_ok,
     ["Tell CUE: 'fill my profile'.", "CUE asks one question at a time (brand, audience, offer, tone, do-not-say).", "Required fields are marked (R)."], "all agents"),
    ("S04", "Instagram connected (read-only)", True, lambda a: bool(env(a).get("IG_USER_ID") and env(a).get("IG_ACCESS_TOKEN")),
     ["Your Instagram must be a Professional (Business/Creator) account linked to a Facebook Page.",
      "In Meta Business Suite > Settings > Users > System users: add one, give it your Instagram account and Page.",
      "Generate a token with: instagram_basic, instagram_manage_insights, instagram_manage_comments, pages_show_list, pages_read_engagement, business_management.",
      f"In YOUR terminal (not in chat): {PY} 01_Main_Manager/setup/set_secret.py --account <A> --set IG_ACCESS_TOKEN",
      f"Then: {PY} 01_Main_Manager/setup/set_secret.py --account <A> --set IG_USER_ID  (CUE can find the ID for you once the token is in)"],
     "IG-03..IG-08, analytics, community"),
    ("S05", "Input Master sheet linked", True, lambda a: bool(env(a).get("INPUT_SHEET_URL") and env(a).get("INPUT_SHEET_TOKEN")),
     ["Follow 01_Main_Manager/input_master/SETUP_INPUT_MASTER.md (copy the sheet, paste the script, Deploy > Web app).",
      f"{PY} 01_Main_Manager/setup/set_secret.py --account <A> --set INPUT_SHEET_URL", f"{PY} 01_Main_Manager/scripts/input_master.py --account <A> init"],
     "Let's Begin button, inputs, competitors, rules"),
    ("S06", "Buffer connected (publishing)", False, lambda a: bool(env(a).get("BUFFER_API_KEY")),
     ["Create a free Buffer account and connect your Instagram there (you log in; Buffer never sees this kit).",
      "Buffer > Settings > API: create a personal API key.", f"In YOUR terminal: {PY} 01_Main_Manager/setup/set_secret.py --account <A> --set BUFFER_API_KEY",
      "Posts still need your yes before anything is queued (C-43)."], "approved posts go to the Buffer queue and are posted at the slot (D-14)"),
    ("S07", "Drive output folder synced", False, lambda a: bool(json.loads((ROOT / "accounts" / a / "instagram" / "hive" / "config.json").read_text()).get("output_root", "")) if (ROOT / "accounts" / a / "instagram" / "hive" / "config.json").exists() else False,
     ["Install Google Drive for Desktop and sign in.", f"{PY} 01_Main_Manager/setup/bootstrap.py --account <A> --step 17  (points outputs at your Drive folder)"], "files in Drive with links"),
    ("S08", "Live sheet link (activity log)", False, lambda a: bool(env(a).get("OUTPUT_WEBHOOK_URL") and env(a).get("OUTPUT_WEBHOOK_TOKEN")),
     ["OUTPUT_SETUP part B (Apps Script web app).", f"{PY} 01_Main_Manager/setup/set_secret.py --account <A> --set OUTPUT_WEBHOOK_URL (and OUTPUT_WEBHOOK_TOKEN)"], "live activity and content sheets"),
    ("S09", "Private state repo (memory when the PC is off)", False, state_repo_ok,
     ["On GitHub create a PRIVATE empty repo named <A>-state.", f"{PY} 01_Main_Manager/setup/state_sync.py --account <A> init --remote <its https URL>",
      "Secrets (.env) never go into it."], "cloud runs, moving to a new computer"),
    ("S10", "Editor folder attached (episodes)", False, lambda a: bool(env(a).get("EDITOR_FOLDER")) and Path(os.path.expanduser(env(a)["EDITOR_FOLDER"])).is_dir(),
     ["Ask your editor team where finished episodes are saved (a synced Drive folder is best).", f"{PY} 01_Main_Manager/setup/set_secret.py --account <A> --set EDITOR_FOLDER  (the folder path)"],
     "episode intake → IG-22 scripts"),
    ("S12", "Brand kit (colours, fonts, logo)", False, lambda a: (ROOT / "accounts" / a / "brand" / "brand.json").exists(),
     ["Put your logo and font files in accounts/<A>/brand/ (CUE can copy them from your Drive brand kit folder).",
      "Tell CUE your 2-4 brand colours (hex codes) and font names; CUE writes accounts/<A>/brand/brand.json.",
      "Designers (IG-23/24/25) use only these, so every post looks like your brand."], "designs (posts, carousels, covers, stories)"),
    ("S13", "Design renderer (HTML → PNG)", False, lambda a: __import__("importlib.util").util.find_spec("playwright") is not None,
     [f"In your terminal: {PY} -m pip install playwright", f"Then: {PY} -m playwright install chromium   (or have Google Chrome installed)",
      "This turns the designers' HTML into the exact Instagram image sizes, with nobody at the computer."], "designs as PNG files"),
    ("S11", "Auto-run (computer scheduler or cloud task)", True, sched_ok,
     ["Computer: tell CUE 'turn on auto-run' (every 15 minutes).",
      "Or PC-off mode: create a scheduled task from 01_Main_Manager/setup/CLOUD_TASK_PROMPT.md (hourly) after S09."], "scheduled jobs"),
]

STEPS.sort(key=lambda r: r[0])

def state_path(acct): return ROOT / "accounts" / acct / "SETUP_STATE.json"


def load(acct):
    p = state_path(acct)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"steps": {}}


def save(acct, st):
    p = state_path(acct); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(st, indent=1), encoding="utf-8"); os.replace(tmp, p)


def run_checks(acct):
    st = load(acct); now = datetime.now().strftime("%Y-%m-%d %H:%M")
    for sid, title, req, chk, how, who in STEPS:
        try: ok = bool(chk(acct))
        except Exception: ok = False
        e = st["steps"].setdefault(sid, {})
        if ok and not e.get("ok"): e["done_at"] = now
        e.update(ok=ok, checked=now)
    save(acct, st); return st


def pick_account(a):
    if a.account: return a.account
    acc = [p.name for p in (ROOT / "accounts").glob("*") if (p / "PROFILE.md").exists()] if (ROOT / "accounts").exists() else []
    if len(acc) == 1: return acc[0]
    sys.exit("setup_wizard: say which account with --account <name>" + (f" ({', '.join(acc)})" if acc else " (none yet: run 01_Main_Manager/setup/bootstrap.py first)"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account"); s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("status"); s.add_parser("next")
    x = s.add_parser("verify"); x.add_argument("--step", required=True)
    x = s.add_parser("skip"); x.add_argument("--step", required=True); x.add_argument("--why", required=True)
    a = p.parse_args(); acct = pick_account(a)
    st = run_checks(acct)
    if a.cmd == "status":
        print(f"| Step | What | Required | Status | Unlocks |\n|---|---|---|---|---|")
        for sid, title, req, _, _, who in STEPS:
            e = st["steps"][sid]
            print(f"| {sid} | {title} | {'yes' if req else 'optional'} | {'OK' if e['ok'] else ('SKIPPED: ' + e['skipped']) if e.get('skipped') else 'TODO'} | {who} |")
    elif a.cmd == "next":
        for sid, title, req, _, how, who in STEPS:
            e = st["steps"][sid]
            if not e["ok"] and not e.get("skipped"):
                print(f"NEXT {sid}: {title} ({'required' if req else 'optional'}; unlocks: {who})")
                for i, h in enumerate(how, 1): print(f"  {i}. {h.replace('<A>', acct)}")
                print(f"When done, CUE checks it with: {PY} 01_Main_Manager/setup/setup_wizard.py --account {acct} verify --step {sid}")
                return
        print("ALL SETUP STEPS DONE. Tick LET'S BEGIN in the Input sheet (or tell CUE 'let's begin').")
    elif a.cmd == "verify":
        e = st["steps"].get(a.step.upper())
        if e is None: sys.exit(f"no step {a.step}")
        print(f"{a.step.upper()}: {'OK' if e['ok'] else 'NOT YET'}"); sys.exit(0 if e["ok"] else 1)
    elif a.cmd == "skip":
        sid = a.step.upper(); row = next((r for r in STEPS if r[0] == sid), None)
        if not row: sys.exit(f"no step {sid}")
        if row[2]: sys.exit(f"{sid} is required; it cannot be skipped.")
        st["steps"][sid]["skipped"] = a.why[:200]; save(acct, st); print(f"{sid} skipped: {a.why}")


if __name__ == "__main__":
    main()
