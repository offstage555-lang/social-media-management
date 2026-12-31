"""Job queue with priorities 1-6 (the platform manager's §2). The runner (smm.runner tick) calls next_jobs() for the AI jobs due
this tick, with max_parallel = the per-tick cap (3 AI runs a tick; Python jobs are never counted). There is no
board/capacity.json any more: the cap is the constant PER_TICK in smm.runner.

    python -m smm.queue next board/        (debug: reads board/queue.json if a person wrote one)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PRIORITY_NAMES = {1: "safety", 2: "blocked post", 3: "weekly pack", 4: "community", 5: "learning", 6: "improvement"}


def next_jobs(jobs: list[dict], max_parallel: int = 4, paused: bool = False) -> list[dict]:
    """Pick jobs to run now.

    - skips jobs whose input has not changed (0 tokens)
    - P1 safety jobs first; backlog ("backlog": it already waited a tick) last unless it is a timed job in its slot
      window ("timed": true), so a timed job in its hour is never behind old backlog (V3 B-M2)
    - lower priority number first; inside a priority, lower "rank" first (the runner gives first runs, retries and
      redos rank 0, so they are not starved by routine jobs), then by id
    - one job per agent
    - running jobs count against capacity
    - when paused (board/PAUSE), sending jobs ("sending": true) are skipped; research and drafts continue (D-06)
    """
    running = [j for j in jobs if j.get("status") == "running"]
    slots = max(0, max_parallel - len(running))
    busy = {j["agent"] for j in running}
    picked: list[dict] = []
    def lane(j: dict) -> int:                        # V3 B-M2/R6-M1: safety first, then the daily-update/pack (also its
        if j["priority"] == 1:                       # retry), then this hour's jobs; backlog (waited a tick) last unless
            return 0                                 # it is timed
        if j.get("protected") and not j.get("feeder"):
            return 1
        if j.get("blocker"):                         # round 8 (B R7-M2): what today's pack/update is waiting for comes
            return 1.5                               # before every unprotected job of the hour
        return 3 if j.get("backlog") and not j.get("timed") else 2
    for j in sorted((j for j in jobs if j.get("status") == "queued"), key=lambda j: (lane(j), j["priority"], j.get("rank", 1), j["id"])):
        if paused and j.get("sending"):
            continue
        if j.get("input_hash") and j.get("input_hash") == j.get("last_hash"):
            continue
        if j["agent"] in busy:
            continue
        if len(picked) >= slots:
            if j["priority"] != 1:
                continue
            j["over_cap"] = True                     # safety (P1) may pass the per-tick cap; it still counts for the day
        picked.append(j)
        busy.add(j["agent"])
    return picked


def main(argv: list[str]) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if len(argv) != 3 or argv[1] != "next":
        print(__doc__)
        return 2
    board = Path(argv[2])
    jobs = json.loads((board / "queue.json").read_text()) if (board / "queue.json").exists() else []
    for j in next_jobs(jobs, 4, (board / "PAUSE").exists()):
        print(f"P{j['priority']} {j['agent']}: {j['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
