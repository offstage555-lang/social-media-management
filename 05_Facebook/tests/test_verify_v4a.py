"""Round-4 probes (safety/posting). Each asserts the SAFE behaviour."""
import pytest

from fb import collab, fb_jobs, sender
from smm_core import fileio, questions, runner
from test_collab import GUEST_PAGE, T, _asked, g  # noqa: F401
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401
from fbtest import approve_all, pack_post

TRICKS = ["yes.", "yes!", "y", "ok", "yes please", "yes\u200b", "\uff59\uff45\uff53", "yes\nno", "no yes", "yes yes", "yes, if he agrees",
          "yess", "ye s", "'yes'", "\"yes\"", "yes?", "YES but later", "haan", "sure", "granted", "yes -- no", "y e s", "true", "1"]


@pytest.mark.parametrize("w", TRICKS)
def test_v4_collab_only_exact_yes_grants(tmp_path, g, w):  # noqa: F811
    a, q = _asked(tmp_path, g)
    try:
        fb_jobs.answer_question(a, q["id"], w, now=T)
    except ValueError:
        pass
    assert collab.permissions(a.ig).get(GUEST_PAGE, {}).get("status") != "granted", repr(w)
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 0


@pytest.mark.parametrize("w", ["YES", " yes ", "Yes\t", "\nyes\n"])
def test_v4_collab_case_whitespace_yes_still_one_invite(tmp_path, g, w):  # noqa: F811
    a, q = _asked(tmp_path, g)
    fb_jobs.answer_question(a, q["id"], w, now=T)
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 1
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 0


def test_v4_collab_agent_cannot_answer(tmp_path, g, monkeypatch):  # noqa: F811
    a, q = _asked(tmp_path, g)
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        fb_jobs.answer_question(a, q["id"], "yes", now=T)
    rc, _ = questions.done(a.name, q["id"], "yes")
    assert rc != 0
    monkeypatch.delenv("SMM_AGENT_RUN")
    assert GUEST_PAGE not in collab.permissions(a.ig)


def test_v4_agent_written_permission_reverted_and_legacy_inputs_ignored(tmp_path):
    from conftest import make_account
    a = make_account(tmp_path)
    row = {"page_id": GUEST_PAGE, "guest": "G", "status": "granted", "by": "owner-chat", "at": "2026-12-29T10:00:00+00:00", "words": "yes"}
    (a.ig / "board").mkdir(parents=True, exist_ok=True)
    snap = runner._walk(a)
    fileio.append_row(a.ig / collab.PERM, collab.PERM_FIELDS, row)
    fileio.append_row(a.ig / "inputs" / "collab_permissions.csv", collab.PERM_FIELDS, row)
    bad = runner.sandbox_verify(a, snap)
    assert bad
    assert collab.permissions(a.ig).get(GUEST_PAGE, {}).get("status") != "granted"
    _, deny = runner.allowed_tools(a, "fb-writer")
    assert f"Write(accounts/{a.name}/facebook/{collab.PERM})" in deny.split() or f"Write(accounts/{a.name}/facebook/board/**)" in deny.split(), \
        [x for x in deny.split() if "collab" in x or "board" in x][:8]


def _held(a, sha="cd" * 32):
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": "2026-12-29T10:00:00+00:00", "path": "pack/x.md", "sha256": sha, "kind": "text",
                                                            "object_id": "", "scheduled_at": "2026-12-29T12:00", "status": "held", "note": ""})
    return sha


@pytest.mark.parametrize("w", ["resend please", "re-send", "re send", "don't resend", "resend?", "resend.", "posted?", "not posted",
                               "drop it", "RESEND later", "resendd", "\u0440esend", "", "   "])
def test_v4_held_post_free_text_decides_nothing(tmp_path, net, w):  # noqa: F811
    s = Scripted({}, {})
    net.append(s)
    a = acct(tmp_path, s)
    sha = _held(a)
    qid = f"FQ-send-{sha[:8]}"
    with pytest.raises((ValueError, KeyError)):
        fb_jobs.answer_question(a, qid, w)
    assert sender.latest(a.ig)[sha]["status"] == "held", repr(w)
    rc, _ = questions.done(a.name, qid, w)
    assert rc != 0 and sender.latest(a.ig)[sha]["status"] == "held"


