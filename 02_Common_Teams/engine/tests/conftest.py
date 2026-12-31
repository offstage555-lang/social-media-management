"""General engine tests (D-27): no example profile underneath (SMM_PROFILE_DEFAULTS unset), so nothing user-specific
can hide in defaults. Each test gets a fresh active profile."""
import sys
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

ENGINE = Path(__file__).resolve().parents[1]
REPO = ENGINE.parents[1]
for p in (str(ENGINE), str(REPO / "03_Instagram" / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _runner_token() -> None:
    """The test session is the owner's own process: it holds a runner token like the hourly tick (sendguard round 2:
    a sender under a Claude Code ancestor, e.g. a suite started from a Claude Code shell, needs a token-holding runner
    below that ancestor). Tests of the refusal drop it."""
    import os as _os
    from smm_core import sendguard
    _os.environ[sendguard.TOKEN_ENV] = sendguard.runner_token()


_runner_token()


@pytest.fixture(autouse=True)
def _general(monkeypatch):
    monkeypatch.delenv("CLAUDECODE", raising=False)          # the tests are the owner's terminal, not CUE's session (sendguard)
    monkeypatch.delenv("SMM_PROFILE_DEFAULTS", raising=False)
    monkeypatch.delenv("SMM_PLATFORM", raising=False)
    monkeypatch.delenv("SMM_TZ", raising=False)
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_TEST_CLOCK", "1")             # round 8: test mode (a time override is allowed, no real network)
    monkeypatch.setenv("SMM_HORIZON_MIN", "1000000")
    monkeypatch.setenv("SMM_SLEEP_GUARD", "off")             # D-31: no keep-awake process from a test (tests turn it on)
    from smm_core import profile
    profile._ACTIVE.update(dir=None, zone=None, profile=None)
    yield
    profile._ACTIVE.update(dir=None, zone=None, profile=None)


def write_profile(acc_dir: Path, **values) -> Path:
    import json
    acc_dir.mkdir(parents=True, exist_ok=True)
    (acc_dir / "config.json").write_text(json.dumps(values), encoding="utf-8")
    return acc_dir
