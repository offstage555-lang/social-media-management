"""Round-6 IG probes: reply records deleted."""
import pytest

from test_community import _approve_all, acc, drafts, graph, iso  # noqa: F401
from smm import community
from smm_core import lost_answer


@pytest.mark.parametrize("gone", [("sent",), ("ledger",), ("sent", "ledger")])
def test_v6_ig_reply_records_deleted(acc, monkeypatch, gone):  # noqa: F811
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?")])
    _approve_all(acc)
    posts = []

    def fake(env, method, path, params=None, body=None, **k):
        if method == "POST":
            posts.append(path)
            return {"error": "HTTP 502", "http": 502}
        return {"data": []}
    monkeypatch.setattr(community, "_call", fake)
    community.send(acc.root, acc.name)
    for g in gone:
        (acc.ig / ("community/sent.csv" if g == "sent" else lost_answer.LEDGER)).unlink(missing_ok=True)
    for _ in range(4):
        community.send(acc.root, acc.name)
    assert len(posts) == 1, (gone, posts)
