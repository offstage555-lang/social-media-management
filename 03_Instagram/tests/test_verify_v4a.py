"""Round-4 IG probes: Meta transient 400 and a paginated lookup never cause a second reply."""
import pytest

from test_community import _approve_all, acc, drafts, graph, iso  # noqa: F401
from smm import community, graph as g


def _patch(monkeypatch, first, get_answer):
    posts = []

    def fake(env, method, path, params=None, body=None, **k):
        if method == "POST":
            posts.append(path)
            return first if len(posts) == 1 else {"id": f"r{len(posts)}"}
        return get_answer(path, posts)
    monkeypatch.setattr(community, "_call", fake)
    return posts


@pytest.mark.parametrize("first", [{"error": "HTTP 400 code 2", "http": 400, "code": 2, "transient": True},
                                   {"error": "HTTP 400 code 1", "http": 400, "code": 1, "transient": True}])
def test_v4_ig_transient_400_then_paged_lookup_never_resent(acc, monkeypatch, first):  # noqa: F811
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?")])
    _approve_all(acc)
    paged = lambda p, ps: {"data": [{"id": "o", "text": "other", "from": {"id": "9"}}], "paging": {"next": "http://x", "cursors": {"after": "c"}}}  # noqa: E731
    posts = _patch(monkeypatch, first, paged)
    for _ in range(8):
        community.send(acc.root, acc.name)
    assert len(posts) == 1, posts


def test_v4_ig_graph_marks_transient_codes():
    import inspect
    src = inspect.getsource(g)
    assert "is_transient" in src and "(1, 2)" in src
