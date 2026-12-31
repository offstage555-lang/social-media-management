"""Claude Code cloud mode (decision D-22; optional since D-24: the owner's PC is the main target, and Postiz lives on it).

A cloud session is ephemeral: the repo is cloned fresh for every scheduled run and thrown away after it. So:
  - state (accounts/<a>/ minus secrets and followers' data) is pulled from and pushed to a PRIVATE state repo by
    01_Main_Manager/setup/state_sync.py at the start and end of the task;
  - secrets come from the scheduled task's environment variables, never from git: materialize_env() writes them into
    accounts/<a>/.env (0600, git-ignored, never synced) at the start of every tick, so every tool reads them as usual;
    a per-account value wins: SMM_<ACCOUNT>__<KEY> (e.g. SMM_MYBRAND__IG_ACCESS_TOKEN) over <KEY>;
  - a secret that changes during the run (the weekly Meta token refresh) cannot be written back into the task's
    environment by code: note_secret_update() records the key NAME and the reason in board/secret_update_needed.json,
    CUE's report tells the owner, and he copies the new value (set_secret.py --show-cloud-update, in his own terminal)
    into the task settings;
  - media come from Google Drive through the Drive API or rclone (tools/drive_fetch.py), not a synced folder;
  - Postiz cannot live in a cloud session (it must keep running between runs): it runs on a server or VPS and is
    reached as an external https URL (POSTIZ_API_URL).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from smm_core import platforms

from smm_core import fileio

SECRET_ENV = ["IG_USER_ID", "IG_ACCESS_TOKEN", "IG_GRAPH_HOST", "IG_API_VERSION", "FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET",
              "POSTIZ_API_URL", "POSTIZ_API_KEY", "INPUT_SHEET_URL", "INPUT_SHEET_TOKEN", "OUTPUT_WEBHOOK_URL",
              "OUTPUT_WEBHOOK_TOKEN", "YOUTUBE_API_KEY", "GOOGLE_SERVICE_ACCOUNT_JSON", "SMM_RCLONE_REMOTE",
              "YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN",          # YouTube team (D-28): owner OAuth for collector/API sender
              "FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN", "FB_GRAPH_HOST", "FB_API_VERSION",    # Facebook team (D-34): the Page token
              # LinkedIn team (D-37): REST fallback, collector, Page comments; the host's PUBLIC signing key so the cloud
              # gate can check the host's signed yes (answering needs his own terminal: never in the cloud task, LD-03)
              "LI_MEMBER_TOKEN", "LI_MEMBER_URN", "LI_ORG_TOKEN", "LI_ORG_URN", "LI_API_VERSION", "LINKEDIN_CLIENT_ID",
              "LINKEDIN_CLIENT_SECRET", "LI_HOST_PIN_PUBKEY",
              "SMM_LEDGER_KEY"]                     # the ledger key (moved at once into ~/.config/smm/ledger/, never kept in .env)


def _su(acc_dir, pid: str | None = None) -> Path:
    """board/secret_update_needed.json of a platform's data folder (default: the active platform)."""
    pf = platforms.discover().get(pid or platforms.active_id())
    return Path(acc_dir) / (pf.data_dir if pf else (pid or platforms.active_id())) / "board" / "secret_update_needed.json"


def env_values(account: str, environ: dict | None = None) -> dict:
    """The secrets for this account from the environment (SMM_<ACCOUNT>__KEY wins over KEY). Empty values skipped."""
    e = os.environ if environ is None else environ
    pre = "SMM_" + re.sub(r"[^A-Z0-9]", "_", account.upper()) + "__"
    out = {}
    for k in SECRET_ENV:
        v = e.get(pre + k) or e.get(k)
        if v:
            out[k] = v.strip()
    return out


