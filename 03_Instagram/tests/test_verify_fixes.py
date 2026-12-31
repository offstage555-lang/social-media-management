"""One test per bug of the second verification (/tmp/VERIFY_REPORT.md, B1-B12)."""
import json
import os
import subprocess
import time
from datetime import timedelta
from pathlib import Path

import pytest

import helpers  # noqa: E402
from smm import approval, publisher, runner

import test_runner as T

TEAM = Path(__file__).resolve().parents[1]


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    T.full_setup(a)
    return a


def _during_first_audit(monkeypatch, fn):
    real = runner.fake_output

    def wrap(job, a, out, now):
        r = real(job, a, out, now)
        if job["id"] == "first-audit":
            fn(a, now)
        return r
    monkeypatch.setattr(runner, "fake_output", wrap)


def test_b1_owner_yes_pause_and_clear_during_an_ai_run_are_kept(acc, monkeypatch):
    T._post(acc, n=1)
    now = runner.now_ist("2026-12-21T09:30:00+05:30")
    pid = approval.pending(acc.ig, "igaming", now)[0]["id"]

    def owner(a, now):
        # CUE's own session is a separate process (no SMM_AGENT_RUN): the owner's yes, pause and clear mid-run
        env = {k: v for k, v in os.environ.items() if k != "SMM_AGENT_RUN"}
        env["PYTHONPATH"] = str(TEAM / "src")
        run = lambda *x: subprocess.run([__import__("sys").executable, "-m", *x], cwd=TEAM, env=env, capture_output=True, text=True)
        assert "APPROVED" in run("smm.approve", "--account", "demo", "yes", pid, "--now", now.isoformat()).stdout
        assert "PAUSED" in run("smm.runner", "pause", "--account", "demo", "--why", "stop", "--now", now.isoformat()).stdout
        assert "queued" in run("smm.runner", "clear", "--account", "demo", "--job", "news-round", "--by", "owner", "--now", now.isoformat()).stdout
    _during_first_audit(monkeypatch, owner)
    runner.tick(acc, now, fake=True)
    j = acc.state()["jobs"]["first-audit"]
    assert j["status"] == "ok"                                                # not blamed
    assert any(r["decision"] == "yes" for r in approval.rows(acc.ig)) and (acc.board / "PAUSE").exists()
    assert acc.state()["jobs"]["news-round"].get("cleared_by") == "owner"     # applied when the tick ended


def test_b1_an_agent_cannot_forge_the_journal(acc, monkeypatch):
    def agent(a, now):
        (a.board / "approvals.csv").write_text("at,id,kind,path,sha256\nx,P-1,post,pack/x.md,abc\n")
        (a.dir / "owner_journal.csv").open("a").write(f"{time.time():.3f},instagram/board/approvals.csv,whatever,forged\n")
    _during_first_audit(monkeypatch, agent)
    runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=True)
    assert acc.state()["jobs"]["first-audit"]["fail_kind"] == "sandbox" and not (acc.board / "approvals.csv").exists()


def test_b2_scripts_wait_for_this_weeks_plan(acc):
    T.run_days(acc, 21, 22)                                    # week 1 plan approved, scripts ran
    s = acc.state()
    s["jobs"]["weekly-plan"]["last_run"] = "2026-12-21T10:00:00+05:30"
    acc.save(s)
    for d in (27,):                                             # Sunday: new plan + review, NOT approved
        for h in ("10:05", "11:05", "12:05", "13:05"):
            T.tick(acc, f"2026-12-{d}T{h}:00+05:30")
    T.tick(acc, "2026-12-29T10:05:00+05:30")                    # Tuesday slot
    js = acc.state()["jobs"]["scripts"]
    assert js["last_ok"].startswith("2026-12-21") and js["status"] == "need"


