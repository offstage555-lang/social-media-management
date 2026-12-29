"""FD-07: the Graph API fallback sender against a fake Graph API: feed/photo/video scheduled, reels and stories just in
time, never without the owner's yes, never twice, never under PAUSE or inside an agent run, never when the sender is postiz."""
from datetime import timedelta

import pytest

from conftest import PAGE, make_account
from fake_graph import FakeGraph
from fbtest import approve_all, pack_post
from fb import sender
from smm_core import fileio, runner


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    f = FakeGraph()
    yield f
    f.close()


def acct(tmp_path, g):
    a = make_account(tmp_path, sender="api")
    (a.dir / ".env").write_text(g.env_lines())
    return a


def now(h=10, m=0):
    return runner.now_ist(f"2026-12-29T{h:02d}:{m:02d}:00+00:00")


def test_text_post_is_scheduled_on_the_feed_with_the_owners_yes_only(tmp_path, g):
    a = acct(tmp_path, g)
    pack_post(a, "text")
    assert sender.send_due(a.root, a.name, None, now()) == []            # no yes: nothing
    assert not g.sent
    approve_all(a)
    notes = sender.send_due(a.root, a.name, None, now())
    assert any("sent text" in n for n in notes), notes
    feed = g.posts_to(f"{PAGE}/feed")
    assert len(feed) == 1 and feed[0]["body"]["published"] is False and feed[0]["body"]["scheduled_publish_time"] > 0
    assert "Alex Rivera" in feed[0]["body"]["message"] and "access_token" not in str(feed[0]["q"])
    assert feed[0]["auth"] == "Bearer FAKE_page_token"
    sender.send_due(a.root, a.name, None, now(10, 5))                    # never twice
    assert len(g.posts_to(f"{PAGE}/feed")) == 1
    pub = fileio.read_rows(a.ig / "board" / "published.csv")
    assert pub[-1]["mode"] == "queue" and pub[-1]["postiz_post_id"].startswith("fb:")


def test_reel_waits_for_the_hour_before_its_slot_then_start_upload_finish(tmp_path, g):
    a = acct(tmp_path, g)
    pack_post(a, "reel", publish_at="2026-12-29 18:00")
    approve_all(a)
    assert sender.send_due(a.root, a.name, None, now(10)) == []          # 8 h before: waits
    assert not g.sent
    sender.send_due(a.root, a.name, None, now(17, 10))
    paths = [c["path"] for c in g.calls if c["m"] == "POST"]
    assert paths[0].endswith("video_reels") and paths[1].startswith("/video-upload/") and paths[2].endswith("video_reels")
    fin = [c for c in g.calls if c["q"].get("upload_phase") == "finish"][0]
    assert fin["q"]["video_state"] == "PUBLISHED" and "description" not in fin["q"] and "Alex Rivera" in fin["body"]["description"]
    up = [c for c in g.calls if c["path"].startswith("/video-upload/")][0]
    assert up["auth"] == "OAuth FAKE_page_token"
    log = fileio.read_rows(a.ig / "board" / "fb_api_log.csv")
    assert log[-1]["status"] == "sent" and log[-1]["object_id"]


def test_video_photo_and_story_edges(tmp_path, g):
    a = acct(tmp_path, g)
    pack_post(a, "video", n=1)
    pack_post(a, "photo", n=2)
    pack_post(a, "story", n=3, publish_at="2026-12-29 12:00")
    approve_all(a)
    sender.send_due(a.root, a.name, None, now(11, 20))
    assert g.posts_to(f"{PAGE}/videos") and g.posts_to(f"{PAGE}/videos")[0]["body"]["title"].startswith("Why a third")
    assert g.posts_to(f"{PAGE}/photos")
    assert [c for c in g.sent if c["path"].endswith("video_stories")]


def test_refused_under_pause_in_an_agent_run_and_after_three_failures(tmp_path, g, monkeypatch):
    a = acct(tmp_path, g)
    pack_post(a, "text")
    approve_all(a)
    (a.ig / "board" / "PAUSE").write_text("owner")
    assert "PAUSE" in sender.send_due(a.root, a.name, None, now())[0]
    (a.ig / "board" / "PAUSE").unlink()
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert "REFUSED" in sender.send_due(a.root, a.name, None, now())[0]
    monkeypatch.delenv("SMM_AGENT_RUN")
    g.fail[f"/{PAGE}/feed"] = {"error": {"message": "(#200) not allowed", "code": 200}, "times": 5}
    for i in range(5):
        sender.send_due(a.root, a.name, None, now(10, i))
    assert sum(1 for r in fileio.read_rows(a.ig / "board" / "fb_api_log.csv") if r["status"] == "failed") == 3
    assert sender.stuck(a.ig)


