"""Round-5 IG probes: a lost reply answer is never resent by itself, even with a clean empty lookup or a log edit."""
import pytest

from test_community import _approve_all, acc, drafts, graph, iso  # noqa: F401
from smm import community
from smm_core import fileio


def _patch(monkeypatch, get_answer):
    posts = []

    def fake(env, method, path, params=None, body=None, **k):
        if method == "POST":
            posts.append(path)
            return {"error": "HTTP 502 owner should resend", "http": 502}
        return get_answer(path, posts)
    monkeypatch.setattr(community, "_call", fake)
    return posts


@pytest.mark.parametrize("kind,item,target", [("comment_reply", "c1", "c1"), ("dm", "d1", "igsid7")])
def test_v5_ig_clean_empty_never_resent(acc, monkeypatch, kind, item, target):  # noqa: F811
    drafts(acc, [(item, kind, target, iso(2) if kind != "dm" else iso(3), "Good question, which market are you in?")])
    _approve_all(acc)
    posts = _patch(monkeypatch, lambda p, ps: {"data": []})
    from datetime import timedelta
    from smm_core import fileio as f
    t0 = f.utcnow()
    for k in range(30):
        community.send(acc.root, acc.name, now=t0 + timedelta(minutes=20 * k))
    assert len(posts) == 1, posts


def test_v5_ig_sent_csv_rows_removed_never_resent(acc, monkeypatch):  # noqa: F811
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?")])
    _approve_all(acc)
    posts = _patch(monkeypatch, lambda p, ps: {"data": []})
    community.send(acc.root, acc.name)
    p = acc.ig / "community" / "sent.csv"
    rows = [r for r in fileio.read_rows(p) if r.get("status") not in ("unsure", "checking", "held")]
    fileio.write_rows(p, list(fileio.read_rows(p)[0].keys()), rows)
    for _ in range(3):
        community.send(acc.root, acc.name)
    assert len(posts) == 1, posts
