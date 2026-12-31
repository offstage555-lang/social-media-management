#!/usr/bin/env python3
"""The LinkedIn REST API fallback sender (li.sender; LD-04): only posts whose route is "api" (post_check.route).

    python3 06_LinkedIn/tools/li_publish_api.py --account A send-due [--dry-run]    the hourly job api-publish
    python3 06_LinkedIn/tools/li_publish_api.py --account A status                  the send log and what is stuck

Never two senders for one post (D-37): Postiz sends route "postiz", this tool route "api", the owner route "hand".
"""
import argparse
import sys

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["send-due", "status"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    from smm_core import clockgate
    if clockgate.refused(a.now, "li_publish_api --now", a.account):         # round 9: real clock only outside fake/test mode
        return 2
    if a.cmd in ('send-due',) and not getattr(a, "dry_run", False):
        from smm_core import sendguard
        if sendguard.refused(f"li_publish_api.py {a.cmd}"):
            return 2
    from smm_core import fileio, niche, profile
    from li import sender
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    li = root / "accounts" / acc / "linkedin"
    if a.cmd == "status":
        for r in sender.latest(li).values():
            print(f"{r.get('status'):8} {r.get('author', '').upper():4} {r.get('kind', ''):11} {r.get('scheduled_at', '')}  {r.get('path')}  {r.get('object_id', '')}")
        for s in sender.stuck(li):
            print("STUCK", s)
        return 0
    now = fileio.parse_time(a.now) if a.now else None
    for n in sender.send_due(root, acc, niche.active_id(), now, dry=a.dry_run):
        print(n)
    print("DONE api-publish")
    return 0


if __name__ == "__main__":
    sys.exit(main())
