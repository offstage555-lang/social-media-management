"""Shared bits for the PLATFORM_NAME tools: put src/ and the common engine (smm_core) on the path and make this platform
active, so every tool runs from any folder without an install (as 04_YouTube/tools/_common.py)."""
import os
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]
REPO = TEAM.parent
for _p in (REPO / "02_Common_Teams" / "engine", TEAM / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.environ.setdefault("SMM_PLATFORM", "PLATFORM_ID")


def root(arg: str | None = None) -> Path:
    return Path(arg or os.environ.get("SMM_ROOT") or REPO)
