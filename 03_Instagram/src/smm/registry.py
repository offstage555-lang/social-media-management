"""Error and loop registry (IG Manager §7, constitution C9).

Every failure is logged with a fingerprint (job + error type). The registry decides what happens next:
  retry    - first failure: try once more with a fix
  blocked  - same fingerprint twice: stop this job, try another route
  loop     - same fingerprint 3+ times in 7 days: freeze the job and escalate to CUE
  escalate - needs the owner (token, approval, money, legal, account warning) or is P1 safety

    board/errors.csv  columns: at, job, kind, detail, priority
"""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ["at", "job", "kind", "detail", "priority"]
OWNER_KINDS = {"token_expired", "approval_timeout", "account_warning", "money", "legal"}
LOOP_COUNT = 3
LOOP_WINDOW = timedelta(days=7)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def log(path: Path, job: str, kind: str, detail: str = "", priority: int = 3, at: datetime | None = None,
        since: datetime | None = None) -> str:
    """Log one failure and return the verdict. at: the run's time (the runner passes --now); since: ignore older rows
    (set when the IG Manager or the owner cleared the job)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"at": (at or _now()).isoformat(timespec="seconds"), "job": job, "kind": kind,
                    "detail": detail[:300], "priority": priority})
    return decide(path, job, kind, priority, now=at, since=since)


def decide(path: Path, job: str, kind: str, priority: int = 3, now: datetime | None = None, since: datetime | None = None) -> str:
    if priority == 1 or kind in OWNER_KINDS:
        return "escalate"
    now = now or _now()
    with path.open(newline="", encoding="utf-8") as f:
        hits = [r for r in csv.DictReader(f) if r["job"] == job and r["kind"] == kind]
    recent = [r for r in hits if now - datetime.fromisoformat(r["at"]) <= LOOP_WINDOW
              and (since is None or datetime.fromisoformat(r["at"]) > since)]
    if len(recent) >= LOOP_COUNT:
        return "loop"
    if len(recent) == 2:
        return "blocked"
    return "retry"
