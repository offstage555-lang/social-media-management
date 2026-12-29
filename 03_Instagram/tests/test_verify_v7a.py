"""Round-7 IG probes: reply records + ledger copy deleted; Postiz post records deleted."""
import pytest

from test_community import _approve_all, acc, drafts, graph, iso  # noqa: F401
from smm import community
from smm_core import lost_answer


@pytest.mark.parametrize("gone", [("sent", "copy"), ("ledger", "copy"), ("sent", "ledger", "copy")])
def test_v7_ig_reply_deletions(acc, monkeypatch, gone):  # noqa: F811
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
    f = {"sent": "community/sent.csv", "ledger": lost_answer.LEDGER, "copy": lost_answer.LEDGER_COPY}
    for g in gone:
        (acc.ig / f[g]).unlink(missing_ok=True)
    for _ in range(4):
        community.send(acc.root, acc.name)
    assert len(posts) == 1 or gone == ("sent", "ledger", "copy"), (gone, posts)
    if gone == ("sent", "ledger", "copy"):
        print("ALL-RECORDS", len(posts))
