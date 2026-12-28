"""yt.api: the quota ledger (official 2026 costs), owner OAuth refresh, resumable upload, audit lock, agent refusal."""
from datetime import datetime, timezone

import pytest

from fake_google import FakeGoogle
from yt import api

ENV = {"YT_CLIENT_ID": "FAKE", "YT_CLIENT_SECRET": "FAKE", "YT_REFRESH_TOKEN": "FAKE"}
NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)


def test_uploads_use_their_own_bucket_not_the_10k_units(tmp_path):
    q = api.Quota(tmp_path)
    for _ in range(100):
        q.take("videos.insert", NOW)
    assert q.load(NOW)["units"] == 0 and q.load(NOW)["calls"]["videos.insert"] == 100
    with pytest.raises(api.QuotaRefused, match="bucket of 100"):
        q.take("videos.insert", NOW)


def test_unit_costs_and_reserve(tmp_path):
    q = api.Quota(tmp_path)
    q.take("thumbnails.set", NOW)
    q.take("captions.insert", NOW)
    q.take("videos.list", NOW)
    assert q.load(NOW)["units"] == 451
    for _ in range(22):
        q.take("captions.insert", NOW)                     # 451 + 8,800 = 9,251
    with pytest.raises(api.QuotaRefused, match="reserve"):
        q.take("captions.insert", NOW)                     # would pass 10,000 - 500
    q.take("captions.insert", NOW, owner=True)             # the owner's own run may use the reserve


def test_day_resets_at_midnight_pacific(tmp_path):
    q = api.Quota(tmp_path)
    q.take("thumbnails.set", datetime(2026, 12, 29, 7, 30, tzinfo=timezone.utc))      # 23:30 Pacific the 28th
    assert q.load(datetime(2026, 12, 29, 8, 30, tzinfo=timezone.utc))["units"] == 0     # 00:30 Pacific the 29th


def test_legacy_upload_cost_switch(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_YT_UPLOAD_COST", "1600")
    q = api.Quota(tmp_path)
    for _ in range(5):
        q.take("videos.insert", NOW)
    with pytest.raises(api.QuotaRefused):
        q.take("videos.insert", NOW)                       # the old rule: about 5 uploads a day


def test_refresh_and_upload_and_audit_lock(tmp_path, monkeypatch):
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    f = tmp_path / "v.mp4"
    f.write_bytes(b"x" * 1000)
    c = api.Client(ENV, tmp_path, NOW)
    r = c.insert_video(f, {"title": "t"}, {"privacyStatus": "private", "publishAt": "2027-01-05T18:30:00Z"})
    assert r["id"] == "vid1" and not r["audit_locked"] and g.uploaded["vid1"]["bytes"] == 1000
    g2 = FakeGoogle(force_private=True)
    monkeypatch.setattr(api, "_urlopen", g2)
    r2 = api.Client(ENV, tmp_path, NOW).insert_video(f, {"title": "t"}, {"privacyStatus": "public"})
    assert r2["audit_locked"]


def test_expired_refresh_token_is_token_expired(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    with pytest.raises(api.ApiError) as e:
        api.Client({**ENV, "YT_REFRESH_TOKEN": "BAD"}, tmp_path, NOW).channel()
    assert e.value.reason == "token_expired"


def test_never_inside_an_agent_run(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(SystemExit, match="agent run"):
        api.Client(ENV, tmp_path)


def test_no_login_is_a_need(tmp_path):
    with pytest.raises(api.ApiError, match="NEED YT_OAUTH"):
        api.Client({}, tmp_path).token()
