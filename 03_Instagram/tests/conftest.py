"""Every test runs as a plain local machine (no Claude Code cloud detection, no network back-off sleeps), whatever
machine runs pytest. Tests that need another target set SMM_DEPLOY / SMM_OS themselves."""
import pytest


@pytest.fixture(autouse=True)
def _hermetic(monkeypatch):
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_GRAPH_BACKOFF", "0")
    # The just-in-time hand-off (D-24, default 90 min) is tested in test_verify_pc.py with this unset; the older tests
    # schedule posts hours ahead to test other things, so for them the horizon is wide open.
    monkeypatch.setenv("SMM_HORIZON_MIN", "1000000")
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
