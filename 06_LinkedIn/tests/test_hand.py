"""By-hand posts (D-37, LD-04, LD-07): the newsletter, polls without an API sender, Page posts with no Page sender. Listed
with a slot, the attempt ledger holds the version (no other sender ever sends it), the owner answers posted or drop."""
import json

import pytest

from conftest import PROFILE, make_account
from litest import approve_all, pack_post
from li import hand, li_jobs
from smm_core import approval, fileio, lost_answer, runner


def due(a, at="2026-12-29T11:00:00+00:00"):
    from smm_core import profile
    profile.activate(a.dir)
    return hand.due(a.root, a.name, None, runner.now_ist(at))


def test_newsletter_is_listed_once_with_its_slot_and_a_question(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "newsletter")
    approve_all(a, "2027-01-10T17:00:00+00:00")                                 # Sunday of a newsletter week
    notes = due(a, "2027-01-10T18:00:00+00:00")
    assert any("by hand (HOST newsletter)" in n for n in notes), notes
    assert due(a, "2027-01-10T19:00:00+00:00") == []                           # listed once
    w = hand.waiting(a.ig)
    assert len(w) == 1 and w[0]["qid"].startswith("LQ-hand-") and w[0]["scheduled_at"].startswith("2027-01-11")
    sha = approval.file_hash(post)
    assert lost_answer.ledger_state(a.ig, lost_answer.post_key(sha)) == "unknown"     # no automatic sender may take it
    todo = " ".join(li_jobs.owner_todo(a))
    assert "LQ-hand-" in todo and post.relative_to(a.ig).as_posix() in todo
    qs = li_jobs.owner_questions(a)
    q = next(x for x in qs if x["id"].startswith("LQ-hand-"))
    assert q["choices"] == ["posted", "drop"]
    with pytest.raises(ValueError):
        li_jobs.answer_question(a, q["id"], "yes I posted it")
    slot = fileio.parse_time(hand.waiting(a.ig)[0]["scheduled_at"])
    with pytest.raises(ValueError, match="slot"):                          # round 3 B R3-L4: days before its slot
        li_jobs.answer_question(a, q["id"], "posted", now=slot - __import__("datetime").timedelta(days=2))
    li_jobs.answer_question(a, q["id"], "posted", now=slot)
    assert hand.waiting(a.ig) == [] and lost_answer.ledger_state(a.ig, lost_answer.post_key(sha)) == "sent"
    assert fileio.read_rows(a.ig / "board" / "published.csv")[-1]["mode"] == "published"


def test_a_page_post_goes_by_hand_when_the_page_has_no_sender(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["page_sender"] = "hand"
    a = make_account(tmp_path, prof=prof)
    pack_post(a, "page")
    pack_post(a, "text", n=2)
    approve_all(a)
    due(a)
    w = hand.waiting(a.ig)
    assert [x["author"] for x in w] == ["page"]
    li_jobs.answer_question(a, w[0]["qid"], "drop")
    assert hand.waiting(a.ig) == []
    assert lost_answer.ledger_state(a.ig, lost_answer.post_key(w[0]["sha256"])) == "dropped"


def test_runner_publish_due_skips_routed_posts_quietly(tmp_path):
    a = make_account(tmp_path)
    pack_post(a, "poll")
    approve_all(a)
    ok, kind, note = runner.publish_due(a, fake=True, now=runner.now_ist("2026-12-29T11:00:00+00:00"))
    assert "refused" not in note and fileio.read_rows(a.ig / "board" / "published_dryrun.csv") == []


def test_agent_run_cannot_list_or_answer(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    pack_post(a, "newsletter")
    approve_all(a)
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert due(a)[0].startswith("REFUSED")
    with pytest.raises(PermissionError):
        li_jobs.answer_question(a, "LQ-hand-00000000", "posted")
