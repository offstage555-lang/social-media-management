#!/usr/bin/env python3
"""New comments on the LinkedIn Page's posts -> community/comments_new.csv (li.community.collect).

    python3 06_LinkedIn/tools/community_collect.py --account A

Hourly job community-collect. Official REST API with the Page token only (Community Management API,
r_organization_social; LC-04). Comments on the HOST's posts cannot be read by API (LF-09): the owner hands them in
(tools/li_handin.py). Never the website (LF-15).
"""
import sys

import _common  # noqa: F401


if __name__ == "__main__":
    from li import community
    sys.exit(community.main_collect(sys.argv[1:]))
