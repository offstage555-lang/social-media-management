#!/usr/bin/env python3
"""The ONLY LinkedIn reply sender (D-18, LD-05): every approved, unsent comment reply, exactly as approved, as the author
of the post it answers (HOST with the member token, PAGE with the Page token; never the other one, LD-01). A hand_reply
is listed for the owner to paste himself. Refused under PAUSE and inside an agent run.

    python3 06_LinkedIn/tools/community_send.py --account A [--dry-run]
"""
import sys

import _common  # noqa: F401


if __name__ == "__main__":
    from li import community
    sys.exit(community.main_send(sys.argv[1:]))