def test_v4_held_post_drop_never_sent_and_resend_once(tmp_path, net):  # noqa: F811
    s = Scripted({"/feed": lambda i, q, b: (502, {"error": {"message": "x"}})},
                 {"/published_posts": lambda: (500, {"error": {"message": "down"}}), "/scheduled_posts": lambda: (500, {"error": {"message": "down"}})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    h0 = 10
    for k in range(12):                                  # lost answer, then lookups fail with backoff, then held
        sender.send_due(a.root, a.name, None, t(h0 + k // 2, 30 * (k % 2)))
    hs = sender.held(a.ig)
    assert hs and s.n("/feed") == 1, (hs, s.n("/feed"))
    assert fb_jobs.answer_question(a, hs[0]["qid"], " Drop ")
    for k in range(3):
        sender.send_due(a.root, a.name, None, t(20, 10 * k))
    assert s.n("/feed") == 1


def test_v4_transient_variants_never_resent(tmp_path, net):  # noqa: F811
    for err in ({"message": "unknown", "code": 1}, {"message": "x", "code": 100, "error_subcode": 99},
                {"message": "x", "code": 368, "is_transient": True}):
        s = Scripted({"/feed": lambda i, q, b, e=err: (400, {"error": e}) if i == 1 else (200, {"id": f"{PAGE}_{i}"})},
                     {"/published_posts": lambda: (500, {"error": {"message": "down"}}), "/scheduled_posts": lambda: (500, {"error": {"message": "down"}})})
        net.append(s)
        d = tmp_path / str(err.get("code"))
        d.mkdir()
        a = acct(d, s)
        pack_post(a, "text")
        approve_all(a)
        for m in (0, 15, 30, 45):
            sender.send_due(a.root, a.name, None, t(10, m))
        assert s.n("/feed") == 1, (err, s.n("/feed"))


def test_v4_comment_reply_transient_400_never_resent(tmp_path, net):  # noqa: F811
    from test_community import block, drafts
    from test_verify_fb_round2 import _community, _approve_replies
    from fb import community
    from datetime import timedelta
    s = Scripted({"/comments": lambda i, q, b: (400, {"error": {"message": "x", "code": 2, "is_transient": True}}) if i == 1 else (200, {"id": "r"})},
                 {"/comments": lambda: (200, {"data": [{"id": "o", "message": "other"}], "paging": {"next": "http://x", "cursors": {"after": "c"}}})})
    net.append(s)
    a = _community(tmp_path, s)
    src = community.sources(a.ig)
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "comment_reply", "c1", src["c1"]["received"])])
    w = runner.now_ist("2026-12-29T11:00:00+00:00")
    _approve_replies(a, w)
    for k in range(8):
        community.send(a.root, a.name, now=w + timedelta(minutes=20 * k))
    assert s.n("c1/comments") == 1, s.n("c1/comments")


def test_v4_refused_collab_retried_and_shown(tmp_path, g):  # noqa: F811
    a, q = _asked(tmp_path, g)
    path = "/77788899900/collaborators"
    g.fail[path] = {"error": {"message": "Invalid target", "code": 100}, "times": 10}
    fb_jobs.answer_question(a, q["id"], "yes", now=T)
    collab.send_due(a.root, a.name, now=T)
    st = collab.stuck(a.ig, T)
    assert any("refused" in x and "tried again" in x for x in st), st
    for _ in range(4):
        collab.send_due(a.root, a.name, now=T)
    assert len(g.posts_to("77788899900/collaborators")) + len([1 for r in fileio.read_rows(a.ig / collab.LOG) if r.get("status") == "failed"]) >= 3
    fails = [r for r in fileio.read_rows(a.ig / collab.LOG) if r.get("status") == "failed"]
    assert len(fails) == 3, len(fails)
    assert any("no more tries" in x for x in collab.stuck(a.ig, T))
    todo = " ".join(fb_jobs.owner_todo(a)) if hasattr(fb_jobs, "owner_todo") else ""
    assert "refused" in todo, todo[:300]


def test_v4_lost_every_time_and_lookup_never_matches_sends_at_most_twice(tmp_path, net):  # noqa: F811
    """Every /feed answer is lost (Meta made each post) and the lookup never matches (e.g. Meta changed the text)."""
    s = Scripted({"/feed": lambda i, q, b: (502, {"error": {"message": "x"}})},
                 {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for k in range(24):
        sender.send_due(a.root, a.name, None, t(10 + k // 4, 15 * (k % 4)))
    assert s.n("/feed") == 1, s.n("/feed")               # V3 R5-1: never resent by itself: exactly 1


def test_v4_comment_reply_lost_every_time_sends_at_most_twice(tmp_path, net):  # noqa: F811
    from test_community import block, drafts
    from test_verify_fb_round2 import _community, _approve_replies
    from fb import community
    from datetime import timedelta
    s = Scripted({"/comments": lambda i, q, b: (502, {"error": {"message": "x"}})}, {"/comments": lambda: (200, {"data": []})})
    net.append(s)
    a = _community(tmp_path, s)
    src = community.sources(a.ig)
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "comment_reply", "c1", src["c1"]["received"])])
    w = runner.now_ist("2026-12-29T11:00:00+00:00")
    _approve_replies(a, w)
    for k in range(20):
        community.send(a.root, a.name, now=w + timedelta(minutes=20 * k))
    assert s.n("c1/comments") == 1, s.n("c1/comments")   # V3 R5-1: exactly 1
