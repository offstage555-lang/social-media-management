#!/usr/bin/env python3
"""New Facebook comments and Messenger messages -> community/comments_new.csv, dms_new.csv (fb.community.collect).

    python3 05_Facebook/tools/community_collect.py --account A

Hourly job community-collect. Official Graph API with the Page token only (FC-04); Groups have no API and are never read.
"""
import sys

import _common  # noqa: F401


if __name__ == "__main__":
    from fb import community
    sys.exit(community.main_collect(sys.argv[1:]))
