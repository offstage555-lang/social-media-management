"""Round-5 probes: after a lost answer nothing is resent by itself; owner resend = exactly one more try; cap survives."""
import pytest

from fbtest import approve_all, pack_post
from fb import fb_jobs, sender
from smm_core import fileio, runner
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401

LOST = lambda i, q, b: (502, {"error": {"message": "x"}})  # noqa: E731
EMPTY = {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})}


def _drive(a, start_h, hours):
    for k in range(hours * 4):
        sender.send_due(a.root, a.name, None, t(start_h + k // 4, 15 * (k % 4)))


def _setup(tmp_path, net, feed=LOST, gets=EMPTY):  # noqa: F811
    s = Scripted({"/feed": feed}, gets)
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    return a, s


def test_v5_clean_empty_never_resends_ever(tmp_path, net):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 23)
    assert s.n("/feed") == 1 and sender.held(a.ig)


@pytest.mark.parametrize("cut", ["all_after_sending", "only_unsure", "only_held"])
def test_v5_log_edits_never_unblock(tmp_path, net, cut):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    rows = fileio.read_rows(sender.log(a.ig))
    if cut == "all_after_sending":
        i = max(i for i, r in enumerate(rows) if r["status"] == "sending")
        rows = rows[: i + 1]
    elif cut == "only_unsure":
        rows = [r for r in rows if r["status"] != "unsure"]
    else:
        rows = [r for r in rows if r["status"] != "held"]
    fileio.write_rows(sender.log(a.ig), sender.LOG_FIELDS, rows)
    _drive(a, 8, 12)
    assert s.n("/feed") == 1, (cut, s.n("/feed"))


def test_v5_whole_api_log_deleted_never_resends(tmp_path, net):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 2)
    sender.log(a.ig).unlink()
    _drive(a, 2, 10)
    assert s.n("/feed") == 1, s.n("/feed")


def test_v5_error_text_with_owner_resend_words_does_not_reset_cap(tmp_path, net):  # noqa: F811
    msg = "(#2) Service unavailable: the page owner should resend later"
    a, s = _setup(tmp_path, net, feed=lambda i, q, b: (503, {"error": {"message": msg}}),
                  gets={"/published_posts": lambda: (500, {"error": {"message": msg}}), "/scheduled_posts": lambda: (500, {"error": {"message": msg}})})
    _drive(a, 0, 20)
    assert s.n("/feed") == 1, s.n("/feed")


def test_v5_owner_resend_exactly_one_more_try_even_with_crash(tmp_path, net):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    acc = runner.Account(a.name, a.root)
    fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "RESEND")
    with pytest.raises((KeyError, ValueError)):
        fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"] if sender.held(a.ig) else "FQ-send-x", "resend")
    _drive(a, 8, 12)
    assert s.n("/feed") == 2 and sender.held(a.ig), s.n("/feed")
    fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "drop")
    _drive(a, 20, 3)
    assert s.n("/feed") == 2


def test_v5_by_field_cannot_fake_a_resend(tmp_path, net):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    acc = runner.Account(a.name, a.root)
    fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "posted", by="owner resend")
    _drive(a, 8, 4)
    assert s.n("/feed") == 1
