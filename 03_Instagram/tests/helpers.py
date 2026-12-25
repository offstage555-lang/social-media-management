"""Test helpers (moved out of src/smm: production code never writes a yes without smm.approval.decide)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from smm import approval


def record(ledger: Path, post: Path, approved_by: str, kind: str = "post", now: datetime | None = None,
           media_sha256: str = "") -> str:
    """Write a yes for one file straight into the ledger (tests only)."""
    ig = Path(ledger).parent.parent
    digest = approval.file_hash(post)
    t = approval._now(now)
    valid = approval.VALID_FOR.get(kind, approval.VALID_FOR["post"])
    approval._write(ig, {"at": t.isoformat(timespec="seconds"), "id": approval.make_id(kind, digest), "kind": kind,
                         "path": approval._rel(ig, post), "sha256": digest, "media_sha256": media_sha256, "decision": "yes",
                         "by": approved_by, "expires_at": (t + valid).isoformat(timespec="seconds")})
    return digest


def is_approved(ledger_or_ig: Path, post: Path, now: datetime | None = None) -> bool:
    p = Path(ledger_or_ig)
    ig = p.parent.parent if p.suffix == ".csv" else p
    return approval.valid_yes(ig, approval.file_hash(post), now) is not None
