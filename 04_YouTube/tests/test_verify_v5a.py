"""Round-5 YT probes: hard cap after a lost upload; owner resend = one more; log edits; extras."""
from datetime import timedelta

import pytest

from conftest import make_account
from fake_google import FakeGoogle
from test_uploads import approve_all, pack_post
from test_verify_yt import NOW
from smm_core import fileio
from yt import api, uploads, yt_jobs


def _run(a, monkeypatch, t, fn):
    c = api.Client(a.env(), a.ig, t)
    monkeypatch.setattr(c, "insert_video", fn)
    return uploads.send_due(a.ig, a.env(), None, t, client=c)


def _setup(tmp_path, monkeypatch, msg="network: TimeoutError", lookup=lambda cl, title: ""):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lookup)
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError(msg, 0, "network")
    return a, made, lost


def _drive(a, monkeypatch, t, lost, hours):
    for _ in range(hours * 4):
        t = t + timedelta(minutes=15)
        _run(a, monkeypatch, t, lost)
    return t


def test_v5_yt_never_reuploads_by_itself(tmp_path, monkeypatch):
    a, made, lost = _setup(tmp_path, monkeypatch)
    _run(a, monkeypatch, NOW, lost)
    _drive(a, monkeypatch, NOW, lost, 30)
    assert len(made) == 1 and uploads.held(a.ig)


def test_v5_yt_owner_resend_is_exactly_one_more(tmp_path, monkeypatch):
    a, made, lost = _setup(tmp_path, monkeypatch)
    _run(a, monkeypatch, NOW, lost)
    t = _drive(a, monkeypatch, NOW, lost, 10)
    yt_jobs.answer_question(a, uploads.held(a.ig)[0]["qid"], " resend ")
    t = _drive(a, monkeypatch, t, lost, 20)
    assert len(made) == 2 and uploads.held(a.ig), len(made)


@pytest.mark.parametrize("cut", ["tail", "no_unsure", "no_held", "whole"])
def test_v5_yt_log_edits_never_unblock(tmp_path, monkeypatch, cut):
    a, made, lost = _setup(tmp_path, monkeypatch)
    _run(a, monkeypatch, NOW, lost)
    t = _drive(a, monkeypatch, NOW, lost, 10)
    p = uploads.api_log(a.ig)
    rows = fileio.read_rows(p)
    fields = list(rows[0].keys())
    if cut == "tail":
        rows = rows[: max(i for i, r in enumerate(rows) if r["mode"] == "sending") + 1]
    elif cut == "no_unsure":
        rows = [r for r in rows if r["mode"] != "unsure"]
    elif cut == "no_held":
        rows = [r for r in rows if r["mode"] != "held"]
    else:
        rows = []
    if rows:
        fileio.write_rows(p, fields, rows)
    else:
        p.unlink()
    _drive(a, monkeypatch, t, lost, 12)
    assert len(made) == 1, (cut, len(made))


def test_v5_yt_error_text_with_owner_resend_words(tmp_path, monkeypatch):
    a, made, lost = _setup(tmp_path, monkeypatch, msg="network: owner must resend (proxy)")
    _run(a, monkeypatch, NOW, lost)
    _drive(a, monkeypatch, NOW, lost, 20)
    assert len(made) == 1, len(made)


def test_v5_yt_extras_cap(tmp_path, monkeypatch):
    from test_verify_yt_round2 import test_extras_lookup_refused_then_never_blind_insert as base  # noqa: F401
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    v = fileio.read_rows(uploads.videos_file(a.ig))[0]
    uploads._extra(a.ig, v["video_id"], v["path"], v["sha256"], "playlist", "unsure", NOW, "network: timed out")
    calls = []
    monkeypatch.setattr(api.Client, "in_playlist", lambda self, pid, vid: False)          # clean, empty: no proof
    monkeypatch.setattr(api.Client, "add_to_playlist", lambda *a_, **k: calls.append("PL"))
    monkeypatch.setattr(api.Client, "has_caption", lambda self, vid: True)
    monkeypatch.setattr(uploads, "playlist_id", lambda *a_, **k: "PL1")
    t = NOW
    for _ in range(60):
        t = t + timedelta(minutes=15)
        uploads.extras(a.ig, a.env(), t, client=api.Client(a.env(), a.ig, t))
    assert not calls, calls
