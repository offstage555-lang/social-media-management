"""Shared bits for the check tools: put src/ on the path so `smm` imports without an install."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
