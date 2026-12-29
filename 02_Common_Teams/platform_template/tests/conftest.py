"""PLATFORM_NAME team tests: no network; the platform is active for the whole session (SMM_PLATFORM)."""
import os
import sys
from pathlib import Path

import pytest

TEAM = Path(__file__).resolve().parents[1]
os.environ["SMM_PLATFORM"] = "PLATFORM_ID"
for p in (str(TEAM.parent / "02_Common_Teams" / "engine"), str(TEAM / "src"), str(TEAM / "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture(autouse=True)
def _hermetic(monkeypatch):
    monkeypatch.setenv("SMM_PLATFORM", "PLATFORM_ID")
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_SLEEP_GUARD", "off")
    monkeypatch.setenv("SMM_OFFLINE", "1")
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
