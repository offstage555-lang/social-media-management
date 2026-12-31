#!/usr/bin/env python3
"""Collab invites to a guest's Page, only with the guest's recorded permission (fb.collab; FC-10, D-10).

    python3 05_Facebook/tools/fb_collab.py --account A send-due [--dry-run]   the hourly job collab-invite
    python3 05_Facebook/tools/fb_collab.py --account A status                 what waits and why
"""
import argparse
import sys

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["send-due", "status"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd in ('send-due',) and not getattr(a, "dry_run", False):
        from smm_core import sendguard
        if sendguard.refused(f"fb_collab.py {a.cmd}"):
            return 2
    from smm_core import fileio, profile
    from fb import collab
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    fb = root / "accounts" / acc / "facebook"
    if a.cmd == "status":
        for w in collab.wanted(fb):
            print(f"{w['post']}: Page {w['page_id']} permission={w['permission'] or 'not asked'} live={'yes' if w['video_id'] else 'no'}")
        return 0
    r = collab.send_due(root, acc, dry_run=a.dry_run)
    print(f"{'DRY RUN: would send' if a.dry_run else 'SENT'} {r['sent']} Collab invite(s)")
    for s in r["skipped"]:
        print("SKIP", s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
