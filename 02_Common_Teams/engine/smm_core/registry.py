"""Error and loop registry (the platform manager's §7, constitution C9).

Every failure is logged with a fingerprint (job + error type). The registry decides what happens next:
  retry    - first failure: try once more with a fix
  blocked  - same fingerprint twice: stop this job, try another route
  loop     - same fingerprint 3+ times in 7 days: freeze the job and escalate to CUE
  escalate - needs the owner (token, approval, money, legal, account warning) or is P1 safety

    board/errors.csv  columns: at, job, kind, detail, priority
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio

FIELDS = ["at", "job", "kind", "detail", "priority"]
OWNER_KINDS = {"token_expired", "approval_timeout", "account_warning", "money", "legal"}
LOOP_COUNT = 3
LOOP_WINDOW = timedelta(days=7)
KEEP = timedelta(days=30)
PRUNE_BYTES = 512 * 1024


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _at(v: str) -> datetime | None:
    return fileio.parse_time(v, timezone.utc)          # naive = UTC; unreadable = None (never a TypeError)


def log(path: Path, job: str, kind: str, detail: str = "", priority: int = 3, at: datetime | None = None,
        since: datetime | None = None) -> str:
    """Log one failure and return the verdict. at: the run's time (the runner passes --now); since: ignore older rows
    (set when the platform manager or the owner cleared the job)."""
    fileio.append_row(path, FIELDS, {"at": (at or _now()).isoformat(timespec="seconds"), "job": job, "kind": kind,
                                     "detail": detail[:300], "priority": priority})
    prune(path, at or _now())
    return decide(path, job, kind, priority, now=at, since=since)


def prune(path: Path, now: datetime) -> None:
    """Drop rows older than 30 days once the file is big (the loop rule looks back 7 days)."""
    try:
        if path.stat().st_size < PRUNE_BYTES:
            return
    except OSError:
        return
    keep = [r for r in fileio.read_rows(path) if (_at(r.get("at", "")) or now) >= now - KEEP]
    fileio.write_rows(path, FIELDS, keep)


def decide(path: Path, job: str, kind: str, priority: int = 3, now: datetime | None = None, since: datetime | None = None) -> str:
    if priority == 1 or kind in OWNER_KINDS:
        return "escalate"
    now = now or _now()
    recent = 0
    for r in fileio.read_rows(path):
        if r.get("job") != job or r.get("kind") != kind:
            continue
        t = _at(r.get("at", ""))
        if t is None or now - t > LOOP_WINDOW or (since is not None and t <= since):
            continue
        recent += 1
    if recent >= LOOP_COUNT:
        return "loop"
    if recent == 2:
        return "blocked"
    return "retry"
