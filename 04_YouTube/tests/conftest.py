"""YouTube team tests: no network, fakes for Postiz and Google. The youtube platform is active for the whole session
(the engine picks the platform team at import, SMM_PLATFORM). The shared engine changes the team needs
(docs/SHARED_CHANGES.md) are in the engine (29 Dec 2026); no run-time bridge.

Every test runs with a GENERIC test profile (brand "Testcast", host "Alex Rivera"): nothing about one user is assumed
(D-27). tests/test_profiles.py also runs the checks with the example account in examples/accounts/."""
import json
import os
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

TEAM = Path(__file__).resolve().parents[1]
REPO = TEAM.parent
ENGINE = REPO / "02_Common_Teams" / "engine"
os.environ["SMM_PLATFORM"] = "youtube"
for p in (str(ENGINE), str(TEAM / "src"), str(TEAM / "tools"), str(Path(__file__).parent)):
    if p not in sys.path:
        sys.path.insert(0, p)
PYPATH = os.pathsep.join([str(ENGINE), str(TEAM / "src")])

PROFILE = {"schema": 1, "brand_name": "Testcast", "hosts": [{"name": "Alex Rivera", "keywords": ["Alex Rivera", "Alex"], "hashtags": ["#AlexRivera"]}],
           "host_on_screen_default": True, "niche": "B2B interview podcast about software operations", "niche_pack": "default",
           "audience_regions": ["Europe"], "language": "English", "timezone": "Europe/London", "posting_window": "09:00-22:00",
           "posts_per_day": 4, "approval_mode": "pack", "guest_permission_by": "owner",
           "platforms": {"instagram": {"enabled": False}, "youtube": {"enabled": True, "channel_name": "Testcast", "handle": "@testcast",
                                                                         "sender": "postiz", "playlists": {"Interviews": "PLtestinterviews0001"}}},
           "competitors": {"youtube": ["UCaaaaaaaaaaaaaaaaaaaaaa", "UCbbbbbbbbbbbbbbbbbbbbbb", "UCcccccccccccccccccccccc"]}}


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
    monkeypatch.setenv("SMM_PLATFORM", "youtube")
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_TEST_CLOCK", "1")             # round 8: test mode (a time override is allowed, no real network)
    monkeypatch.delenv("SMM_PROFILE_DEFAULTS", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
    monkeypatch.setenv("SMM_HORIZON_MIN", "1000000")
    monkeypatch.setenv("SMM_SLEEP_GUARD", "off")             # D-31: no keep-awake process from a test (tests turn it on)
    monkeypatch.setenv("SMM_OFFLINE", "1")
    monkeypatch.setenv("PYTHONPATH", PYPATH + (os.pathsep + os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else ""))
    from smm_core import profile
    profile._ACTIVE.update(dir=None, zone=None, profile=None)
    yield
    profile._ACTIVE.update(dir=None, zone=None, profile=None)


def make_account(root: Path, name: str = "ytdemo", prof: dict | None = None, sender: str = "postiz", env_extra: str = ""):
    """An account with everything the owner sets up, FAKE secrets only (dry runs refuse real ones)."""
    from smm_core import runner
    os.environ["SMM_ROOT"] = str(root)
    acc_dir = root / "accounts" / name
    acc_dir.mkdir(parents=True, exist_ok=True)
    p = json.loads(json.dumps(prof or PROFILE))
    p["platforms"]["youtube"]["sender"] = sender
    (acc_dir / "config.json").write_text(json.dumps(p), encoding="utf-8")
    a = runner.Account(name, root)
    runner.start(a, runner.now_ist("2026-12-28T09:05:00+00:00"))
    prof_md = (acc_dir / "PROFILE.md").read_text(encoding="utf-8")
    for k, v in (("- What the company does, in one line (R):", "- What the company does, in one line (R): software ops"),
                 ("- Who they are (role, industry, country) (R):", "- Who they are (role, industry, country) (R): ops leads, EU"),
                 ("- 90-day goal (one number: watch hours, subscribers, leads or guest requests) (R):",
                  "- 90-day goal (one number: watch hours, subscribers, leads or guest requests) (R): 500 watch hours")):
        prof_md = prof_md.replace(k, v)
    (acc_dir / "PROFILE.md").write_text(prof_md.replace("|  |  |", "| @a | x |\n| @b | y |\n| @c | z |"), encoding="utf-8")
    (acc_dir / ".env").write_text("POSTIZ_API_URL=http://localhost:4007/api/public/v1\nPOSTIZ_API_KEY=FAKE_pz\nYT_CLIENT_ID=FAKE_cid\n"
                                  "YT_CLIENT_SECRET=FAKE_cs\nYT_REFRESH_TOKEN=FAKE_rt\n" + env_extra, encoding="utf-8")
    for d in ("video", "edited", "guests"):
        (root / "drive" / d).mkdir(parents=True, exist_ok=True)
    (a.ig / "config.json").write_text(json.dumps({"video_inbox": str(root / "drive" / "video"), "edited_inbox": str(root / "drive" / "edited"),
                                                  "guest_inbox": str(root / "drive" / "guests")}), encoding="utf-8")
    (acc_dir / "postiz.json").write_text(json.dumps({"channels": {"youtube": {"id": "yt-ch-1", "identifier": "youtube"}}}), encoding="utf-8")
    from smm_core import profile
    profile.activate(acc_dir)
    a.cache.clear()
    return a


_VIDEO_CACHE: dict = {}


def _tiny_video(vertical: bool) -> bytes | None:
    """A real 2-second video made by ffmpeg (so ffprobe reads it), cached per session; None without ffmpeg."""
    import shutil
    import subprocess
    import tempfile
    if vertical in _VIDEO_CACHE:
        return _VIDEO_CACHE[vertical]
    ff = shutil.which("ffmpeg")
    data = None
    if ff:
        size = "180x320" if vertical else "320x180"
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "v.mp4"
            r = subprocess.run([ff, "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={size}:d=2", "-f", "lavfi", "-i",
                                "anullsrc=r=44100:cl=mono", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)],
                               capture_output=True, timeout=120)
            if r.returncode == 0 and out.exists():
                data = out.read_bytes()
    _VIDEO_CACHE[vertical] = data
    return data


def media(root: Path, *names: str) -> None:
    """Media in the edited inbox: real tiny videos when ffmpeg is there (else placeholders: dry runs only warn),
    a real 1280x720 PNG thumbnail."""
    import struct
    import zlib
    for n in names:
        f = root / "drive" / "edited" / n
        if n.endswith(".png"):
            raw = b"".join(b"\x00" + b"\x00\x00\x00" * 1280 for _ in range(720))

            def chunk(t, d):
                return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
            f.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1280, 720, 8, 2, 0, 0, 0)) +
                          chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
        else:
            v = _tiny_video("short" in n or n.startswith("yt_") and not n.startswith("yt_1"))
            f.write_bytes(v if v else b"\x00\x00\x00\x18ftypmp42" + os.urandom(64))