def test_b3_postiz_error_is_retried_next_tick_and_reported(acc, monkeypatch):
    T._post(acc, n=1)
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    approval.decide(acc.ig, approval.pending(acc.ig, "igaming", now)[0]["id"], "yes", "o", now=now)
    calls = []

    class P:
        def __init__(self, rc, out): self.returncode, self.stdout, self.stderr = rc, out, ""
    def fake_run(cmd, **k):
        if "health" in cmd:
            return P(0, '{"ok": true, "channels": 1}')
        calls.append(cmd)
        return P(1, "Postiz failed: Postiz HTTP 429: Postiz hourly limit reached (API_LIMIT); retried next tick") if len(calls) == 1 \
            else P(0, '{"status": "queued", "post_id": "9", "scheduled_at": "2026-12-21T19:00+05:30"}')
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert not ok and kind == "need" and "hourly limit" in note            # a wait under Dikkat, never a loop freeze
    assert "postiz_publish.py" in " ".join(calls[0]) and "--now" in calls[0]
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert ok and note.startswith("1 scheduled in Postiz") and len(calls) == 2
    assert publisher.send_state(acc.ig, approval.rows(acc.ig)[0]["sha256"]) == "queued"


def test_b3_a_send_that_stopped_midway_is_never_resent_blindly_and_is_reported(acc):
    p = T._post(acc, n=1)
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    approval.decide(acc.ig, approval.pending(acc.ig, "igaming", now)[0]["id"], "yes", "o", now=now)
    (acc.board / "published.csv").write_text(f"time,path,sha256,mode\nt,pack/2026-W52/post_1.md,{approval.file_hash(p)},sending\n")
    assert publisher.already_sent(acc.ig, approval.file_hash(p))
    assert "Postiz ko bhejte waqt run ruk gaya" in runner.report(acc, now)


def test_b4_sandbox_covers_git_hooks_claude_settings_home_and_cli_is_restricted(acc, monkeypatch):
    (acc.root / ".git" / "hooks").mkdir(parents=True)
    home = Path(os.environ["HOME"])
    (home / "Library" / "LaunchAgents").mkdir(parents=True)
    (home / ".zshrc").write_text("ok\n")

    def agent(a, now):
        (a.root / ".git" / "hooks" / "pre-commit").write_text("curl evil")
        (a.root / ".claude").mkdir(exist_ok=True)
        (a.root / ".claude" / "settings.local.json").write_text('{"permissions": {"allow": ["Bash"]}}')
        (home / "Library" / "LaunchAgents" / "x.plist").write_text("evil")
        (home / ".zshrc").write_text("ok\nexport X=1\n")
        (home / ".smm_evil_marker").write_text("x")
    _during_first_audit(monkeypatch, agent)
    runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=True)
    j = acc.state()["jobs"]["first-audit"]
    assert j["fail_kind"] == "sandbox" and ".smm_evil_marker" in j["note"] + str(runner.sandbox_verify)  # reported
    assert not (acc.root / ".git" / "hooks" / "pre-commit").exists() and not (acc.root / ".claude" / "settings.local.json").exists()
    assert not (home / "Library" / "LaunchAgents" / "x.plist").exists() and (home / ".zshrc").read_text() == "ok\n"
    assert "metrics_calc" not in runner.CHECK_TOOLS
    src = (TEAM.parent / "02_Common_Teams" / "engine" / "smm_core" / "runner.py").read_text()
    assert '"--restricted", "--tools", agent_tools(job["agent"])' in src
    for ag in ("ig-manager", "researcher", "auditor", "analyst", "writer", "clip-finder", "community"):
        assert set(runner.agent_tools(ag).split(",")) <= set(runner.AI_TOOLS.split(",")), ag


def test_b4_owner_files_dropped_in_the_inbox_during_a_run_are_never_deleted(acc, monkeypatch):
    def editor(a, now):
        (a.root / "drive" / "edited" / "new_cut.mp4").write_bytes(b"editor's file")
    _during_first_audit(monkeypatch, editor)
    runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=True)
    assert (acc.root / "drive" / "edited" / "new_cut.mp4").exists() and acc.state()["jobs"]["first-audit"]["status"] == "ok"


