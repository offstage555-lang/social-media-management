"""Dry run of the whole loop: start -> ticks -> CUE report. No model call, no network."""
import csv
import json

import pytest

from smm import approval, runner


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    return a


def tick(a, t):
    return runner.tick(a, runner.now_ist(t), fake=True)


def test_start_creates_folders_and_lists_owner_needs(acc):
    assert (acc.ig / "board" / "capacity.json").exists()
    assert (acc.dir / "PROFILE.md").exists() and (acc.dir / ".env").exists()
    needs = runner.owner_needs(acc)
    assert any("Meta token" in n for n in needs) and any("Buffer" in n for n in needs)


def test_first_run_reaches_script_and_report(acc):
    for t in ["09:30", "10:30", "11:30", "12:30"]:
        tick(acc, f"2026-12-21T{t}:00+05:30")
    s = acc.state()
    assert s["first_run_pending"] == []
    assert list((acc.ig / "scripts").glob("IG_record_*.md"))
    rep = runner.report(acc, runner.now_ist("2026-12-21T13:00:00+05:30"))
    for h in ["## Ho gaya", "## Karna hai", "## Kaise hoga", "## Dikkat", "## Agli video", "Agli video ki script doon?"]:
        assert h in rep


def test_dependencies_order(acc):
    tick(acc, "2026-12-21T09:30:00+05:30")
    s = acc.state()
    assert "weekly-plan" not in [k for k, v in s["jobs"].items() if v.get("status") == "ok"]
    assert "waiting" in s["jobs"]["weekly-plan"]


def test_caps_three_per_tick(acc):
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    assert len(done) <= 3


def test_pause_blocks_all_but_p1(acc):
    (acc.board / "PAUSE").write_text("test")
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    assert done == []


def test_need_parks_without_error(acc):
    tick(acc, "2026-12-21T09:30:00+05:30")
    s = acc.state()
    assert s["jobs"]["collect-facts"]["status"] == "need"
    assert not (acc.board / "errors.csv").exists() or "collect-facts" not in (acc.board / "errors.csv").read_text()


def test_no_comments_is_silent(acc):
    tick(acc, "2026-12-21T18:05:00+05:30")
    assert acc.state()["jobs"].get("comments", {}).get("status") != "need"


def test_watchdog_marks_stale_run(acc):
    s = acc.state(); s["jobs"]["scripts"] = {"status": "running"}; acc.save(s)
    tick(acc, "2026-12-21T09:30:00+05:30")
    assert "stale_run" in (acc.board / "errors.csv").read_text()


def test_publish_only_approved_version(acc):
    post = acc.ig / "checks" / "post_1.md"
    post.write_text((runner.TEAM / "tests" / "fixtures" / "good_post.md").read_text())
    env = acc.dir / ".env"; env.write_text("BUFFER_API_KEY=x\nBUFFER_CHANNEL_ID=y\n")
    tick(acc, "2026-12-21T09:30:00+05:30")
    assert not (acc.board / "published.csv").exists()          # not approved yet
    approval.record(acc.board / "approvals.csv", post, "owner")
    tick(acc, "2026-12-21T11:30:00+05:30")
    rows = list(csv.DictReader((acc.board / "published.csv").open()))
    assert len(rows) == 1 and rows[0]["mode"] == "dry-run"


def test_heartbeat_and_status(acc):
    tick(acc, "2026-12-21T09:30:00+05:30")
    st = runner.status(acc, runner.now_ist("2026-12-21T13:00:00+05:30"))
    assert st["runner_stopped"] is True and st["last_tick_hours_ago"] == 3.5
