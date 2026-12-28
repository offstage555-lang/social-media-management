"""The collector (fake Google) -> sealed numbers blocks -> analytics_check: the analytics -> scripts loop (C-67)."""
from datetime import datetime, timezone

import analytics
import analytics_check

from conftest import make_account
from fake_google import FakeGoogle
from yt import api

NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)


def collect(a, monkeypatch):
    import yt_collect
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    pub = {"/playlistItems": {"items": [{"contentDetails": {"videoId": "cv1"}}, {"contentDetails": {"videoId": "cv2"}}]},
           "/videos": {"items": [{"id": "cv1", "snippet": {"title": "Comp hit", "channelTitle": "Comp"}, "statistics": {"viewCount": "9000"}},
                                 {"id": "cv2", "snippet": {"title": "Comp normal", "channelTitle": "Comp"}, "statistics": {"viewCount": "1000"}}]}}
    return yt_collect.collect(a.ig, {**a.env(), "YOUTUBE_API_KEY": "FAKE"}, a.profile, NOW, public_get=lambda path, q: pub[path])


def test_collect_writes_data_and_facts(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    res = collect(a, monkeypatch)
    assert res["videos"] == 2 and res["snapshots"] == 2 and res["retention_points"] == 10
    d = a.ig / "data"
    for f in ("YT_videos.csv", "YT_metrics.csv", "YT_retention.csv", "YT_traffic.csv", "YT_devices.csv", "YT_channel.csv", "YT_competitors.csv"):
        assert (d / f).exists(), f
    vids = (d / "YT_videos.csv").read_text()
    assert "vidA,Why a third" in vids and ",long," in vids and ",short," in vids
    assert "Comp hit" in (d / "YT_competitors.csv").read_text()
    assert "How long should onboarding take?" in (a.ig / "community" / "yt_comments_new.csv").read_text()
    assert res["facts"]["followers"] == 120 and res["facts"]["new_comments"] == 2
    assert api.Quota(a.ig).load(NOW)["units"] <= 20           # a collector run stays cheap


def test_numbers_block_and_check(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    collect(a, monkeypatch)
    spec = {"id": "YT-13", "title": "Weekly numbers", "blocks": ["long", "shorts", "retention", "traffic"], "receivers": ["YT-19", "YT-09"]}
    text, _ = analytics.prefill(a.ig, spec, "2026-12-29")
    assert "Retention at 0:30" in text and "YT_SEARCH" in text and "TV" in text
    full = text + analytics.fake_sections(None, text, spec["receivers"])
    assert analytics_check.check(full) == []
    assert any("changed" in x for x in analytics_check.check(full.replace("YT_SEARCH", "YT_SEARCH2")))
    assert any("not in the numbers block" in x for x in analytics_check.check(full + "\nViews grew by 98765.\n"))
    assert any("Feedback into scripts" in x for x in analytics_check.check(full.replace("## Feedback into scripts", "## Notes")))


def test_missing_data_is_a_gap_not_zero(tmp_path):
    a = make_account(tmp_path)
    text, _ = analytics.prefill(a.ig, {"id": "YT-18", "title": "Growth report", "blocks": ["channel"], "receivers": []}, "2026-12-29")
    assert "no videos collected yet" in text
    full = text + analytics.fake_sections(None, text, [])
    assert analytics_check.check(full) == []
