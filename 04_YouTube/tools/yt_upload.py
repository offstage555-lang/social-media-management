#!/usr/bin/env python3
"""YouTube Data API v3 sender (fallback to Postiz, D-20 / proposed D-29) and the post-upload extras. Python only.

    python3 04_YouTube/tools/yt_upload.py --account A send-due [--dry-run]   approved uploads via videos.insert (publishAt)
    python3 04_YouTube/tools/yt_upload.py --account A extras                 captions.insert, playlistItems.insert
    python3 04_YouTube/tools/yt_upload.py --account A quota                  units used today (Pacific day)
    python3 04_YouTube/tools/yt_upload.py --account A playlists              read the channel's playlists (playlists.list) and map
                                                                             them by name (board/yt_playlists.json)

send-due runs only when the profile's platforms.youtube.sender is "api" (the runner's NEED API_SENDER); extras run for
every upload (Postiz or API) once its video id is known. Refused inside an agent run. Exit 0 ok; 3 NEED; 1 error.
"""
import argparse
import json
import os
import sys

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--now")
    ap.add_argument("cmd", choices=["send-due", "extras", "quota", "playlists"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    from smm_core import clockgate
    if clockgate.refused(a.now, "yt_upload --now", a.account):   # round 8/9: first, real clock outside fake/test mode
        return 2
    if a.cmd in ('send-due', 'extras') and not getattr(a, "dry_run", False):
        from smm_core import sendguard
        if sendguard.refused(f"yt_upload.py {a.cmd}"):
            return 2
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        print("REFUSED: agents never upload; only this Python sender does, after the owner's yes (YC-01, YC-03)")
        return 2
    from smm_core import fileio, profile
    from yt import api, uploads
    root = _common.root()
    acc = root / "accounts" / fileio.check_account(a.account)
    prof = profile.activate(acc)
    ig = acc / "youtube"
    env = fileio.read_env(acc / ".env")
    now = fileio.parse_time(a.now) if a.now else fileio.utcnow()     # the runner's clock (SMM_NOW)
    if a.cmd == "quota":
        q = api.Quota(ig).load(now)
        print(json.dumps({**q, "daily_units": api.Quota(ig).daily, "left": api.Quota(ig).left(now)}))
        return 0
    if not a.dry_run and not api.Client.ready(env):
        print("NEED YT_OAUTH: the owner signs in once in his own terminal: python3 04_YouTube/tools/yt_oauth.py --account " + a.account)
        return 3
    niche = str(prof.get("niche_pack") or "default")
    niche = None if niche in ("", "default", "none") else niche
    if a.cmd == "playlists":
        try:
            got = uploads.sync_playlists(ig, env, now)
        except (api.ApiError, api.QuotaRefused) as e:
            print(f"NEED QUOTA: {e}" if isinstance(e, api.QuotaRefused) else f"playlists not read: {e}")
            return 3 if isinstance(e, api.QuotaRefused) else 1
        for name, pid in sorted(got.items()):
            print(f"{name}\t{pid}")
        print(f"{len(got)} playlist(s) mapped by name; the owner's own answers (profile) win")
        return 0
    if a.cmd == "send-due":
        if uploads.sender(prof) != "api" and not a.dry_run:
            print("skipped: the profile's platforms.youtube.sender is not 'api' (Postiz sends, D-20)")
            return 0
        notes = uploads.send_due(ig, env, niche, now, dry=a.dry_run)
    else:
        notes = uploads.extras(ig, env, now)
    for n in notes:
        print(n)
    if any(n.startswith("NEED") for n in notes):
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
