#!/usr/bin/env python3
"""pack_check.py — the gate on every post pack file (pack/<week>/post_<n>.md) the captions job writes (no AI, no network).

    python3 03_Instagram/tools/pack_check.py --file accounts/<a>/instagram/pack/<week>/post_1.md [--account A --root . --niche <pack id>]

Runs smm.checker (sections, hooks, on-screen text, caption, hashtags, alt text, Media and AI media fields, C7 words) and
tools/compliance_check.py (hashtag families, disclaimers, reel length, AI label, links in comments). Exit 1 on any FAIL.
"""
import argparse, sys
from pathlib import Path

import _common  # noqa: F401
from smm import checker
import compliance_check as cc


def check(text, root="", account="", niche=""):
    fails = [f"checker: {p}" for p in checker.check(text, regulated=niche or None)]
    cf, _, _ = cc.check(text, cc.load_rules(root, account), cc.niches_for(root, account, niche))
    return fails + [f"compliance: {f}" for f in cf]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default="")
    ap.add_argument("--niche", default="")
    a = ap.parse_args()
    text = Path(a.file).read_text(encoding="utf-8")
    checker.activate_for(a.file, a.root, a.account)      # the account's host names and niche pack (D-27)
    fails = check(text, a.root, a.account, a.niche)
    for f in fails:
        print("FAIL", f)
    for w in checker.name_warnings(text):                # PLAYBOOK §6a: the host's name (WARN, never blocks)
        print("WARN", w)
    print("PACK CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
