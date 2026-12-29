#!/usr/bin/env python3
"""Enter API keys and tokens safely, in YOUR own terminal (not in Claude's chat). Works on macOS, Linux and Windows.

  python3 01_Main_Manager/setup/set_secret.py --account <account>          # asks only for values that are still empty
  python3 01_Main_Manager/setup/set_secret.py --account <account> --set IG_ACCESS_TOKEN   # replace one value
  python3 01_Main_Manager/setup/set_secret.py --claude-token               # server login token from `claude setup-token`
  python3 01_Main_Manager/setup/set_secret.py --account <account> --show-cloud-update
        # Claude Code cloud only: shows (in your terminal, once) the values that changed during a run and must be
        # copied into the scheduled task's environment settings (board/secret_update_needed.json lists the names)

Secret-looking values (TOKEN/SECRET/KEY/PASSWORD/URL/WEBHOOK) are typed hidden. Nothing is printed back except the length.
Files are written atomically with owner-only permissions (0600 before the first byte) and are git-ignored.
The server token goes to ~/.config/smm/claude.env (%APPDATA%\\smm on Windows; an existing old offstage-smm folder is kept, LEGACY); the old
~/.config/aiteam-hive/claude.env is still read. The hourly runner loads it into every agent run (smm.runner.agent_env).
"""
import argparse
import getpass
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # repo root
sys.path.insert(0, str(ROOT / "02_Common_Teams" / "engine"))
from smm_core import fileio, host, journal  # noqa: E402

SECRET = re.compile(r"TOKEN|SECRET|KEY|PASSWORD|URL|WEBHOOK", re.I)   # private web-app URLs are typed hidden too
KEY_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,63}$")


def read_env(p):
    return fileio.read_env(p)


def write_env(p, updates):
    for k, v in updates.items():
        fileio.set_env_key(Path(p), k, v)


def prompt(k, help_line=""):
    if help_line:
        print(f"  {help_line}")
    v = (getpass.getpass if SECRET.search(k) else input)(f"{k} (Enter = skip): ").strip()
    if v:
        print(f"  saved {k} ({len(v)} characters)")
    return v


def env_file(account):
    """accounts/<account>/.env, refusing any name that is a path (../, /, \\)."""
    fileio.check_account(account)
    f = (ROOT / "accounts" / account / ".env").resolve()
    if not fileio.inside(f, ROOT / "accounts"):
        sys.exit("account folder outside accounts/: refused")
    return f


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account")
    p.add_argument("--set")
    p.add_argument("--claude-token", action="store_true")
    p.add_argument("--show-cloud-update", action="store_true")
    a = p.parse_args()
    if a.claude_token:
        f = host.config_dir() / "claude.env"
        v = getpass.getpass("Paste the token from `claude setup-token` (hidden): ").strip()
        if not v:
            sys.exit("nothing saved")
        write_env(f, {"CLAUDE_CODE_OAUTH_TOKEN": v})
        print(f"saved to {f} ({len(v)} characters). The hourly runner loads it for every agent run.")
        return
    if not a.account:
        sys.exit("--account is required")
    try:
        envf = env_file(a.account)
    except fileio.BadName as e:
        sys.exit(str(e))
    if a.show_cloud_update:
        keys = []
        for su in sorted(envf.parent.glob("*/board/secret_update_needed.json")):     # every team (instagram, youtube, ...)
            need = fileio.load_json(su, {})
            keys += [k for k in ((need or {}).get("keys", []) if isinstance(need, dict) else []) if k not in keys]
        if not keys:
            print("nothing to copy: the cloud task's environment is up to date")
            return
        have = read_env(envf)
        print("Copy these into the Claude Code scheduled task's environment settings (then delete this terminal's scrollback):")
        for k in keys:
            print(f"  {k}={have.get(k, '(not in this machine .env: run the refresh here first)')}")
        return
    if a.set and not KEY_RE.match(a.set):
        sys.exit("--set: a NAME in capitals, digits and _ (e.g. IG_ACCESS_TOKEN)")
    have = read_env(envf)
    keys, helps = [], {}
    for ex in sorted(ROOT.glob("0*_*/accounts/_template/.env.example")):
        last = ""
        for line in ex.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("#"):
                last = line.strip("# ").strip()
                continue
            m = re.match(r"^([A-Z0-9_]+)=", line.strip())
            if m and m.group(1) not in keys:
                keys.append(m.group(1))
                helps[m.group(1)] = f"[{ex.parents[2].name}] {last}"
    todo = [a.set] if a.set else [k for k in keys if not have.get(k)]
    if not todo:
        print("All values are already filled (nothing shown). Use --set NAME to change one.")
        return
    print(f"Account {a.account}: {len(todo)} value(s) to enter. Values are never shown or sent anywhere.")
    upd = {}
    for k in todo:
        v = prompt(k, helps.get(k, ""))
        if v:
            upd[k] = v
    if upd:
        write_env(envf, upd)
        journal.note(envf.parent, envf)          # the owner's own write: an AI run that is going on never reverts it
        print(f"done: {envf}")
    else:
        print("nothing saved")


if __name__ == "__main__":
    main()
