"""VERIFY_FB R2-H1: after a lost answer only the lookup is retried (with backoff); a failed or refused lookup never
resends; after LOOKUP_CAP lookups the post is held and the owner decides (posted, resend or drop) through CUE."""
from datetime import timedelta

import pytest

from test_verify_fb_round2 import PAGE, Scripted, acct, approve_all, first_502_then_ok, net, pack_post, t  # noqa: F401
from fb import fb_jobs, sender
from smm_core import runner


def _down():
    return 500, {"error": {"message": "down"}}


def test_failed_lookups_back_off_then_hold_for_the_owner(tmp_path, net):  # noqa: F811
    s = Scripted({"/feed": first_502_then_ok}, {"/published_posts": _down, "/scheduled_posts": _down})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    t0 = t(10)
    for m in range(0, 8 * 60, 5):                      # 8 hours of 5-minute runs
        sender.send_due(a.root, a.name, None, t0 + timedelta(minutes=m))
    assert s.n("/feed") == 1
    assert len(s.gets) <= 2 * sender.LOOKUP_CAP * 3      # backoff: a handful of lookups, not one every run
    st = [r["status"] for r in sender.latest(a.ig).values()]
    assert st == ["held"]
    acc = runner.Account(a.name, a.root)
    qs = [q for q in fb_jobs.owner_questions(acc) if q["id"].startswith("FQ-send-")]
    assert len(qs) == 1 and "posted" in qs[0]["text"]
    assert any("FQ-send-" in x for x in fb_jobs.owner_todo(acc))
    assert qs[0]["choices"] == ["posted", "resend", "drop"]
    for words in ("hmm not sure", "don't send it", "do not post it", "not there", "nahi hai", "not posted", "it is not live", "resend it please"):
        with pytest.raises(ValueError):                                    # V3 C-1: no free text, the post stays held
            fb_jobs.answer_question(acc, qs[0]["id"], words)
        assert sender.held(a.ig)
    out = fb_jobs.answer_question(acc, qs[0]["id"], "drop")
    assert "dropped" in out
    sender.send_due(a.root, a.name, None, t0 + timedelta(hours=9))
    assert s.n("/feed") == 1


def test_owner_says_resend_sends_once_and_posted_records(tmp_path, net):  # noqa: F811
    s = Scripted({"/feed": first_502_then_ok}, {"/published_posts": _down, "/scheduled_posts": _down})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    t0 = t(10)
    for m in range(0, 8 * 60, 10):
        sender.send_due(a.root, a.name, None, t0 + timedelta(minutes=m))
    acc = runner.Account(a.name, a.root)
    qid = sender.held(a.ig)[0]["qid"]
    with pytest.raises(ValueError):
        fb_jobs.answer_question(acc, qid, "resend it please")
    assert "resend" in fb_jobs.answer_question(acc, qid, "Resend")
    notes = sender.send_due(a.root, a.name, None, t0 + timedelta(hours=8, minutes=5))
    assert s.n("/feed") == 2, notes and list(sender.latest(a.ig).values())[-1]["status"] == "sent"


def test_clean_empty_lookups_never_resend_and_end_held(tmp_path, net):  # noqa: F811
    """V3 R4: a clean, empty lookup is no proof either (the post may still appear, or its text changed): never sent again
    by itself; after the lookups it is held, and only the owner's exact resend allows one more attempt."""
    s = Scripted({"/feed": lambda i, q, b: (502, {"error": {"message": "x"}})},
                 {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    t0 = t(10)
    for m in range(0, 10 * 60, 15):
        sender.send_due(a.root, a.name, None, t0 + timedelta(minutes=m))
    assert s.n("/feed") == 1 and sender.held(a.ig)
    acc = runner.Account(a.name, a.root)
    fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "resend")
    for m in range(10 * 60, 20 * 60, 15):                  # that one attempt loses its answer too: held again, no third
        sender.send_due(a.root, a.name, None, t0 + timedelta(minutes=m))
    assert s.n("/feed") == 2 and sender.held(a.ig)


def test_reel_found_by_its_video_id(tmp_path, net):  # noqa: F811
    def reels(i, q, b):
        if q.get("upload_phase") == "start":
            return 200, {"video_id": "551", "upload_url": "x"}
        return 502, {"error": {"message": "x"}}
    s = Scripted({"/video_reels": reels, "": lambda i, q, b: (200, {"success": True})},
                 {"/551": lambda: (200, {"id": "551", "published": True})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "reel", publish_at="2026-12-29 10:30")
    approve_all(a)
    for m in (0, 15):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert [r["status"] for r in sender.latest(a.ig).values()] == ["sent"]
    assert len([p for p in s.posts if p[1].get("upload_phase") == "finish"]) == 1
