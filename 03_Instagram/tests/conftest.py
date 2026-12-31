"""Every test runs as a plain local machine (no Claude Code cloud detection, no network back-off sleeps), whatever
machine runs pytest. Tests that need another target set SMM_DEPLOY / SMM_OS themselves.

These Instagram tests run as the example account OFFSTAGE (D-27): its profile (examples/accounts/offstage/config.json:
host names and name tags, niche pack igaming, Asia/Kolkata) sits under every test account's own config.json through the
SMM_PROFILE_DEFAULTS test hook. The general tests (02_Common_Teams/engine/tests) run without it."""
from pathlib import Path

import pytest

import os as _os_r8
_os_r8.environ.setdefault("SMM_TEST_CLOCK", "1")   # round 8: test mode for module fixtures too (time overrides)


def _private_home() -> None:
    """Every test session gets its own HOME (deterministic): the sandbox fails an agent run when a top-level file of
    $HOME changes during it (V3 R6), so with the real HOME any other process touching it (a parallel suite, the shell,
    a proxy's cache file) made a random fake-agent run fail. The real ~/.gitconfig is copied for git in tests."""
    import os
    import shutil
    import tempfile
    if os.environ.get("SMM_TEST_HOME_SET"):
        return
    real = Path(os.environ.get("HOME") or Path.home())
    home = Path(tempfile.mkdtemp(prefix="smm_test_home_"))
    if (real / ".gitconfig").is_file():
        shutil.copy2(real / ".gitconfig", home / ".gitconfig")
    os.environ.update(HOME=str(home), SMM_TEST_HOME_SET="1")
    import atexit
    atexit.register(shutil.rmtree, home, True)
    os.environ.pop("XDG_CONFIG_HOME", None)


_private_home()

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "accounts" / "offstage" / "config.json"


def _runner_token() -> None:
    """The test session is the owner's own process: it holds a runner token like the hourly tick (sendguard round 2:
    a sender under a Claude Code ancestor, e.g. a suite started from a Claude Code shell, needs a token-holding runner
    below that ancestor). Tests of the refusal drop it."""
    import os as _os
    from smm_core import sendguard
    _os.environ[sendguard.TOKEN_ENV] = sendguard.runner_token()


_runner_token()


@pytest.fixture(autouse=True)
def _hermetic(monkeypatch):
    monkeypatch.delenv("CLAUDECODE", raising=False)          # the tests are the owner's terminal, not CUE's session (sendguard)
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_TEST_CLOCK", "1")             # round 8: test mode (a time override is allowed, no real network)
    monkeypatch.setenv("SMM_PROFILE_DEFAULTS", str(EXAMPLE))
    monkeypatch.delenv("SMM_PLATFORM", raising=False)
    import smm  # noqa: F401  (puts the engine on the path)
    from smm_core import profile
    profile._ACTIVE.update(dir=None, zone=None, profile=None)
    monkeypatch.setenv("SMM_GRAPH_BACKOFF", "0")
    # The just-in-time hand-off (D-24, default 90 min) is tested in test_verify_pc.py with this unset; the older tests
    # schedule posts hours ahead to test other things, so for them the horizon is wide open.
    monkeypatch.setenv("SMM_HORIZON_MIN", "1000000")
    monkeypatch.setenv("SMM_SLEEP_GUARD", "off")             # D-31: no keep-awake process from a test (tests turn it on)
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
