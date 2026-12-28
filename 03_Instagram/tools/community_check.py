#!/usr/bin/env python3
"""community_check.py — the gate on comment and DM reply drafts before the owner sees them (no AI, no network).

    python3 03_Instagram/tools/community_check.py --file accounts/<a>/instagram/community/IG_comment-drafts_<date>_<HHMM>.md [--niche <pack id>]

Format and rules: src/smm/community.py. Every draft has a kind, a target and a template ID; at most 300 characters;
no links or "link in bio", no prices or discounts, no password or payment asks, no blocked words of the account's niche pack; a sensitive
item has no draft (flag P1). Meta's reply windows are checked again when the owner approves and when the sender sends.
"""
import argparse, sys
from pathlib import Path

import _common  # noqa: F401
from smm import community


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default="")
    ap.add_argument("--niche", default="")
    a = ap.parse_args()
    fails = community.check_file(Path(a.file), a.niche or None)
    for f in fails:
        print("FAIL", f)
    print("COMMUNITY CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
