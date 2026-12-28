"""Owner journal: lets the sandbox tell the owner's own writes from an AI job's writes (fix B1 of the 2nd verification).

While an AI job runs (up to 30 min), CUE may record the owner's yes (smm.approve), pause, resume or clear. Those writes
touch files the sandbox protects (the ledger, board/PAUSE, runner state ...). Every such Python write appends one signed
line here; after the AI run, sandbox_verify keeps a changed protected file only if its final sha256 has a valid line
written during the run. Anything else is reverted and the run fails.

    accounts/<a>/owner_journal.csv   time, path (relative to accounts/<a>), sha256 ("" = deleted), hmac
    accounts/<a>/.owner_key          random key, created once, 0600; agents are denied Read on it and the sandbox
                                     reverts any change to it, so an agent cannot forge a line.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path

JOURNAL, KEY = "owner_journal.csv", ".owner_key"


ROTATE_BYTES = 2 * 1024 * 1024
KEEP_SECONDS = 3 * 86400


def key(acc_dir: Path) -> bytes:
    """The account's journal key. Created once with O_EXCL (two first-time writers never make two keys) and 0600
    before any byte is written; a reader never sees an empty key (it waits for the writer's fsync)."""
    p = Path(acc_dir) / KEY
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(str(p), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            fd = None
        if fd is not None:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(secrets.token_hex(32))
                f.flush()
                os.fsync(f.fileno())
    for _ in range(50):
        k = p.read_text(encoding="utf-8").strip()
        if k:
            return k.encode()
        time.sleep(0.02)
    raise OSError(f"empty journal key {p}")


def rotate(acc_dir: Path, now: float | None = None) -> None:
    """Keep the journal small: above ROTATE_BYTES, keep only the last KEEP_SECONDS of lines (a run is at most 30 min)."""
    from smm_core import fileio
    p = Path(acc_dir) / JOURNAL
    try:
        if p.stat().st_size < ROTATE_BYTES:
            return
    except OSError:
        return
    cut = (now or time.time()) - KEEP_SECONDS
    keep = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            if float(line.split(",", 1)[0]) >= cut:
                keep.append(line)
        except ValueError:
            continue
    fileio.atomic_write_text(p, "\n".join(keep) + ("\n" if keep else ""))


def _sha(p: Path) -> str:
    if not p.is_file():
        return ""
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _sign(k: bytes, t: str, rel: str, sha: str) -> str:
    return hmac.new(k, f"{t}|{rel}|{sha}".encode(), hashlib.sha256).hexdigest()


def note(acc_dir: Path, *paths: Path) -> None:
    """Record the current state of each path right after a Python (owner-side) write. Inside an AI run
    (SMM_AGENT_RUN=1, set by the runner for the agent process and its tools) nothing is signed, so a write made
    from the agent side is always reverted."""
    if not owner_env():
        return
    acc_dir = Path(acc_dir)
    k = key(acc_dir)
    t = f"{time.time():.3f}"
    lines = []
    for p in paths:
        p = Path(p)
        try:
            rel = p.resolve().relative_to(acc_dir.resolve()).as_posix()
        except ValueError:
            continue
        sha = _sha(p)
        lines.append(f"{t},{rel},{sha},{_sign(k, t, rel, sha)}\n")
    if not lines:
        return
    with (acc_dir / JOURNAL).open("a", encoding="utf-8") as f:
        f.write("".join(lines))
        f.flush()
        os.fsync(f.fileno())


def allowed(acc_dir: Path, since: float, k: bytes) -> set[tuple[str, str]]:
    """(absolute path, sha256) pairs the owner wrote since `since`, checked with the key read BEFORE the AI run."""
    acc_dir = Path(acc_dir)
    p = acc_dir / JOURNAL
    out = set()
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split(",")
        if len(parts) != 4:
            continue
        t, rel, sha, mac = parts
        try:
            if float(t) < since - 1:
                continue
        except ValueError:
            continue
        if hmac.compare_digest(mac, _sign(k, t, rel, sha)):
            out.add((str((acc_dir / rel).resolve()), sha))
    return out


def owner_env() -> bool:
    return os.environ.get("SMM_AGENT_RUN") != "1"
