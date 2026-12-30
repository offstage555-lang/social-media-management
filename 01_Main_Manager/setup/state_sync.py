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

Two writers at once (H1: a CUE chat session recording the owner's yes and the hourly tick) never lose rows: the state repo
gets a .gitattributes with `*.csv merge=union` (ledgers and logs are append-only) and `*.json merge=smm-json` (a key-wise
3-way merge done by this file: `state_sync.py merge-json %O %A %B`; runner_state.json, queues, caches). A push that meets
someone else's push pulls with these drivers and retries up to 3 times; if it still fails it exits 1 and writes
instagram/board/sync_conflict.json, which the CUE report shows under Problems (nothing is thrown away silently).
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
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "02_Common_Teams" / "engine"))   # the code, wherever SMM_ROOT is
from smm_core import fileio  # noqa: E402

IGNORE = """# written by state_sync.py: never commit secrets, followers' data or bulky caches (C-63, C8)
.env
.env*
*.env
*.tmp
*.tmp.*
.*.tmp
.owner_key
**/board/li_host_pin.json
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
ATTRS = """# written by state_sync.py (H1): append-only CSV ledgers/logs merge as a union; JSON state merges key by key
*.csv merge=union
*.json merge=smm-json
"""
PUSH_TRIES = 3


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


def write_attrs(d):
    """.gitattributes plus the merge driver in .git/config (a fresh cloud clone has no driver: set it on every call)."""
    fileio.atomic_write_text(d / ".gitattributes", ATTRS)
    if (d / ".git").exists():
        me = Path(__file__).resolve().as_posix()
        git(d, "config", "merge.smm-json.name", "smm key-wise JSON merge", check=False)
        git(d, "config", "merge.smm-json.driver", f'"{Path(sys.executable).as_posix()}" "{me}" merge-json %O %A %B', check=False)


def _merge(base, ours, theirs):
    """3-way merge of JSON values: a side that did not change gives way; dicts merge per key; lists keep both sides'
    items (order of ours first); when both changed a scalar, the newer tick wins (ours: the side being written)."""
    if ours == theirs:
        return ours
    if theirs == base:
        return ours
    if ours == base:
        return theirs
    if isinstance(ours, dict) and isinstance(theirs, dict):
        b = base if isinstance(base, dict) else {}
        out = {}
        for k in list(ours) + [k for k in theirs if k not in ours]:
            if k in ours and k in theirs:
                out[k] = _merge(b.get(k), ours[k], theirs[k])
            elif k in ours:
                if k in b and b[k] == ours[k]:
                    continue                                # theirs deleted it and we did not touch it
                out[k] = ours[k]
            else:
                if k in b and b[k] == theirs[k]:
                    continue                                # we deleted it
                out[k] = theirs[k]
        return out
    if isinstance(ours, list) and isinstance(theirs, list):
        out = list(ours)
        out += [x for x in theirs if x not in out]
        return out
    if isinstance(ours, str) and isinstance(theirs, str) and re.match(r"\d{4}-\d{2}-\d{2}T", ours) and re.match(r"\d{4}-\d{2}-\d{2}T", theirs):
        return max(ours, theirs)                            # two timestamps: the later one
    return ours


def merge_json(base_f, ours_f, theirs_f) -> int:
    """git merge driver: writes the merged JSON into ours_f (%A). Exit 1 (conflict) only if a side is not JSON."""
    import json

    def load(f):
        try:
            t = Path(f).read_text(encoding="utf-8")
            return json.loads(t) if t.strip() else None
        except (OSError, ValueError):
            raise SystemExit(1) from None
    b, o, t = load(base_f), load(ours_f), load(theirs_f)
    m = _merge(b, o, t)
    Path(ours_f).write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


def _conflict_note(d, msg):
    b = d / "instagram" / "board"
    if b.is_dir():
        fileio.atomic_write_json(b / "sync_conflict.json", {"at": datetime.now().isoformat(timespec="minutes"), "why": msg[:300]})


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
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["merge-json"] and len(argv) == 4:
        return merge_json(*argv[1:])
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
        write_attrs(d)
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
    write_attrs(d)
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
        tries = 0
        while r.returncode != 0 and tries < PUSH_TRIES:      # someone else pushed first: pull with the merge drivers, retry
            tries += 1
            rb = git(d, "pull", "--rebase", "origin", "main", check=False)
            if rb.returncode != 0:
                git(d, "rebase", "--abort", check=False)
                rb = git(d, "pull", "--no-rebase", "--no-edit", "origin", "main", check=False)     # a real merge, same drivers
                if rb.returncode != 0:
                    git(d, "merge", "--abort", check=False)
                    continue
            r = git(d, "push", "-u", "origin", "main", check=False)
        if r.returncode != 0:
            msg = f"PUSH CONFLICT after {tries} tries: state kept in this checkout only; {(r.stderr or '').strip()[:160]}"
            _conflict_note(d, msg)
            print(msg)
            return 1
        (d / "instagram" / "board" / "sync_conflict.json").unlink(missing_ok=True)
        print("pushed")
        return 0
    print(git(d, "status", "--short", "--branch", check=False).stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
