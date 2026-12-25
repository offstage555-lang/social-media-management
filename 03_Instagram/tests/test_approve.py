"""D-17: one approval command and one ledger for posts, the weekly plan and reply drafts."""
import json
from datetime import timedelta

import pytest

import helpers  # noqa: E402
from smm import approval, approve, runner



@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    (tmp_path / "edited").mkdir()
    (a.ig / "config.json").write_text(json.dumps({"edited_inbox": str(tmp_path / "edited")}))
    return a


T0 = runner.now_ist("2026-12-21T10:00:00+05:30")


def post(a, n=1, reviewed=True):
    p = a.ig / "pack" / "2026-W52" / f"post_{n}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(runner._fake_pack_post(n))
    (a.root / "edited" / f"post_{n}.mp4").write_bytes(b"v")
    (a.root / "edited" / f"post_{n}_cover.jpg").write_bytes(b"c")
    if reviewed:
        (a.ig / "checks" / f"IG_pack_r{n}.md").write_text(f"2026-W52/post_{n}.md: PASS score 9\n")
    return p


def plan(a, verdict="PASS"):
    p = a.ig / "plans" / "IG_plan_2026-12-20.md"
    p.write_text(runner.FAKE_PLAN.format(week="2026-W52", date="2026-12-20"))
    (a.ig / "checks" / "IG_plan_review_2026-12-20.md").write_text(f"Verdict: {verdict}\n(RR-01)\n")
    return p


def reply(a, text="Good question. The full episode covers it; what is your biggest blocker?", kind="comment_reply", received="2026-12-21T03:00:00+00:00"):
    src = "comment" if kind != "dm" else "dm"
    (a.ig / "community" / "items_seen.csv").write_text(f"item,source,target,received,thread,text\nc1,{src},c1,{received},m1,How do banks check operators?\n")
    f = a.ig / "community" / "IG_comment-drafts_2026-12-21_1000.md"
    f.write_text(f"## item c1\nkind: {kind}\ntarget: c1\nreceived: {received}\nlabel: question\ntemplate: T-01\ndraft: {text}\n")
    return f


def test_list_shows_posts_plan_and_replies_with_sha(acc, capsys):
    post(acc); plan(acc); reply(acc)
    approve.main(["--account", "demo", "list", "--now", T0.isoformat()])
    out = capsys.readouterr().out
    assert "P-" in out and "W-" in out and "R-" in out and "sha256:" in out and "text: Good question" in out
    assert "to:   public reply under comment c1" in out and "How do banks check operators" in out


def test_unreviewed_or_failing_items_are_not_listed(acc):
    post(acc, reviewed=False); plan(acc, verdict="FAIL")
    assert approval.pending(acc.ig, None, T0) == []


def test_yes_writes_one_ledger_row_with_relative_path_and_media_hash(acc):
    p = post(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    row = approval.decide(acc.ig, i["id"], "yes", by="owner-chat", now=T0)
    assert row["path"] == "pack/2026-W52/post_1.md" and row["media_sha256"].startswith("post_1.mp4:")
    assert helpers.is_approved(acc.ig, p, T0 + timedelta(hours=47))
    assert not helpers.is_approved(acc.ig, p, T0 + timedelta(hours=49))          # a yes lasts 48 h
    assert approval.pending(acc.ig, None, T0) == []


def test_yes_refused_without_media(acc):
    post(acc)
    (acc.root / "edited" / "post_1.mp4").unlink()
    i = approval.pending(acc.ig, None, T0)[0]
    with pytest.raises(approval.Refused, match="media not in the edited inbox"):
        approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)


def test_no_after_yes_revokes(acc):
    p = post(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)
    approval.decide(acc.ig, i["id"], "no", by="o", why="wrong guest name", now=T0 + timedelta(hours=1))
    assert not helpers.is_approved(acc.ig, p, T0 + timedelta(hours=2))


