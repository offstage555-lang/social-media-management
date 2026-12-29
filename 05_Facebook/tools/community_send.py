#!/usr/bin/env python3
"""The ONLY Facebook reply sender (D-18, FD-04): every approved, unsent comment reply, private reply or Messenger reply,
exactly as approved, inside Meta's windows (Messenger 24 h from the person's last message; one private reply per
comment within 7 days). Refused under PAUSE and inside an agent run.

    python3 05_Facebook/tools/community_send.py --account A [--dry-run]
"""
import sys

import _common  # noqa: F401


if __name__ == "__main__":
    from fb import community
    sys.exit(community.main_send(sys.argv[1:]))