def materialize_env(acc, environ: dict | None = None) -> list[str]:
    """Write the environment's secrets into accounts/<a>/.env (atomic, 0600). Keys already in the file and not in the
    environment are kept (a token refreshed earlier in this session stays). Returns the key names written."""
    vals = env_values(acc.name, environ)
    if not vals:
        return []
    for pf in platforms.built():                                     # every team's note (Meta token, YouTube refresh token)
        su = _su(acc.dir, pf.id)
        d = fileio.load_json(su, {})
        if isinstance(d, dict) and d.get("env_sha"):                 # the owner put the new value into the task: done
            if all(_sha(vals.get(k, "")) != d["env_sha"].get(k) for k in d.get("keys", []) if k in d["env_sha"]):
                su.unlink(missing_ok=True)
    p = Path(acc.dir) / ".env"
    for k, v in vals.items():
        if "\n" in v or "\r" in v:
            continue
        cur = fileio.read_env(p).get(k)
        if cur != v:
            fileio.set_env_key(p, k, v)
    return sorted(vals)


def _sha(v: str) -> str:
    import hashlib
    return hashlib.sha256(v.encode()).hexdigest()[:16]


def note_secret_update(acc_dir: Path, keys: list[str], why: str, environ: dict | None = None) -> None:
    """Record that a secret changed and must be copied into the cloud task's environment (names only, never values)."""
    p = _su(acc_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    d = fileio.load_json(p, {})
    if not isinstance(d, dict):
        d = {}
    d["keys"] = sorted(set(d.get("keys", [])) | set(keys))
    d["why"] = why[:200]
    d["at"] = fileio.utcnow().isoformat(timespec="minutes")
    vals = env_values(Path(acc_dir).name, environ)
    d["env_sha"] = {k: _sha(vals.get(k, "")) for k in d["keys"]}          # hashes of the OLD values, to see the update
    fileio.atomic_write_json(p, d)


def prepare_inboxes(acc_dir: Path) -> list[str]:
    """A fresh cloud session has no media cache yet: create the drive-fetch target folders that config.json points at
    (only folders inside accounts/<a>/cache/drive/), so the inbox checks of transcribe, media and approvals see a folder
    and drive-fetch fills it in the same tick. Returns the keys created."""
    acc_dir = Path(acc_dir)
    cfg = fileio.load_config(acc_dir / platforms.active().data_dir)      # M4: relative or old-checkout paths land under this checkout
    base = (acc_dir / "cache" / "drive").resolve()
    made = []
    for k in ("video_inbox", "edited_inbox", "photo_inbox", "guest_inbox"):
        v = cfg.get(k)
        if not v or not cfg.get("drive_folders", {}).get(k):
            continue
        p = Path(v).resolve()
        if fileio.inside(p, base) and not p.is_dir():
            p.mkdir(parents=True, exist_ok=True)
            made.append(k)
    return made


def prepare(account: str, root: Path, fetch: bool = True) -> int:
    """For a CUE chat session in the cloud (the owner's approvals, pause, cancel): write .env from the task environment,
    create the media folders and fetch the Drive media, exactly as the hourly tick does before its jobs."""
    from types import SimpleNamespace
    acc_dir = Path(root) / "accounts" / fileio.check_account(account)
    keys = materialize_env(SimpleNamespace(name=account, dir=acc_dir))
    prepare_inboxes(acc_dir)
    print(f"cloud prepare: {len(keys)} secret(s) written to accounts/{account}/.env (names: {', '.join(keys) or 'none'})")
    if not fetch:
        return 0
    import subprocess
    import sys
    tool = platforms.active().path("tools_dir") / "drive_fetch.py"      # the code's own copy; data under SMM_ROOT
    r = subprocess.run([sys.executable, str(tool), "--account", account, "--max-age-days", "14"],
                       capture_output=True, text=True, timeout=3600, env=dict(os.environ, SMM_ROOT=str(root)))
    print((r.stdout + r.stderr).strip()[-400:])
    return 0 if r.returncode in (0, 3) else r.returncode


if __name__ == "__main__":
    import argparse
    import sys
    ap = argparse.ArgumentParser(prog="smm.cloud", description="Cloud session prelude for CUE chat sessions (D-22).")
    ap.add_argument("cmd", choices=["prepare"])
    ap.add_argument("--account", required=True)
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[3])
    sys.exit(prepare(a.account, root, fetch=not a.no_fetch))
