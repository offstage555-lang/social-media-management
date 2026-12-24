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


def key(acc_dir: Path) -> bytes:
    p = Path(acc_dir) / KEY
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(secrets.token_hex(32), encoding="utf-8")
        try:
            p.chmod(0o600)
        except OSError:
            pass
    return p.read_text(encoding="utf-8").strip().encode()


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""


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
    with (acc_dir / JOURNAL).open("a", encoding="utf-8") as f:
        for p in paths:
            p = Path(p)
            try:
                rel = p.resolve().relative_to(acc_dir.resolve()).as_posix()
            except ValueError:
                continue
            sha = _sha(p)
            f.write(f"{t},{rel},{sha},{_sign(k, t, rel, sha)}\n")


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
