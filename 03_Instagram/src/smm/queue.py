"""Job queue with priorities 1-6 and a capacity limit (IG Manager §2).

board/queue.json   [{"id", "agent", "priority", "input_hash", "last_hash", "status"}]
board/capacity.json {"max_parallel": 4}

    python -m smm.queue next board/
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PRIORITY_NAMES = {1: "safety", 2: "blocked post", 3: "weekly pack", 4: "community", 5: "learning", 6: "improvement"}


def next_jobs(jobs: list[dict], max_parallel: int = 4, paused: bool = False) -> list[dict]:
    """Pick jobs to run now.

    - skips jobs whose input has not changed (0 tokens)
    - one job per agent
    - running jobs count against capacity
    - when paused (board/PAUSE), only priority 1 runs
    """
    running = [j for j in jobs if j.get("status") == "running"]
    slots = max(0, max_parallel - len(running))
    busy = {j["agent"] for j in running}
    picked: list[dict] = []
    for j in sorted((j for j in jobs if j.get("status") == "queued"), key=lambda j: (j["priority"], j["id"])):
        if paused and j["priority"] != 1:
            continue
        if j.get("input_hash") and j.get("input_hash") == j.get("last_hash"):
            continue
        if j["agent"] in busy:
            continue
        if len(picked) >= slots and j["priority"] != 1:
            continue
        picked.append(j)
        busy.add(j["agent"])
    return picked


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] != "next":
        print(__doc__)
        return 2
    board = Path(argv[2])
    jobs = json.loads((board / "queue.json").read_text()) if (board / "queue.json").exists() else []
    cap = json.loads((board / "capacity.json").read_text()) if (board / "capacity.json").exists() else {}
    for j in next_jobs(jobs, cap.get("max_parallel", 4), (board / "PAUSE").exists()):
        print(f"P{j['priority']} {j['agent']}: {j['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