def test_edit_is_the_owners_version_approved_as_given(acc, tmp_path):
    p = post(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    new = p.read_text().replace("Our guest explains", "Our guest shows")
    row = approval.decide(acc.ig, i["id"], "edit", by="o", new_text=new, now=T0)
    assert p.read_text() == new and row["sha256"] == approval.file_hash(p)
    assert list((acc.board / "edits").glob("*post_1.md"))                      # the original is kept for OWNER_TASTE


def test_unanswered_item_expires_after_48_hours_and_can_be_relisted(acc):
    post(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    later = T0 + timedelta(hours=49)
    assert approval.pending(acc.ig, None, later)[0]["expired"]
    with pytest.raises(approval.Refused, match="expired"):
        approval.decide(acc.ig, i["id"], "yes", by="o", now=later)
    approval.relist(acc.ig, i["id"], later)
    approval.decide(acc.ig, i["id"], "yes", by="o", now=later)


def test_plan_yes_lasts_until_next_sunday_10_ist(acc):
    plan(acc)
    i = approval.pending(acc.ig, None, T0)[0]                      # T0 = Monday 21 Dec 10:00 IST
    approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)
    assert approval.plan_pass(acc.ig, runner.now_ist("2026-12-27T09:59:00+05:30"))
    assert approval.plan_pass(acc.ig, runner.now_ist("2026-12-27T10:01:00+05:30")) is None


def test_old_plan_yes_does_not_cover_a_newer_plan(acc):
    """Verify B2: the pass is tied to this week's plan file."""
    plan(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)
    new = acc.ig / "plans" / "IG_plan_2026-12-27.md"
    new.write_text(runner.FAKE_PLAN.format(week="2026-W53", date="2026-12-27"))
    assert approval.plan_pass(acc.ig, runner.now_ist("2026-12-22T10:00:00+05:30")) is None


def test_reply_yes_refused_outside_metas_window(acc):
    reply(acc, kind="private_reply", received="2026-12-10T00:00:00+00:00")
    assert approval.pending(acc.ig, None, T0)[0]["expired"]
    i = approval.pending(acc.ig, None, T0)[0]
    with pytest.raises(approval.Refused, match="window"):
        approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)


def test_reply_edit_replaces_the_text_that_will_be_sent(acc):
    f = reply(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    row = approval.decide(acc.ig, i["id"], "edit", by="o", new_text="Thanks! Which market are you in?", now=T0)
    assert "draft: Thanks! Which market are you in?" in f.read_text() and "template: owner" in f.read_text()
    assert row["kind"] == "reply" and row["id"].startswith("R-")


def test_cli_no_needs_a_reason_and_yes_prints_approved(acc, capsys):
    post(acc)
    i = approval.pending(acc.ig, None, T0)[0]
    with pytest.raises(SystemExit):
        approve.main(["--account", "demo", "no", i["id"]])
    assert approve.main(["--account", "demo", "yes", i["id"], "--now", T0.isoformat()]) == 0
    assert "APPROVED" in capsys.readouterr().out


def test_telegram_hook_is_the_same_two_functions():
    assert callable(approval.pending) and callable(approval.decide)
    assert "Telegram" in approval.__doc__ and "decide(" in approval.__doc__


def test_reply_recipient_comes_from_the_collected_item_not_the_draft(acc, capsys):
    """Verify B6: a draft cannot redirect a DM or reopen a closed window."""
    (acc.ig / "community" / "items_seen.csv").write_text(
        "item,source,target,received,thread,text\nd1,dm,igsid7,2026-12-21T03:00:00+00:00,t1,Can we talk?\n")
    f = acc.ig / "community" / "IG_dm-drafts_x.md"
    f.write_text("## item d1\nkind: dm\ntarget: 99999_attacker\nreceived: 2026-12-21T04:00:00+00:00\nlabel: lead\ntemplate: T-3\ndraft: Sure, call me.\n")
    assert approval.pending(acc.ig, None, T0) == []                       # not listed
    i = approval.find(acc.ig, [x for x in approval.items(acc.ig) if x["kind"] == "reply"][0]["id"])
    assert any("collected recipient igsid7" in p for p in i["problems"])
    with pytest.raises(approval.Refused):
        approval.decide(acc.ig, i["id"], "yes", by="o", now=T0)
    f.write_text("## item d1\nkind: dm\ntarget: igsid7\nreceived: 2026-12-21T03:00:00+00:00\nlabel: lead\ntemplate: T-3\ndraft: Sure, happy to talk.\n")
    approve.main(["--account", "demo", "show", approval.pending(acc.ig, None, T0)[0]["id"]])
    assert "TO: DM to user igsid7" in capsys.readouterr().out
