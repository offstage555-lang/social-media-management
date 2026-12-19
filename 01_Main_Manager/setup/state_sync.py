#!/usr/bin/env python3
"""State sync (blueprint §18, owner clause C-63). The kit repo stays untouched; each account's working state
(queue, logs, knowledge, outputs list) lives in its OWN private git repo, so a cloud task or a new computer can
pick up where the last run stopped. Secrets never go in: .env and caches are ignored.

  python3 01_Main_Manager/setup/state_sync.py --account A init --remote https://github.com/<you>/<A>-state.git
  python3 01_Main_Manager/setup/state_sync.py --account A pull      (before a run)
  python3 01_Main_Manager/setup/state_sync.py --account A push      (after a run; only when something changed)
"""
import argparse, os, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("HIVE_ROOT") or Path(__file__).resolve().parents[2])   # repo root
IGNORE = """# never commit secrets or bulky caches (C-63)
.env
*.env
cache/
**/hive/tick.lock
**/hive/runs/
**/hive/ctx/
**/media/
*.mp4
*.mov
*.wav
"""


def git(d, *args, check=True):
    r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account", required=True)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("init"); x.add_argument("--remote", required=True)
    s.add_parser("pull"); s.add_parser("push"); s.add_parser("status")
    a = p.parse_args()
    d = ROOT / "accounts" / a.account
    if not d.is_dir(): sys.exit(f"no account folder {d}")
    if a.cmd == "init":
        if not a.remote.startswith("https://") and not a.remote.startswith("git@"): sys.exit("remote must be an https or ssh git URL")
        (d / ".gitignore").write_text(IGNORE, encoding="utf-8")
        if not (d / ".git").exists(): git(d, "init", "-b", "main")
        if git(d, "remote", check=False).stdout.strip(): git(d, "remote", "set-url", "origin", a.remote)
        else: git(d, "remote", "add", "origin", a.remote)
        git(d, "add", "-A"); git(d, "-c", "user.name=hive", "-c", "user.email=hive@localhost", "commit", "-m", "state: first save", check=False)
        r = git(d, "push", "-u", "origin", "main", check=False)
        print("STATE REPO READY" if r.returncode == 0 else f"Saved locally. Push failed (log in to GitHub in this terminal, then run push): {r.stderr.strip()[:200]}")
    elif a.cmd == "pull":
        if not (d / ".git").exists(): sys.exit("not initialised: run init first (setup step S09)")
        r = git(d, "pull", "--rebase", "--autostash", "origin", "main", check=False)
        print("pulled" if r.returncode == 0 else f"pull failed (work continues on local state): {r.stderr.strip()[:200]}")
    elif a.cmd == "push":
        if not (d / ".git").exists(): sys.exit("not initialised: run init first (setup step S09)")
        git(d, "add", "-A")
        if git(d, "status", "--porcelain").stdout.strip():
            git(d, "-c", "user.name=hive", "-c", "user.email=hive@localhost", "commit", "-m", f"state {datetime.now():%Y-%m-%d %H:%M}")
        elif "ahead" not in git(d, "status", "-sb", check=False).stdout and git(d, "rev-parse", "--abbrev-ref", "@{u}", check=False).returncode == 0:
            print("nothing changed"); return
        r = git(d, "push", "-u", "origin", "main", check=False)
        if r.returncode != 0:                               # someone else pushed first: rebase once, then retry
            git(d, "pull", "--rebase", "origin", "main", check=False); r = git(d, "push", "origin", "main", check=False)
        print("pushed" if r.returncode == 0 else f"push failed: {r.stderr.strip()[:200]}")
    else:
        print(git(d, "status", "--short", "--branch", check=False).stdout)


if __name__ == "__main__":
    main()
