"""Every test runs as a plain local machine (no Claude Code cloud detection, no network back-off sleeps), whatever
machine runs pytest. Tests that need another target set SMM_DEPLOY / SMM_OS themselves."""
import pytest


@pytest.fixture(autouse=True)
def _hermetic(monkeypatch):
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_GRAPH_BACKOFF", "0")
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
