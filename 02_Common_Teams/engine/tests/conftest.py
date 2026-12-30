"""General engine tests (D-27): no example profile underneath (SMM_PROFILE_DEFAULTS unset), so nothing user-specific
can hide in defaults. Each test gets a fresh active profile."""
import sys
from pathlib import Path

import pytest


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


@pytest.fixture(autouse=True)
def _general(monkeypatch):
    monkeypatch.delenv("SMM_PROFILE_DEFAULTS", raising=False)
    monkeypatch.delenv("SMM_PLATFORM", raising=False)
    monkeypatch.delenv("SMM_TZ", raising=False)
    monkeypatch.setenv("SMM_DEPLOY", "local")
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