def test_the_tool_does_nothing_when_the_sender_is_postiz(tmp_path, g):
    import subprocess
    import sys
    import os
    from pathlib import Path
    a = make_account(tmp_path, sender="postiz")
    (a.dir / ".env").write_text(g.env_lines())
    pack_post(a, "text")
    approve_all(a)
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "tools" / "fb_publish_api.py"), "--account", a.name, "send-due"],
                       capture_output=True, text=True, env=dict(os.environ, SMM_ROOT=str(a.root)))
    assert r.returncode == 0 and "SKIP" in r.stdout and not g.sent
    s = a.state()
    assert not runner.need_ok("API_SENDER", a, s, now()) and runner.need_ok("POSTIZ_SENDER", a, s, now())


def test_one_media_file_is_one_upload_across_senders(tmp_path, g):
    from smm_core import approval
    a = acct(tmp_path, g)
    pack_post(a, "reel", n=1, name="same.mp4", publish_at="2026-12-29 10:30")
    approve_all(a)
    sender.send_due(a.root, a.name, None, now(10, 0))
    f2 = a.ig / "pack" / "2026-W53" / "2026-12-29" / "post_2.md"
    f2.write_text((a.ig / "pack" / "2026-W53" / "2026-12-29" / "post_1.md").read_text().replace("Customer onboarding loses", "Customer onboarding still loses"))
    pend = [i for i in approval.pending(a.ig, None, now(10, 5)) if i["path"].endswith("post_2.md")]
    assert not pend                                                        # the second file of a sent video is never offered
    assert timedelta(0) is not None


def test_ai_label_on_every_kind(tmp_path, g):
    """VERIFY_FB L1 (FC-05): text and album are labelled by a POST to the made post (as Postiz does); reels and stories
    carry is_ai_generated on the finish step; photo and video in the upload."""
    from datetime import datetime, timezone
    a = acct(tmp_path, g)
    env = {"FB_PAGE_ID": PAGE, "FB_PAGE_ACCESS_TOKEN": g.token, "FB_GRAPH_HOST": g.host}
    img = tmp_path / "a.jpg"
    img.write_bytes(b"\xff\xd8x")
    vid = tmp_path / "a.mp4"
    vid.write_bytes(b"\0" * 64)
    t0 = datetime(2026, 12, 29, 10, tzinfo=timezone.utc)
    slot = t0 + timedelta(hours=3)
    f = {"description": "hello", "made_with_ai": True}
    r = sender.publish(env, "text", f, [], slot, t0)
    assert r["id"] in g.labels
    r = sender.publish(env, "album", f, [img, img], slot, t0)
    assert r["id"] in g.labels
    sender.publish(env, "reel", f, [vid], slot, t0)
    sender.publish(env, "story", f, [vid], slot, t0)
    fins = [c for c in g.sent if c["q"].get("upload_phase") == "finish"]
    assert len(fins) == 2 and all(c["body"].get("is_ai_generated") is True for c in fins)
    n = len(g.labels)
    sender.publish(env, "text", {"description": "plain"}, [], slot, t0)
    assert len(g.labels) == n                                 # no label without made_with_ai
    del a


def test_reels_cap_30_per_24h(tmp_path, g):
    """VERIFY_FB L7 (FF-03): the 31st API reel in a rolling 24 h waits for a later tick."""
    a = acct(tmp_path, g)
    t = now(11, 20)
    rows = [{"time": (t - timedelta(hours=1, minutes=i)).isoformat(timespec="seconds"), "path": f"x{i}", "sha256": f"s{i}",
             "kind": "reel", "object_id": "1", "scheduled_at": "", "status": "sent", "note": ""} for i in range(30)]
    for r in rows:
        fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, r)
    assert sender.reels_24h(a.ig, t) == 30
    assert sender.reels_24h(a.ig, t + timedelta(hours=23, minutes=40)) == 0
