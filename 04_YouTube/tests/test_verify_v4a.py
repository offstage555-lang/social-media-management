"""Round-4 probes: YouTube lost-upload lookup, hold, exact owner word."""
from datetime import timedelta

import pytest

from conftest import make_account
from fake_google import FakeGoogle
from test_uploads import approve_all, pack_post
from test_verify_yt import NOW
from yt import api, uploads, yt_jobs


def _run(a, monkeypatch, t, fn):
    c = api.Client(a.env(), a.ig, t)
    monkeypatch.setattr(c, "insert_video", fn)
    return uploads.send_due(a.ig, a.env(), None, t, client=c)


def _lost_then_held(tmp_path, monkeypatch, lookup):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lookup)
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError("network: TimeoutError", 0, "network")
    t = NOW
    _run(a, monkeypatch, t, lost)
    for _ in range(40):
        t = t + timedelta(minutes=15)
        _run(a, monkeypatch, t, lost)
    return a, made, t


def _err(cl, title):
    raise api.ApiError("HTTP 500 backend", 500, "backend")


def test_v4_yt_failed_lookups_hold_never_reupload(tmp_path, monkeypatch):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, _err)
    assert len(made) == 1, len(made)
    assert uploads.held(a.ig), "never held for the owner"
    assert any(q["id"].startswith("YQ-send-") for q in yt_jobs.owner_questions(a)), yt_jobs.owner_questions(a)


def test_v4_yt_quota_refused_lookup_is_not_absent(tmp_path, monkeypatch):
    def q(cl, title):
        raise api.QuotaRefused("quota")
    a, made, t = _lost_then_held(tmp_path, monkeypatch, q)
    assert len(made) == 1, len(made)


def test_v4_yt_found_is_recorded(tmp_path, monkeypatch):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, lambda cl, title: "vidX")
    assert len(made) == 1 and not uploads.held(a.ig)


def test_v4_yt_clean_empty_never_reuploads(tmp_path, monkeypatch):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, lambda cl, title: "")
    assert len(made) == 1, len(made)            # V3 R5-1: a clean, empty lookup is no proof: never re-uploaded by itself


@pytest.mark.parametrize("w", ["resend please", "don't resend", "posted?", "re-send", "", "drop it", "\u0440osted"])
def test_v4_yt_free_text_decides_nothing(tmp_path, monkeypatch, w):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, _err)
    h = uploads.held(a.ig)[0]
    with pytest.raises((ValueError, KeyError)):
        yt_jobs.answer_question(a, h["qid"], w)
    assert uploads.held(a.ig)


def test_v4_yt_drop_never_uploads_and_resend_once(tmp_path, monkeypatch):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, _err)
    h = uploads.held(a.ig)[0]
    yt_jobs.answer_question(a, h["qid"], " DROP ")
    ok = []
    for k in range(5):
        _run(a, monkeypatch, t + timedelta(hours=k + 1), lambda *a_, **kw: ok.append(1) or {"id": "v2"})
    assert not ok and len(made) == 1


def test_v4_yt_agent_cannot_decide(tmp_path, monkeypatch):
    a, made, t = _lost_then_held(tmp_path, monkeypatch, _err)
    h = uploads.held(a.ig)[0]
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        yt_jobs.answer_question(a, h["qid"], "resend")
    monkeypatch.delenv("SMM_AGENT_RUN")
    assert uploads.held(a.ig)

