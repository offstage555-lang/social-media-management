#!/usr/bin/env python3
"""State sync (owner clause C-63, decision D-22). Each account's working state (ledger, logs, knowledge, outputs) lives in
its OWN PRIVATE git repo, so a Claude Code cloud task (ephemeral) or a new computer picks up where the last run stopped.

  python3 01_Main_Manager/setup/state_sync.py --account A init --remote https://github.com/<you>/<A>-state.git
  python3 01_Main_Manager/setup/state_sync.py --account A pull      (before a run)
  python3 01_Main_Manager/setup/state_sync.py --account A push      (after a run; only when something changed)
  python3 01_Main_Manager/setup/state_sync.py --account A status

Never synced (accounts/A/.gitignore, rewritten on every init/pull/push): every .env* file and *.tmp file, the owner key and
journal, caches, media, logs, and other people's personal data (community/ comments and DMs, leads/); only the id-only
community/sent.csv (never send twice) and collect_state.json go. SMM_STATE_SYNC_COMMUNITY=1 opts in to the drafts.
Before init and push the remote must be PRIVATE: checked with `gh repo view --json visibility` (GitHub) when gh is
there; SMM_STATE_PRIVATE_OK=1 confirms it by hand for other hosts. Every git call has a timeout and never opens a
credential prompt (GIT_TERMINAL_PROMPT=0), so the hourly run cannot hang; a failed rebase is aborted and reported.
Standard library only; works on macOS, Linux, Windows and in the Claude Code cloud.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("SMM_ROOT") or os.environ.get("HIVE_ROOT") or Path(__file__).resolve().parents[2])   # repo root
sys.path.insert(0, str(ROOT / "03_Instagram" / "src"))
from smm import fileio  # noqa: E402

IGNORE = """# written by state_sync.py: never commit secrets, followers' data or bulky caches (C-63, C8)
.env
.env*
*.env
*.tmp
*.tmp.*
.*.tmp
.owner_key
owner_journal.csv
owner_requests.csv*
cache/
**/cache/
**/media/
**/inputs/
**/community/*
!**/community/sent.csv
!**/community/collect_state.json
**/leads/
**/leads*.csv
**/board/tick.lock*
**/board/media_cache.json
**/data/IG_profile.json
**/data/IG_audience.csv
**/data/IG_online_followers.csv
**/logs/
*.mp4
*.mov
*.m4v
*.wav
*.mp3
"""
TIMEOUT = 120


def git(d, *args, check=True, timeout=TIMEOUT):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="echo")
    try:
        r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        r = subprocess.CompletedProcess(args, 124, "", f"git {' '.join(args[:2])} timed out after {timeout} s")
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def private_ok(remote):
    """True when the remote is known to be private. GitHub: asked with gh; other hosts: SMM_STATE_PRIVATE_OK=1."""
    if os.environ.get("SMM_STATE_PRIVATE_OK") == "1" or (remote or "").startswith("file://"):
        return True                          # a file:// remote is a folder on this machine or a mounted private disk
    m = re.match(r"^(?:https://github\.com/|git@github\.com:)([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", remote or "")
    if not m or not shutil.which("gh"):
        return False
    try:
        r = subprocess.run(["gh", "repo", "view", f"{m.group(1)}/{m.group(2)}", "--json", "visibility", "-q", ".visibility"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0 and r.stdout.strip().upper() == "PRIVATE"


def write_ignore(d):
    """SMM_STATE_SYNC_COMMUNITY=1 (the owner's choice, private repo only) also syncs comment/DM drafts and the collected
    text, which the Claude Code cloud needs to draft and send replies across sessions. Off by default (C8)."""
    text = IGNORE
    if os.environ.get("SMM_STATE_SYNC_COMMUNITY") == "1":
        text = text.replace("**/community/*\n", "").replace("!**/community/sent.csv\n", "").replace("!**/community/collect_state.json\n", "")
    fileio.atomic_write_text(d / ".gitignore", text)


def untrack_ignored(d):
    """Files an older .gitignore let in (DMs, .env.tmp ...) are removed from the index (kept on disk)."""
    r = git(d, "ls-files", "-ci", "--exclude-standard", check=False)
    files = [f for f in r.stdout.splitlines() if f.strip()]
    if files:
        git(d, "rm", "--cached", "-q", "--", *files, check=False)
    return files


def remote_of(d):
    return git(d, "remote", "get-url", "origin", check=False).stdout.strip()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account", required=True)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("init")
    x.add_argument("--remote", required=True)
    s.add_parser("pull")
    s.add_parser("push")
    s.add_parser("status")
    a = p.parse_args(argv)
    try:
        fileio.check_account(a.account)
    except fileio.BadName as e:
        sys.exit(str(e))
    d = ROOT / "accounts" / a.account
    if a.cmd == "init":
        if not a.remote.startswith(("https://", "git@", "file://")):
            sys.exit("remote must be an https, ssh or file:// git URL")
        if not private_ok(a.remote):
            sys.exit("REFUSED: the state repo must be PRIVATE (it holds the approval ledger and account data). "
                     "GitHub: make it private (gh repo create <name> --private), log in to gh; other hosts: set SMM_STATE_PRIVATE_OK=1")
        d.mkdir(parents=True, exist_ok=True)
        write_ignore(d)
        if not (d / ".git").exists():
            git(d, "init", "-b", "main")
        if git(d, "remote", check=False).stdout.strip():
            git(d, "remote", "set-url", "origin", a.remote)
        else:
            git(d, "remote", "add", "origin", a.remote)
        untrack_ignored(d)
        git(d, "add", "-A")
        git(d, "-c", "user.name=smm", "-c", "user.email=smm@localhost", "commit", "-q", "-m", "state: first save", check=False)
        r = git(d, "push", "-u", "origin", "main", check=False)
        print("STATE REPO READY" if r.returncode == 0 else f"Saved locally. Push failed (log in to GitHub in this terminal, then run push): {r.stderr.strip()[:200]}")
        return 0
    if not d.is_dir():
        sys.exit(f"no account folder {d}")
    if not (d / ".git").exists():
        sys.exit("not initialised: run init first (INSTALL_GUIDE.md, Deploy targets)")
    write_ignore(d)
    if a.cmd == "pull":
        r = git(d, "pull", "--rebase", "--autostash", "origin", "main", check=False)
        if r.returncode != 0 and ((d / ".git" / "rebase-merge").exists() or (d / ".git" / "rebase-apply").exists()):
            git(d, "rebase", "--abort", check=False)
            print(f"PULL CONFLICT: rebase aborted, local state kept (fix by hand: git -C accounts/{a.account} status)")
            return 1
        print("pulled" if r.returncode == 0 else f"pull failed (work continues on local state): {r.stderr.strip()[:200]}")
        return 0
    if a.cmd == "push":
        if not private_ok(remote_of(d)):
            print("REFUSED: push only to a private state repo (gh repo view ... visibility, or SMM_STATE_PRIVATE_OK=1)")
            return 1
        gone = untrack_ignored(d)
        git(d, "add", "-A")
        if git(d, "status", "--porcelain").stdout.strip():
            git(d, "-c", "user.name=smm", "-c", "user.email=smm@localhost", "commit", "-q", "-m",
                f"state {datetime.now():%Y-%m-%d %H:%M}" + (f" (untracked {len(gone)} ignored file(s))" if gone else ""))
        elif "ahead" not in git(d, "status", "-sb", check=False).stdout and git(d, "rev-parse", "--abbrev-ref", "@{u}", check=False).returncode == 0:
            print("nothing changed")
            return 0
        r = git(d, "push", "-u", "origin", "main", check=False)
        if r.returncode != 0:                               # someone else pushed first: rebase once, then retry
            rb = git(d, "pull", "--rebase", "origin", "main", check=False)
            if rb.returncode != 0:
                git(d, "rebase", "--abort", check=False)
                print(f"PUSH CONFLICT: rebase aborted; local state kept, nothing lost: {rb.stderr.strip()[:160]}")
                return 1
            r = git(d, "push", "origin", "main", check=False)
        print("pushed" if r.returncode == 0 else f"push failed: {r.stderr.strip()[:200]}")
        return 0 if r.returncode == 0 else 1
    print(git(d, "status", "--short", "--branch", check=False).stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
