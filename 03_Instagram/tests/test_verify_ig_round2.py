"""Verifier round 2 (IG parity of H1/M2): a lost answer is never resent blindly; one reply per comment/message."""
from test_community import _approve_all, acc, drafts, graph, iso  # noqa: F401
from smm import community


def _patch(monkeypatch, get_answer):
    posts = []

    def fake(env, method, path, params=None, body=None, **k):
        if method == "POST":
            posts.append(path)
            return {"error": "HTTP 502 bad gateway", "http": 502} if len(posts) == 1 else {"id": f"r{len(posts)}"}
        return get_answer(path, posts)
    monkeypatch.setattr(community, "_call", fake)
    return posts


def test_ig_comment_reply_lost_then_lookup_error_never_resent(acc, monkeypatch):  # noqa: F811
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?")])
    _approve_all(acc)
    posts = _patch(monkeypatch, lambda p, ps: {"error": "HTTP 500 down", "http": 500})
    for _ in range(4):
        community.send(acc.root, acc.name)
    assert len(posts) == 1, posts


def test_ig_comment_reply_lost_then_found_recorded(acc, monkeypatch):  # noqa: F811
    txt = "Good question, which market are you in?"
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), txt)])
    _approve_all(acc)
    posts = _patch(monkeypatch, lambda p, ps: {"data": [{"id": "r9", "text": txt, "from": {"id": "42"}}]})
    for _ in range(3):
        community.send(acc.root, acc.name)
    assert len(posts) == 1


def test_ig_dm_lost_answer_never_resent(acc, monkeypatch):  # noqa: F811
    drafts(acc, [("d1", "dm", "igsid7", iso(3), "Happy to talk. What do you have in mind?")])
    _approve_all(acc)
    posts = _patch(monkeypatch, lambda p, ps: {"data": []})
    for _ in range(3):
        community.send(acc.root, acc.name)
    assert len(posts) == 1


def test_ig_two_dm_drafts_for_one_message_send_once(acc):  # noqa: F811
    from test_community import Fake
    drafts(acc, [("d1", "dm", "igsid7", iso(3), "Happy to talk. What do you have in mind?")])
    f2 = acc.ig / "community" / "IG_dm-drafts_x_1900.md"
    f2.write_text(f"## item d1\nkind: dm\ntarget: igsid7\nreceived: {iso(3)}\nlabel: question\ntemplate: T-01\ndraft: Sure, what would you like to cover?\n")
    _approve_all(acc)
    community.send(acc.root, acc.name)
    community.send(acc.root, acc.name)
    assert [p for p, _, _ in Fake.posts].count("/v1/42/messages") == 1
