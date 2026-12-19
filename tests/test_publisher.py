import shutil
from pathlib import Path

from smm import approval, publisher

FIX = Path(__file__).parent / "fixtures" / "good_post.md"


def setup(tmp_path):
    acct = tmp_path / "acct"
    post = acct / "pack" / "w1" / "post_1.md"
    post.parent.mkdir(parents=True)
    shutil.copy(FIX, post)
    return acct, post


def test_blocked_without_approval(tmp_path):
    acct, post = setup(tmp_path)
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_ready_after_approval(tmp_path):
    acct, post = setup(tmp_path)
    approval.record(acct / "board" / "approvals.csv", post, "owner")
    r = publisher.prepare(acct, post)
    assert r.ok and r.payload["mode"] == "draft"


def test_edit_after_approval_needs_new_yes(tmp_path):
    acct, post = setup(tmp_path)
    approval.record(acct / "board" / "approvals.csv", post, "owner")
    post.write_text(post.read_text().replace("week one", "week 1"))
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_checker_runs_before_send(tmp_path):
    acct, post = setup(tmp_path)
    post.write_text(post.read_text().replace("#igaming", "#casino"))
    approval.record(acct / "board" / "approvals.csv", post, "owner")
    r = publisher.prepare(acct, post)
    assert not r.ok and "checker failed" in r.reason
