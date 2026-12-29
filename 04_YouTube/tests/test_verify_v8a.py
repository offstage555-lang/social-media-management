"""Round-8 YT: a same-video rewrite must not upload while the first upload's answer is lost/held/owner-posted."""
from datetime import timedelta

import pytest

from fake_postiz import FakePostiz
from smm_core import approval, fileio
from test_verify_yt import NOW, _rewrite, pp
from test_verify_v6a import _drive, _run, _setup
from yt import uploads, yt_jobs


@pytest.mark.parametrize("then", ["checking", "held", "posted", "resend"])
def test_v8_yt_same_video_rewrite(tmp_path, monkeypatch, then):
    a, made, lost = _setup(tmp_path, monkeypatch)
    t = _drive(a, monkeypatch, NOW, lost, 1 if then == "checking" else 8)
    if then in ("posted", "resend"):
        yt_jobs.answer_question(a, uploads.held(a.ig)[0]["qid"], then)
    first = next(a.ig.glob("pack/**/post_1.md"))
    second = _rewrite(a, first, 2)
    pend = [i for i in approval.pending(a.ig, None, t) if i["path"].endswith("post_2.md")]
    for i in pend:
        if i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
    ok = []
    t2 = t
    for _ in range(8):
        t2 = t2 + timedelta(minutes=30)
        _run(a, monkeypatch, t2, lambda *a_, **k: ok.append(1) or {"id": "v2", "status": {"privacyStatus": "private"}})
    sha2 = approval.file_hash(second)
    b_up = [r for r in fileio.read_rows(uploads.api_log(a.ig)) if r.get("sha256") == sha2 and r.get("mode") in ("sending", "queue")]
    print("CASE", then, "offered", [i.get("ready") for i in pend], "B uploads", len(b_up), "A extra", len(ok))
    assert not b_up, (then, b_up[:2])


def test_v8_yt_api_lost_then_postiz_rewrite(tmp_path, monkeypatch):
    """A lost API upload; then the owner switches to Postiz and approves a same-video rewrite: Postiz must refuse it."""
    import json
    a, made, lost = _setup(tmp_path, monkeypatch)
    t = _drive(a, monkeypatch, NOW, lost, 8)
    first = next(a.ig.glob("pack/**/post_1.md"))
    second = _rewrite(a, first, 2)
    for i in approval.pending(a.ig, None, t):
        if i["path"].endswith("post_2.md") and i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["youtube"]["sender"] = "postiz"
    (a.dir / "config.json").write_text(json.dumps(cfg))
    f = FakePostiz()
    try:
        (a.dir / ".env").write_text((a.dir / ".env").read_text() + f"\nPOSTIZ_API_URL={f.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
        out = pp(a, "send", "--file", second.relative_to(a.root).as_posix())
        print("OUT", out)
        assert not f.posts, out
    finally:
        f.close()
