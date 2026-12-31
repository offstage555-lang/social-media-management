#!/usr/bin/env python3
"""Posts the owner publishes by hand (li.hand; D-37, LD-04, LD-07): the newsletter, polls without an API sender, Page
posts while the Page has no working sender.

    python3 06_LinkedIn/tools/li_hand.py --account A due [--dry-run]    the hourly job hand-due (lists them for CUE)
    python3 06_LinkedIn/tools/li_hand.py --account A status             what waits for the owner (LQ-hand-...)

Nothing is sent: the post gets its slot, CUE's To do shows the exact file, and the owner answers posted or drop.
"""
import argparse
import sys

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["due", "status"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    from smm_core import clockgate
    if clockgate.refused(a.now, "li_hand --now", a.account):         # round 9: real clock only outside fake/test mode
        return 2
    from smm_core import fileio, niche, profile
    from li import hand
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    li = root / "accounts" / acc / "linkedin"
    if a.cmd == "status":
        for h in hand.waiting(li):
            print(f"{h['qid']}  {h['author'].upper()} {h['kind']} at {h['scheduled_at'][:16]}  {h['path']}")
        return 0
    now = fileio.parse_time(a.now) if a.now else None
    for n in hand.due(root, acc, niche.active_id(), now, dry=a.dry_run):
        print(n)
    print("DONE hand-due")
    return 0


if __name__ == "__main__":
    sys.exit(main())
