#!/usr/bin/env python3
"""The Graph API fallback sender (fb.sender; FD-07): only when the profile's platforms.facebook.sender is "api".

    python3 05_Facebook/tools/fb_publish_api.py --account A send-due [--dry-run]    the hourly job api-publish
    python3 05_Facebook/tools/fb_publish_api.py --account A status                  the send log and what is stuck

Never both senders: publish-due (Postiz) runs only for sender postiz, this job only for sender api (NEEDS).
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
    if clockgate.refused(a.now, "fb_publish_api --now", a.account):         # round 9: real clock only outside fake/test mode
        return 2
    if a.cmd in ('send-due',) and not getattr(a, "dry_run", False):
        from smm_core import sendguard
        if sendguard.refused(f"fb_publish_api.py {a.cmd}"):
            return 2
    from smm_core import fileio, niche, profile
    from fb import sender
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    fb = root / "accounts" / acc / "facebook"
    if a.cmd == "status":
        for r in sender.latest(fb).values():
            print(f"{r.get('status'):8} {r.get('kind', ''):6} {r.get('scheduled_at', '')}  {r.get('path')}  {r.get('object_id', '')}")
        for s in sender.stuck(fb):
            print("STUCK", s)
        return 0
    if str(profile.get(profile.current(), "platforms.facebook.sender", "postiz") or "postiz").lower() != "api":
        print("SKIP: the profile's platforms.facebook.sender is postiz (the default): Postiz sends (publish-due)")
        return 0
    now = fileio.parse_time(a.now) if a.now else None
    for n in sender.send_due(root, acc, niche.active_id(), now, dry=a.dry_run):
        print(n)
    print("DONE api-publish")
    return 0


if __name__ == "__main__":
    sys.exit(main())
