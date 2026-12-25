#!/usr/bin/env python3
"""Fetch the owner's Drive INPUT folders into the account's local cache (Claude Code cloud and servers, D-21/D-22).

    python3 03_Instagram/tools/drive_fetch.py --account A [--max-age-days 60]

There is no Drive for Desktop in a cloud session or on a server. This job copies new and changed files from Drive into
accounts/A/cache/drive/<inbox>/ and points config.json video_inbox / edited_inbox / photo_inbox at those folders, so
every other tool (transcribe, media_frames, the publisher's sha256 check, the Postiz upload) works unchanged.

Sources, in config.json "drive_folders" (one per inbox):
  rclone   SMM_RCLONE_REMOTE set (e.g. "gdrive"), folders as paths: {"video_inbox": "OFFSTAGE/INPUT/01_VIDEO", ...}
           runs `rclone copy <remote>:<path> <cache> --max-age <n>d` (rclone does the change detection)
  api      GOOGLE_SERVICE_ACCOUNT_JSON (the JSON itself or a path to it; share the INPUT folders with the service
           account's e-mail, read only), folders as Drive folder ids: {"video_inbox": "1AbC...", ...}
           lists each folder with the Drive API v3 (google-api-python-client) and downloads files whose md5 changed
  fake     SMM_DRIVE_FAKE_DIR=<folder> (tests and dry runs): <folder>/<inbox key>/ plays the Drive folder
A file is copied to a temp name and renamed when complete: a tool never sees half a video. Files older than
--max-age-days are not fetched (the cache stays small); nothing in Drive is ever changed. SMM_OFFLINE=1: no network.
Exit 0 done, 3 NEED (no source configured), 1 + RETRY (network).
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import fileio  # noqa: E402

INBOXES = ("video_inbox", "edited_inbox", "photo_inbox")


def md5(f):
    h = hashlib.md5()  # noqa: S324 - Drive reports md5Checksum; used only to compare, never for security
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_fake(src_root, key, dest, max_age, state):
    src = Path(src_root) / key
    n = 0
    cut = datetime.now().timestamp() - max_age * 86400
    for f in sorted(src.iterdir()) if src.is_dir() else []:
        if not f.is_file() or f.stat().st_mtime < cut:
            continue
        sig = f"{f.stat().st_size}:{f.stat().st_mtime_ns}"
        if state.get(f"{key}/{f.name}") == sig and (dest / f.name).exists():
            continue
        tmp = dest / f".{f.name}.part"
        shutil.copy2(f, tmp)
        os.replace(tmp, dest / f.name)
        state[f"{key}/{f.name}"] = sig
        n += 1
    return n


def fetch_rclone(remote, path, dest, max_age):
    if not shutil.which("rclone"):
        print("NEED RCLONE: rclone is not installed (python3 install.py installs it on Linux; INSTALL_GUIDE.md)")
        sys.exit(3)
    r = subprocess.run(["rclone", "copy", f"{remote}:{path}", str(dest), "--max-age", f"{max_age}d", "--stats-one-line", "-v"],
                       capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        print(f"RETRY: rclone copy failed: {(r.stderr or r.stdout).strip()[-200:]}")
        sys.exit(1)
    return sum(1 for ln in r.stderr.splitlines() if ": Copied" in ln)


def _creds(raw):
    from google.oauth2 import service_account
    info = json.loads(Path(raw).read_text(encoding="utf-8")) if not raw.strip().startswith("{") else json.loads(raw)
    return service_account.Credentials.from_service_account_info(info, scopes=["https://www.googleapis.com/auth/drive.readonly"])


def _keep_drive_time(path, modified):
    """The local copy keeps Drive's modifiedTime (rclone and the fake backend keep it too): transcribe's "still syncing"
    check and every size/mtime cache then see the file's real age, not the download time of this session."""
    if not modified:
        return
    try:
        ts = datetime.fromisoformat(str(modified).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return
    os.utime(path, (ts, ts))


def fetch_api(raw_creds, folder_id, key, dest, max_age, state):
    try:
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaIoBaseDownload
    except ImportError:
        print("NEED GOOGLE_API_CLIENT: pip install google-api-python-client google-auth (python3 install.py does it)")
        sys.exit(3)
    svc = build("drive", "v3", credentials=_creds(raw_creds), cache_discovery=False)
    since = (datetime.now(timezone.utc) - timedelta(days=max_age)).strftime("%Y-%m-%dT%H:%M:%S")
    q = f"'{folder_id}' in parents and trashed = false and mimeType != 'application/vnd.google-apps.folder' and modifiedTime > '{since}'"
    n, token = 0, None
    while True:
        res = svc.files().list(q=q, fields="nextPageToken, files(id, name, md5Checksum, size, modifiedTime)",
                               pageSize=200, pageToken=token, supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
        for f in res.get("files", []):
            name = Path(f["name"]).name
            if not name or name.startswith("."):
                continue
            target = dest / name
            if state.get(f"{key}/{f['id']}") == f.get("md5Checksum") and target.exists():
                continue
            tmp = dest / f".{name}.part"
            with io.FileIO(tmp, "wb") as fh:
                dl = MediaIoBaseDownload(fh, svc.files().get_media(fileId=f["id"], supportsAllDrives=True), chunksize=8 << 20)
                done = False
                while not done:
                    _, done = dl.next_chunk()
            if f.get("md5Checksum") and md5(tmp) != f["md5Checksum"]:
                tmp.unlink(missing_ok=True)
                print(f"WARN: {name}: download incomplete (md5 differs); retried next run")
                continue
            _keep_drive_time(tmp, f.get("modifiedTime"))
            os.replace(tmp, target)
            state[f"{key}/{f['id']}"] = f.get("md5Checksum", "")
            n += 1
        token = res.get("nextPageToken")
        if not token:
            return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--max-age-days", type=int, default=60)
    a = ap.parse_args(argv)
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    acc = root / "accounts" / fileio.check_account(a.account)
    ig = acc / "instagram"
    env = fileio.read_env(acc / ".env")
    cfgp = ig / "config.json"
    cfg = fileio.load_json(cfgp, {})
    folders = cfg.get("drive_folders") or {}
    fake = os.environ.get("SMM_DRIVE_FAKE_DIR")
    remote = env.get("SMM_RCLONE_REMOTE") or os.environ.get("SMM_RCLONE_REMOTE")
    creds = env.get("GOOGLE_SERVICE_ACCOUNT_JSON") or os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not fake and not folders:
        print("NEED DRIVE_FOLDERS: config.json 'drive_folders' is empty (setup writes it: Drive folder ids or rclone paths)")
        return 3
    if not fake and not (remote or creds):
        print("NEED DRIVE_API: set GOOGLE_SERVICE_ACCOUNT_JSON (service account, folders shared with it) or SMM_RCLONE_REMOTE")
        return 3
    if not fake and os.environ.get("SMM_OFFLINE") == "1":
        print("RETRY: offline (SMM_OFFLINE=1): nothing fetched")
        return 0
    cache = acc / "cache" / "drive"
    statep = cache / "state.json"
    state = fileio.load_json(statep, {})
    total, upd = 0, {}
    for key in INBOXES:
        if not fake and not folders.get(key):
            continue
        dest = cache / key
        dest.mkdir(parents=True, exist_ok=True)
        try:
            if fake:
                total += fetch_fake(fake, key, dest, a.max_age_days, state)
            elif remote:
                total += fetch_rclone(remote, folders[key], dest, a.max_age_days)
            else:
                total += fetch_api(creds, folders[key], key, dest, a.max_age_days, state)
        except (OSError, ValueError) as e:
            fileio.atomic_write_json(statep, state)
            print(f"RETRY: {key}: {type(e).__name__}: {str(e)[:150]}")
            return 1
        rel = dest.relative_to(acc).as_posix()             # M4: relative to accounts/<a>/, resolved at read time
        if cfg.get(key) != rel:
            upd[key] = rel
    fileio.atomic_write_json(statep, state)
    if upd:
        cfg.update(upd)
        fileio.atomic_write_json(cfgp, cfg)
    print(f"DONE: {total} new or changed file(s) from Drive into {cache.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
