"""Publisher: the only code that sends anything out (constitution C1, C2).

Guards, in order:
  1. the post passes the checker;
  2. the exact file version is in the approval ledger;
  3. it has not been sent before (published.csv);
  4. default mode is the Buffer *queue*: Buffer posts it at the calendar slot (owner decision D-14:
     the owner approves; the system schedules and posts; the owner never presses publish).

Phase 1 status: guards are real; the Buffer call is a stub that returns what it would send.
Wire the real call after checking Buffer's current API docs.

    python -m smm.publisher accounts/<account> pack/<week>/post_1.md [--dry-run]
"""
from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

from smm import approval, checker


@dataclass
class Result:
    ok: bool
    reason: str
    payload: dict | None = None


def already_sent(account: Path, digest: str) -> bool:
    log = account / "board" / "published.csv"
    if not log.exists():
        return False
    with log.open(newline="", encoding="utf-8") as f:
        return any(row.get("sha256") == digest for row in csv.DictReader(f))


def prepare(account: Path, post: Path) -> Result:
    text = post.read_text(encoding="utf-8")
    problems = checker.check(text)
    if problems:
        return Result(False, "checker failed: " + "; ".join(problems))
    if not approval.is_approved(account / "board" / "approvals.csv", post):
        return Result(False, "not approved: this exact version has no owner yes (C1)")
    digest = approval.file_hash(post)
    if already_sent(account, digest):
        return Result(False, "already sent")
    s = checker.sections(text)
    return Result(True, "ready", {"mode": "queue", "caption": s.get("Caption", ""), "sha256": digest})


def send_to_buffer_queue(payload: dict) -> Result:  # pragma: no cover - network
    raise NotImplementedError("Buffer call not wired yet (roadmap phase 1)")


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    account, post = Path(argv[1]), Path(argv[1]) / argv[2]
    r = prepare(account, post)
    print(("READY" if r.ok else "BLOCKED") + f": {r.reason}")
    if not r.ok:
        return 1
    if "--dry-run" in argv:
        print(r.payload)
        return 0
    send_to_buffer_queue(r.payload)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
