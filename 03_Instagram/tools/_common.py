"""Shared bits for the check tools: put src/ (the Instagram package `smm`) and the common engine (`smm_core`,
02_Common_Teams/engine) on the path so both import without an install."""
import sys
from pathlib import Path

_TEAM = Path(__file__).resolve().parents[1]
for _p in (_TEAM.parent / "02_Common_Teams" / "engine", _TEAM / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
