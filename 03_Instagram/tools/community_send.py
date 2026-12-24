#!/usr/bin/env python3
"""Comments and DMs, decision D-18: see src/smm/community.py.

    python3 03_Instagram/tools/community_send.py --account A [--dry-run]
Sends each owner-approved reply once, exactly as approved, inside Meta's windows (F16); logs every send without text.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import community  # noqa: E402

if __name__ == "__main__":
    sys.exit(community._main_send(sys.argv[1:]))
