"""Round-6 YT probes: log/ledger deletion, cuts, forgery; extras with ledger edits."""
from datetime import timedelta

import pytest

from conftest import make_account
from fake_google import FakeGoogle
from test_uploads import approve_all, pack_post
from test_verify_yt import NOW
from smm_core import fileio, lost_answer, runner
from yt import api, uploads


def _run(a, monkeypatch, t, fn):
    c = api.Client(a.env(), a.ig, t)
    monkeypatch.setattr(c, "insert_video", fn)
    return uploads.send_due(a.ig, a.env(), None, t, client=c)


def _setup(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lambda cl, title: "")
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError("network: TimeoutError", 0, "network")
    _run(a, monkeypatch, NOW, lost)
    return a, made, lost


def _drive(a, monkeypatch, t, fn, hours):
    for _ in range(hours * 4):
        t = t + timedelta(minutes=15)
        _run(a, monkeypatch, t, fn)
    return t


def _f(a):
    return {"log": uploads.api_log(a.ig), "ledger": a.ig / lost_answer.LEDGER, "pub": a.ig / "board" / "published.csv",
            "videos": uploads.videos_file(a.ig)}


@pytest.mark.parametrize("gone", [("log",), ("ledger",), ("log", "ledger"), ("log", "pub"), ("log", "ledger", "pub")])
def test_v6_yt_delete_combinations(tmp_path, monkeypatch, gone):
    a, made, lost = _setup(tmp_path, monkeypatch)
    t = _drive(a, monkeypatch, NOW, lost, 1)
    for g in gone:
        _f(a)[g].unlink(missing_ok=True)
    _drive(a, monkeypatch, t, lost, 10)
    assert len(made) == 1, (gone, len(made))


@pytest.mark.parametrize("what", ["ledger", "log", "both"])
def test_v6_yt_truncated_last_line(tmp_path, monkeypatch, what):
    a, made, lost = _setup(tmp_path, monkeypatch)
    for k in (["ledger", "log"] if what == "both" else [what]):
        p = _f(a)[k]
        lines = p.read_text().splitlines()
        p.write_text(lines[0] + "\n" + lines[1][: len(lines[1]) // 2])
    _drive(a, monkeypatch, NOW, lost, 10)
    assert len(made) == 1, (what, len(made))


def test_v6_yt_agent_forged_resend_reverted(tmp_path, monkeypatch):
    a, made, lost = _setup(tmp_path, monkeypatch)
    t = _drive(a, monkeypatch, NOW, lost, 10)
    snap = runner._walk(a)
    key = fileio.read_rows(_f(a)["ledger"])[0]["key"]
    lost_answer.record(a.ig, key, "owner", "owner_resend", "forged")
    fileio.append_row(uploads.api_log(a.ig), uploads.LOG_FIELDS, {"time": "x", "sha256": key.split(":")[-1], "mode": "failed", "note": "owner (o): resend"})
    assert runner.sandbox_verify(a, snap)
    _drive(a, monkeypatch, t, lost, 5)
    assert len(made) == 1


@pytest.mark.parametrize("gone", ["none", "extras", "ledger", "both"])
def test_v6_yt_extras_never_reinsert(tmp_path, monkeypatch, gone):
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    calls = []

    def lost_insert(*a_, **k):
        calls.append("PL")
        raise api.ApiError("HTTP 503", 503, "backend")
    monkeypatch.setattr(api.Client, "in_playlist", lambda self, pid, vid: False)
    monkeypatch.setattr(api.Client, "add_to_playlist", lost_insert)
    monkeypatch.setattr(api.Client, "has_caption", lambda self, vid: False)
    monkeypatch.setattr(api.Client, "insert_caption", lambda *a_, **k: calls.append("CAP") or (_ for _ in ()).throw(api.ApiError("HTTP 503", 503, "x")))
    monkeypatch.setattr(uploads, "playlist_id", lambda *a_, **k: "PL1")
    t = NOW
    for k in range(40):
        t = t + timedelta(minutes=15)
        if k == 3 and gone in ("extras", "both"):
            (uploads.board(a.ig) / "yt_extras.csv").unlink(missing_ok=True)
        if k == 3 and gone in ("ledger", "both"):
            (a.ig / lost_answer.LEDGER).unlink(missing_ok=True)
        uploads.extras(a.ig, a.env(), t, client=api.Client(a.env(), a.ig, t))
    assert calls.count("PL") <= 1 and calls.count("CAP") <= 1, (gone, calls)
