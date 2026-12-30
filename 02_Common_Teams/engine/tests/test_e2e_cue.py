"""Regressions from the full E2E of 28 Dec 2026 (CUE across teams, a half-built YouTube team, the runner's clock)."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

from conftest import ENGINE, REPO, write_profile

from smm_core import cue, fileio, platforms


def _repo(tmp_path, yt: str | None):
    """A code root with the real Instagram team and a 04_YouTube folder in some state of being built."""
    root = tmp_path / "code"
    root.mkdir(parents=True)
    (root / "03_Instagram").symlink_to(REPO / "03_Instagram")
    yt_dir = root / "04_YouTube"
    yt_dir.mkdir()
    if yt is not None:
        (yt_dir / "platform.json").write_text(yt)
    return root


def test_a_broken_or_half_built_team_is_skipped_and_reported_never_a_crash(tmp_path, monkeypatch):
    for yt, why in (('{"id": "youtube", "built": true', "Expecting"),
                    (json.dumps(dict(json.loads((REPO / "03_Instagram" / "platform.json").read_text()), id="youtube", name="YouTube",
                                     prefix="YT", data_dir="youtube")), "team/jobs.json")):
        root = _repo(tmp_path / why[:4], yt)
        platforms._CACHE.clear()
        assert [p.id for p in platforms.built(root)] == ["instagram"]
        assert why in platforms.broken(root)["04_YouTube"]
    platforms._CACHE.clear()


def test_cue_names_enabled_platforms_that_have_no_team_yet(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True},
                                                          "linkedin": {"enabled": True}, "x": {"enabled": True}})
    assert cue.not_built("a") == ["X"]                          # D-28 / D-37: 04_YouTube and 06_LinkedIn are built
    r = subprocess.run([sys.executable, "-m", "smm_core.cue", "platforms", "--account", "a"], cwd=str(ENGINE),
                       env=dict(os.environ, SMM_ROOT=str(tmp_path)), capture_output=True, text=True)
    assert "instagram\tInstagram" in r.stdout and "youtube\tYouTube" in r.stdout and "X\tnot built yet" in r.stdout
    assert "YouTube\tnot built yet" not in r.stdout and "linkedin\tLinkedIn" in r.stdout


def test_cue_approvals_passes_the_clock_and_offers_one_pack_per_day(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}}, approval_mode="pack")
    calls = []

    class R:
        def __init__(self, out): self.stdout, self.stderr, self.returncode = out, "", 0

    def fake(p, module, args, extra_env=None, timeout=3600):
        calls.append(args)
        if "--pack" in args:
            return R(f"Pack PK-{args[args.index('--pack') + 1]}-abcd1234 (2 post(s), x). The owner's one yes covers ...\n")
        return R("P-aaaaaaaaaaaa  post    Reel one (2027-W01 2027-01-05 #1)  sha256:aaaaaaaaaaaa  waiting since x\n"
                 "P-bbbbbbbbbbbb  post    Reel old (2027-W01 2027-01-02 #1)  sha256:bbbbbbbbbbbb  waiting since x  EXPIRED (relist first)\n")
    monkeypatch.setattr(cue, "_run", fake)
    out = cue.approvals("a", "2027-01-05T17:00:00+05:30")
    assert all(c[-2:] == ["--now", "2027-01-05T17:00:00+05:30"] for c in calls)
    assert "PK-2027-01-05-abcd1234  2 post(s)" in out and "PK-2027-01-02" not in out        # an expired day is relisted first


def test_cue_tick_shows_the_failed_jobs_of_each_team(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}})

    class R:
        returncode, stderr = 0, ""
        stdout = "OK   news-round: x\nFAIL tick: another tick is still running (board/tick.lock); skipped\n"
    monkeypatch.setattr(cue, "_run", lambda *a, **k: R())
    cue.tick("a")
    assert "FAIL tick: another tick is still running" in capsys.readouterr().out


def test_runner_now_is_the_clock_of_its_python_jobs_and_is_not_left_behind(tmp_path, monkeypatch):
    monkeypatch.delenv("SMM_NOW", raising=False)
    monkeypatch.setenv("SMM_NOW", "2027-01-05T12:05:00+05:30")
    assert fileio.utcnow() == datetime(2027, 1, 5, 6, 35, tzinfo=timezone.utc)
    monkeypatch.delenv("SMM_NOW")
    from smm_core import runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    seen = {}
    monkeypatch.setattr(runner, "_main", lambda a, ap: seen.setdefault("now", os.environ.get("SMM_NOW")) and 0)
    runner.main(["status", "--account", "a", "--now", "2027-01-05T12:05:00+05:30"])
    assert seen["now"] == "2027-01-05T12:05:00+05:30" and "SMM_NOW" not in os.environ


def test_no_false_review_failed_twice_before_the_rewrite_is_reviewed():
    from smm_core import runner
    now = runner.now_ist("2026-12-28T20:05:00+05:30")
    wk = runner.week_of(now)
    s = {"redo": {f"scripts:{wk}": 1}, "jobs": {"draft-review": {"last_ok": "2026-12-28T19:05:00+05:30"},
                                                "scripts": {"last_ok": "2026-12-28T20:05:00+05:30"}}}
    assert not runner._failed_after_rewrite(s, now)                      # the rewrite is newer than the FAIL
    s["jobs"]["draft-review"]["last_ok"] = "2026-12-28T21:05:00+05:30"
    assert runner._failed_after_rewrite(s, runner.now_ist("2026-12-28T21:10:00+05:30"))
    s["redo"] = {}
    assert not runner._failed_after_rewrite(s, now)


def test_a_killed_unreaped_tick_does_not_hold_the_lock(tmp_path):
    """E2E: after a power-cut style kill the runner was a zombie nobody reaped (container PID 1); os.kill(pid, 0) still
    succeeds on a zombie, so every tick for hours said 'another tick is still running'."""
    import pytest
    if not os.path.exists("/proc/self/stat"):
        pytest.skip("Linux /proc only")
    from smm_core import host
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    import time
    for _ in range(100):                               # exited but not yet waited for: a zombie
        if open(f"/proc/{p.pid}/stat").read().rsplit(")", 1)[1].split()[0] == "Z":
            break
        time.sleep(0.05)
    assert not host.pid_alive(p.pid)
    p.wait()
    assert host.pid_alive(os.getpid())
