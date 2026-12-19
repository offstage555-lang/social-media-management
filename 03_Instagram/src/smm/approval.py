"""Approval ledger (constitution C1).

The owner approves one exact version of a post. We store the sha256 of that file. The publisher
refuses anything whose current hash is not in the ledger, so an edit after approval needs a new yes.

Ledger: accounts/<account>/board/approvals.csv  (columns: sha256, path, approved_at, approved_by)
"""
from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["sha256", "path", "approved_at", "approved_by"]


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(ledger: Path, post: Path, approved_by: str) -> str:
    """Write an approval. Called only from the owner's own action (sheet tick or CLI), never by an agent."""
    digest = file_hash(post)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    new = not ledger.exists()
    with ledger.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({
            "sha256": digest,
            "path": str(post),
            "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "approved_by": approved_by,
        })
    return digest


def is_approved(ledger: Path, post: Path) -> bool:
    if not ledger.exists():
        return False
    digest = file_hash(post)
    with ledger.open(newline="", encoding="utf-8") as f:
        return any(row["sha256"] == digest for row in csv.DictReader(f))
