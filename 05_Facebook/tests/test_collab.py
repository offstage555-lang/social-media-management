"""FC-10 / D-10: a Collab invite goes out only after the guest's permission is recorded from the owner's own words, and
only once the post is live; a no or a cleared question means no invite, ever."""
import pytest

from conftest import make_account
from fake_graph import FakeGraph
from fbtest import approve_all, pack_post
from fb import collab, fb_jobs
from smm_core import fileio, runner

GUEST_PAGE = "555666777888"
T = runner.now_ist("2026-12-29T12:00:00+00:00")


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    f = FakeGraph()
    yield f
    f.close()


def collab_post(a, n=1, page=GUEST_PAGE):
    f = pack_post(a, "reel", n=n)
    f.write_text(f.read_text().replace("Collab invite: no", "Collab invite: yes").replace("Guest consent: n/a", "Guest consent: yes")
                 .replace("Collab page: none", f"Collab page: {page}"))
    from fbtest import review
    review(a)
    return f


def live(a, f, vid="77788899900"):
    from smm_core import approval
    rel = f.relative_to(a.ig).as_posix()
    fileio.append_row(a.ig / "board" / "published.csv", ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"],
                      {"time": "2026-12-29T11:00:00+00:00", "path": rel, "sha256": approval.file_hash(f), "mode": "published",
                       "scheduled_at": "2026-12-29T11:00:00+00:00", "postiz_post_id": "p1", "note": f"https://www.facebook.com/reel/{vid}"})


def _asked(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    f = collab_post(a)
    approve_all(a)
    live(a, f)
    assert collab.due(a.ig, T) == []
    qs = fb_jobs.owner_questions(a, T)
    q = next(x for x in qs if x["id"].startswith("FQ-") and x["id"] != fb_jobs.AUTOSHARE_Q)
    assert GUEST_PAGE in q["text"]
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 0 and not g.sent
    return a, q


def test_no_permission_no_invite_but_a_question(tmp_path, g):
    _asked(tmp_path, g)


def test_the_owners_yes_records_permission_then_the_invite_goes_once(tmp_path, g):
    a, q = _asked(tmp_path, g)
    with pytest.raises(ValueError):                                         # V3: a sentence decides nothing
        fb_jobs.answer_question(a, q["id"], "yes, Jane confirmed on the call", now=T)
    assert GUEST_PAGE not in collab.permissions(a.ig)
    out = fb_jobs.answer_question(a, q["id"], "yes", now=T)
    assert "recorded" in out
    assert collab.permissions(a.ig)[GUEST_PAGE]["status"] == "granted"
    r = collab.send_due(a.root, a.name, now=T)
    assert r["sent"] == 1
    inv = g.posts_to("77788899900/collaborators")
    assert len(inv) == 1 and inv[0]["q"]["target_id"] == GUEST_PAGE
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 0             # once


def test_a_no_or_a_cleared_question_is_never_sent(tmp_path, g):
    a, q = _asked(tmp_path, g)
    with pytest.raises(ValueError):                                         # no word: no decision, asked again
        fb_jobs.answer_question(a, q["id"], "", now=T)
    assert [x for x in fb_jobs.owner_questions(a, T) if x["id"] == q["id"]]
    fb_jobs.answer_question(a, q["id"], "no", now=T)
    assert collab.permissions(a.ig)[GUEST_PAGE]["status"] == "declined"
    assert collab.send_due(a.root, a.name, now=T)["sent"] == 0 and not g.sent
    assert not [x for x in fb_jobs.owner_questions(a, T) if x["id"] == q["id"]]


def test_not_live_yet_waits_and_an_agent_cannot_grant(tmp_path, g, monkeypatch):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    collab_post(a)
    approve_all(a)
    collab.record(a.ig, GUEST_PAGE, "Jane Doe", "granted", "owner", "yes", T)
    assert collab.due(a.ig, T) == []                                       # no video id: not live
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        collab.record(a.ig, GUEST_PAGE, "Jane Doe", "granted", "agent", "yes", T)
    with pytest.raises(PermissionError):
        fb_jobs.answer_question(a, "FQ-x", "yes")


def test_at_most_10_invites_a_day(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    files = []
    for n in range(1, 13):
        files.append(collab_post(a, n=n, page=f"5556667778{n:02d}"))
    approve_all(a)
    for n, f in enumerate(files, 1):
        live(a, f, vid=f"7778889990{n:02d}")
        collab.record(a.ig, f"5556667778{n:02d}", "Jane Doe", "granted", "owner", "yes", T)
    r = collab.send_due(a.root, a.name, now=T)
    assert r["sent"] == 10 and any("10 Collab invites" in s for s in r["skipped"])


def test_the_autoshare_question_is_asked_while_instagram_is_on(tmp_path):
    import json
    from conftest import PROFILE
    p = json.loads(json.dumps(PROFILE))
    p["platforms"]["instagram"]["enabled"] = True
    a = make_account(tmp_path, prof=p)
    assert any(q["id"] == fb_jobs.AUTOSHARE_Q for q in fb_jobs.owner_questions(a))
    assert any("Share to Facebook" in t for t in fb_jobs.owner_todo(a))
    for words in ("yes, it is off", "ok, not yet", "done? no", "not off", "off"):     # V3 C-5: only the exact word
        with pytest.raises(ValueError):
            fb_jobs.answer_question(a, fb_jobs.AUTOSHARE_Q, words)
        assert any(q["id"] == fb_jobs.AUTOSHARE_Q for q in fb_jobs.owner_questions(a))
    fb_jobs.answer_question(a, fb_jobs.AUTOSHARE_Q, "yes")
    assert not any(q["id"] == fb_jobs.AUTOSHARE_Q for q in fb_jobs.owner_questions(a))
