#!/usr/bin/env python3
"""Enter API keys and tokens safely, in YOUR own terminal (not in Claude's chat).

  python3 01_Main_Manager/setup/set_secret.py --account <account>          # asks only for values that are still empty
  python3 01_Main_Manager/setup/set_secret.py --account <account> --set IG_ACCESS_TOKEN   # replace one value
  python3 01_Main_Manager/setup/set_secret.py --claude-token               # server login token from `claude setup-token`

Secret-looking values (TOKEN/SECRET/KEY/PASSWORD/URL/WEBHOOK) are typed hidden. Nothing is printed back except the length.
Files are written with owner-only permissions (macOS/Linux) and are git-ignored.
"""
import argparse, getpass, os, re, stat, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # repo root
SECRET = re.compile(r"TOKEN|SECRET|KEY|PASSWORD|URL|WEBHOOK", re.I)   # private web-app URLs are typed hidden too

def read_env(p):
    d = {}
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if "=" in l and not l.strip().startswith("#"): k, v = l.split("=", 1); d[k.strip()] = v.strip()
    return d

def write_env(p, updates):
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    seen = set(); out = []
    for l in lines:
        k = l.split("=", 1)[0].strip() if "=" in l and not l.strip().startswith("#") else None
        if k in updates: out.append(f"{k}={updates[k]}"); seen.add(k)
        else: out.append(l)
    out += [f"{k}={v}" for k, v in updates.items() if k not in seen]
    tmp = p.with_name(p.name + ".tmp"); tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
    if os.name != "nt": os.chmod(tmp, stat.S_IRUSR | stat.S_IWUSR)
    os.replace(tmp, p)

def prompt(k, help_line=""):
    if help_line: print(f"  {help_line}")
    v = (getpass.getpass if SECRET.search(k) else input)(f"{k} (Enter = skip): ").strip()
    if v: print(f"  saved {k} ({len(v)} characters)")
    return v

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account"); p.add_argument("--set"); p.add_argument("--claude-token", action="store_true")
    a = p.parse_args()
    if a.claude_token:
        f = Path.home() / ".config/aiteam-hive/claude.env"
        v = getpass.getpass("Paste the token from `claude setup-token` (hidden): ").strip()
        if not v: sys.exit("nothing saved")
        write_env(f, {"CLAUDE_CODE_OAUTH_TOKEN": v}); print(f"saved to {f} ({len(v)} characters). hive.py and bootstrap read it from there.")
        return
    if not a.account: sys.exit("--account is required")
    envf = ROOT / "accounts" / a.account / ".env"; have = read_env(envf)
    keys, helps = [], {}
    for ex in sorted(ROOT.glob("0*_*/accounts/_template/.env.example")):
        last = ""
        for l in ex.read_text(encoding="utf-8").splitlines():
            if l.strip().startswith("#"): last = l.strip("# ").strip(); continue
            m = re.match(r"^([A-Z0-9_]+)=", l.strip())
            if m and m.group(1) not in keys: keys.append(m.group(1)); helps[m.group(1)] = f"[{ex.parents[2].name}] {last}"
    todo = [a.set] if a.set else [k for k in keys if not have.get(k)]
    if not todo: print("All values are already filled (nothing shown). Use --set NAME to change one."); return
    print(f"Account {a.account}: {len(todo)} value(s) to enter. Values are never shown or sent anywhere.")
    upd = {}
    for k in todo:
        v = prompt(k, helps.get(k, ""))
        if v: upd[k] = v
    if upd: write_env(envf, upd); print(f"done: {envf}")
    else: print("nothing saved")

if __name__ == "__main__":
    main()
