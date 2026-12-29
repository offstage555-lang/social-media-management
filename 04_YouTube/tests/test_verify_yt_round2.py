"""Verifier round 2 probe (R2-L1): YT extras after a lost answer, when the lookup itself fails with a non-5xx error."""
from test_uploads import *  # noqa: F401,F403
from test_uploads import FakeGoogle, NOW, acc, approve_all, pack_post  # noqa: F401
from yt import api, uploads
from smm_core import fileio


def test_extras_lookup_refused_then_never_blind_insert(acc, monkeypatch):  # noqa: F811
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    pack_post(acc)
    approve_all(acc)
    uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW))
    v = fileio.read_rows(uploads.videos_file(acc.ig))[0]
    uploads._extra(acc.ig, v["video_id"], v["path"], v["sha256"], "playlist", "failed", NOW, "network: TimeoutError: timed out")
    calls = []

    def refused(self, pid, vid):
        raise api.ApiError("HTTP 403 forbidden lookup refused", 403, "forbidden")
    monkeypatch.setattr(api.Client, "in_playlist", refused)
    monkeypatch.setattr(api.Client, "has_caption", lambda self, vid: True)
    monkeypatch.setattr(api.Client, "insert_caption", lambda *a, **k: calls.append("CAP INSERT"))
    monkeypatch.setattr(api.Client, "add_to_playlist", lambda *a, **k: calls.append("PL INSERT"))
    monkeypatch.setattr(uploads, "playlist_id", lambda *a, **k: "PL1")
    for _ in range(3):
        uploads.extras(acc.ig, acc.env(), NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert "PL INSERT" not in calls, calls
