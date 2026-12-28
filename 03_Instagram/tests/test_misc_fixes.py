"""Smaller fixes from the architecture review and the E2E run (items 13, 15, 26, 28, B12, B15, B16)."""
import csv
from pathlib import Path

import helpers  # noqa: E402
from smm import approval, runner

TEAM = Path(__file__).resolve().parents[1]
ROOT = TEAM.parent


def test_python_errors_are_classified():
    assert runner.classify("BLOCKED token_expired: refresh failed: HTTPError") == "token_expired"
    assert runner.classify("HTTP 400 code 190 Error validating access token") == "token_expired"
    assert runner.classify("BLOCKED: D03/D02 profile read failed: action blocked") == "account_warning"
    assert runner.classify("Traceback ... KeyError") == "py_error"


def test_token_refresh_failure_says_token_expired():
    t = (TEAM / "tools" / "refresh_token.py").read_text()
    assert "BLOCKED token_expired: refresh failed" in t and "set_env_key" in t


def test_collector_has_no_missing_outbox_import():
    t = (TEAM / "tools" / "ig_collect.py").read_text()
    assert "import outbox" not in t and "def sheet_gaps" in t
    assert "weekday() == 0" in t                     # competitors pulled on Monday, before research


def test_sheet_launch_starts_the_runner_not_the_old_hive():
    t = (ROOT / "01_Main_Manager" / "scripts" / "input_master.py").read_text()
    assert "hive.py" not in t.split('if a_.cmd == "launch"')[1].split('if a_.cmd == "activity"')[0]
    assert "smm.runner" in t


def test_ledger_doc_path_and_relative_rows(tmp_path):
    assert "accounts/<a>/<platform data_dir>/board/approvals.csv" in approval.__doc__     # D-27/D-28: one ledger per platform folder
    post = tmp_path / "pack" / "w" / "post_1.md"
    post.parent.mkdir(parents=True)
    post.write_text("x")
    helpers.record(tmp_path / "board" / "approvals.csv", post, "o")
    assert approval.rows(tmp_path)[0]["path"] == "pack/w/post_1.md"


def test_published_time_uses_the_run_time(tmp_path, monkeypatch):
    import test_runner as T
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    T.full_setup(a)
    T._post(a, n=1)
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    i = approval.pending(a.ig, "igaming", now)[0]
    approval.decide(a.ig, i["id"], "yes", "t", now=now)
    runner.publish_due(a, True, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert next(csv.DictReader((a.board / "published_dryrun.csv").open()))["time"].startswith("2026-12-21T10:00")


def test_install_doc_and_constitution_enforcement_column():
    c = (TEAM / "rules" / "CONSTITUTION.md").read_text()
    assert "code (router)" not in c and "C19" in c and "C20" in c
    d = (TEAM / "docs" / "DECISIONS.md").read_text()
    for x in ("D-15", "D-16", "D-17", "D-18"):
        assert f"| {x} |" in d


def test_upskill_writes_proposals_only():
    t = (TEAM / "agents" / "ig-manager.md").read_text()
    assert "You never edit the repository" in t
    assert "Proposal only" in (TEAM / "team" / "APPROVALS.md").read_text()