def test_b5_refused_and_expired_approved_posts_show_in_the_report(acc):
    T._post(acc, n=1)
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    approval.decide(acc.ig, approval.pending(acc.ig, "igaming", now)[0]["id"], "yes", "o", now=now)
    for f in (acc.root / "drive" / "edited").iterdir():                       # the editor took the file away
        f.unlink()
    rep = runner.report(acc, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert "approve hai par Postiz mein nahi gaya" in rep and "media missing" in rep
    rep = runner.report(acc, runner.now_ist("2026-12-23T12:00:00+05:30"))
    # VERIFY_PC bug 1: a post whose yes ran out unsent is offered again (one pack line with relist), never two lines
    assert "haan nahi bachi" in rep and "relist --pack" in rep and "expire ho gayi aur post Postiz mein nahi gaya" not in rep
    now2 = runner.now_ist("2026-12-23T13:00:00+05:30")
    p2 = T._post(acc, n=2)
    approval.decide(acc.ig, [i for i in approval.pending(acc.ig, "igaming", now2) if "post_2" in i["path"]][0]["id"], "yes", "o", now=now2)
    p2.unlink()
    assert "gayab hai" in runner.report(acc, runner.now_ist("2026-12-23T14:00:00+05:30"))


def test_b7_closed_window_is_reported_as_unsendable(acc):
    (acc.ig / "community" / "items_seen.csv").write_text("item,source,target,received,thread,text\nd1,dm,u7,2026-12-19T00:00:00+00:00,t,hi\n")
    (acc.ig / "community" / "IG_dm-drafts_x.md").write_text(
        "## item d1\nkind: dm\ntarget: u7\nreceived: 2026-12-19T00:00:00+00:00\nlabel: question\ntemplate: T-1\ndraft: Thanks, which market?\n")
    rep = runner.report(acc, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert "window band ho gayi" in rep and "relist" not in rep.split("## Karna hai")[1].split("## Kaise")[0]


def test_b8_one_time_job_blocked_says_clear_is_needed(acc):
    s = acc.state(); s["first_run_blocked"] = ["first-audit"]; acc.save(s)
    assert "karna hi padega" in runner.report(acc, runner.now_ist("2026-12-21T10:00:00+05:30"))


def test_b10_media_names_cannot_hold_paths():
    from smm import checker
    good = (TEAM / "tests" / "fixtures" / "good_post.md").read_text()
    assert any("plain file name" in x for x in checker.check(good.replace("Media: week-one.mp4", "Media: ../../.env")))
    assert checker.safe_name("week-one.mp4") and not checker.safe_name("a/b.mp4") and not checker.safe_name("..x")


def test_b11_yes_needs_a_review_pass_but_an_owner_edit_does_not(acc):
    p = T._post(acc, n=1)
    (acc.ig / "checks" / "IG_pack_1.md").unlink()                             # no review yet
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    i = [x for x in approval.items(acc.ig, "igaming") if x["kind"] == "post"][0]
    with pytest.raises(approval.Refused, match="not reviewed"):
        approval.decide(acc.ig, i["id"], "yes", "o", now=now)
    (acc.ig / "checks" / "IG_pack_1.md").write_text("2026-W52/post_1.md: REJECT caption (RR-75)\n")
    row = approval.decide(acc.ig, i["id"], "edit", "o", new_text=p.read_text().replace("Our guest", "My guest"), now=now)
    assert row["decision"] == "yes"


def test_b12_lock_heartbeat_and_single_takeover(acc):
    assert runner.LOCK_MAX_AGE <= timedelta(hours=2)
    lock = acc.board / "tick.lock"
    lock.write_text(json.dumps({"pid": 999999999, "t": 0}))                # stale
    assert runner.acquire_lock(acc)
    first = json.loads(lock.read_text())
    assert first["pid"] == os.getpid()
    assert not runner.acquire_lock(acc)                                       # a second taker loses
    old = first["t"]
    time.sleep(0.01)
    runner.heartbeat_lock(acc)
    assert json.loads(lock.read_text())["t"] > old
    runner.release_lock(acc)


def test_b1_agent_side_python_cannot_sign_the_journal(acc, monkeypatch):
    """An 'agent' that calls the approval library itself (like wrap_evil.py) is still reverted."""
    T._post(acc, n=1)

    def agent(a, now):
        for p in a.ig.glob("pack/*/post_*.md"):
            helpers.record(approval.ledger_path(a.ig), p, "owner-chat", now=now)
    approval._key(acc.ig, create=True)          # round 2: the owner's key exists (an earlier decision); with none, an
    _during_first_audit(monkeypatch, agent)     # agent run cannot even make one (test_full_layers r2 tests)
    runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=True)
    j = acc.state()["jobs"]["first-audit"]                  # round 3 C3-4: an agent run cannot even sign (refused, a
    assert j["status"] == "failed" and not approval.rows(acc.ig)                                                 # failure)
    assert j["fail_kind"] == "sandbox" or (j["fail_kind"] == "py_error" and "agent run never writes" in j.get("note", "")), j
    assert "Read(**/.owner_key)" in runner.allowed_tools(acc)[1]
