#!/usr/bin/env python3
"""Checker for one YouTube upload pack file (pack/<week>/<date>/post_<n>.md): yt.post_check (the same rules the
approval list and the publisher apply). No AI, read-only. Exit 0 = PASS.

  python3 04_YouTube/tools/pack_check.py --file accounts/<a>/youtube/pack/<week>/<date>/post_1.md [--account A --root R]
"""
import sys

import _common


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    from smm_core import checker
    from yt import post_check
    text = open(a.file, encoding="utf-8").read()
    regulated = checker.ACTIVE if a.niche is None else (a.niche or None)
    return _common.report("PACK CHECK", post_check.check(text, regulated) + checker.brand_problems(text),
                          post_check.warnings(text))


if __name__ == "__main__":
    sys.exit(main())
