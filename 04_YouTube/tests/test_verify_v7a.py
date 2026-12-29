"""Round-7 YT probes: ledger + copy deletions; YT API <-> Postiz switch after a lost answer."""
import json
from datetime import timedelta

import pytest

from fake_postiz import FakePostiz
from smm_core import approval, lost_answer
from test_verify_yt import NOW, pp
from test_verify_v6a import _drive, _run, _setup
from yt import uploads


def _f(a):
    return {"log": uploads.api_log(a.ig), "ledger": a.ig / lost_answer.LEDGER, "copy": a.ig / lost_answer.LEDGER_COPY,
            "pub": a.ig / "board" / "published.csv"}


@pytest.mark.parametrize("gone", [("log", "ledger"), ("log", "copy"), ("ledger", "copy"), ("log", "ledger", "pub"), ("ledger", "copy", "pub")])
def test_v7_yt_deletions(tmp_path, monkeypatch, gone):
    a, made, lost = _setup(tmp_path, monkeypatch)
    t = _drive(a, monkeypatch, NOW, lost, 1)
    for g in gone:
        _f(a)[g].unlink(missing_ok=True)
    _drive(a, monkeypatch, t, lost, 10)
    assert len(made) == 1, (gone, len(made))


def _switch(a, to):
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["youtube"]["sender"] = to
    (a.dir / "config.json").write_text(json.dumps(cfg))


def test_v7_yt_api_lost_then_switch_to_postiz(tmp_path, monkeypatch):
    a, made, lost = _setup(tmp_path, monkeypatch)
    _drive(a, monkeypatch, NOW, lost, 8)
    assert uploads.held(a.ig)
    f = FakePostiz()
    try:
        _switch(a, "postiz")
        env = (a.dir / ".env").read_text()
        (a.dir / ".env").write_text(env + f"\nPOSTIZ_API_URL={f.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
        post = next(a.ig.glob("pack/**/post_1.md"))
        out = pp(a, "send", "--file", post.relative_to(a.root).as_posix())
        print("OUT", out); assert not f.posts, (out, len(f.posts))
    finally:
        f.close()


def test_v7_yt_postiz_lost_then_switch_to_api(tmp_path, monkeypatch):
    from conftest import make_account
    from fake_google import FakeGoogle
    from test_uploads import approve_all, pack_post
    from yt import api
    a = make_account(tmp_path, sender="postiz")
    post = pack_post(a, 1, at="")
    approve_all(a)
    sha = approval.file_hash(post)
    lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "start", "youtube")
    lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "lost", "HTTP 502")
    _switch(a, "api")
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    made = []
    t = NOW
    for _ in range(12):
        t = t + timedelta(minutes=30)
        _run(a, monkeypatch, t, lambda *a_, **k: made.append(1) or {"id": "dup", "status": {"privacyStatus": "private"}})
    assert not made, len(made)
