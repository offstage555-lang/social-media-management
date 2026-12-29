import csv
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))   # media_fixture
import helpers  # noqa: E402
from smm import approval, publisher

FIX = Path(__file__).parent / "fixtures" / "good_post.md"
TEAM = Path(__file__).resolve().parents[1]


def setup(tmp_path, media=True, template=True):
    acct = tmp_path / "accounts" / "a" / "instagram"
    post = acct / "pack" / "w1" / "post_1.md"
    post.parent.mkdir(parents=True)
    shutil.copy(FIX, post)
    inbox = tmp_path / "edited"
    inbox.mkdir()
    if media:
        from media_fixture import image_bytes, video_bytes
        (inbox / "week-one.mp4").write_bytes(video_bytes(1))
        (inbox / "week-one_cover.jpg").write_bytes(image_bytes(1))
    cfg = {"edited_inbox": str(inbox)}
    (acct / "config.json").write_text(json.dumps(cfg))
    return acct, post


def approve(acct, post):
    _, media = approval.media_state(acct, post.read_text())
    helpers.record(acct / "board" / "approvals.csv", post, "owner", media_sha256=media)


def test_blocked_without_approval(tmp_path):
    acct, post = setup(tmp_path)
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_ready_after_approval_with_the_file_from_the_edited_inbox(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    r = publisher.prepare(acct, post)
    assert r.ok and r.payload["mode"] == "queue"                     # D-20: no public link; Postiz gets the file uploaded
    assert r.payload["media_kind"] == "video" and r.payload["media_files"] == [str(tmp_path / "edited" / "week-one.mp4")]
    # D-24: no slot list = 16 slots spread over the posting window 10:00-23:00 IST (never Postiz find-slot, never at night)
    assert r.payload["scheduled_at"] and r.payload["slot_from"] == "posting window"
    assert "10:00" <= r.payload["scheduled_at"][11:16] <= "23:00"


def test_edit_after_approval_needs_new_yes(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    post.write_text(post.read_text().replace("week one", "week 1"))
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_media_changed_after_yes_is_refused(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    from media_fixture import video_bytes
    (tmp_path / "edited" / "week-one.mp4").write_bytes(video_bytes(2))
    r = publisher.prepare(acct, post)
    assert not r.ok and "media changed" in r.reason


def test_slot_from_the_post_from_postiz_json_and_never_a_passed_one(tmp_path):
    from datetime import datetime
    now = datetime(2026, 12, 21, 9, 0, tzinfo=publisher.TZ)
    acct, post = setup(tmp_path)
    (acct.parent / "postiz.json").write_text(json.dumps({"slots": {"instagram": ["19:00", "10:00"]}}))
    approve(acct, post)
    r = publisher.prepare(acct, post, now=now)
    assert r.ok and r.payload["scheduled_at"] == "2026-12-21T10:00+05:30" and r.payload["slot_from"] == "postiz.json slots"
    with (acct / "board" / "published.csv").open("w", newline="") as f:        # 10:00 is taken by another post
        w = csv.writer(f); w.writerow(["time", "path", "sha256", "mode", "scheduled_at"]); w.writerow(["t", "x.md", "other", "queue", "2026-12-21T10:00+05:30"])
    assert publisher.prepare(acct, post, now=now).payload["scheduled_at"] == "2026-12-21T19:00+05:30"
    t = post.read_text().replace("AI media: no", "AI media: no\nPublish at: 2026-12-20 19:00")
    post.write_text(t); approve(acct, post)
    r = publisher.prepare(acct, post, now=now)
    assert not r.ok and "has passed" in r.reason and "new yes" in r.reason
    post.write_text(t.replace("2026-12-20 19:00", "2026-12-23 18:30")); approve(acct, post)
    r = publisher.prepare(acct, post, now=now)
    assert r.ok and r.payload["scheduled_at"] == "2026-12-23T18:31+05:30" and r.payload["slot_from"] == "post"   # 18:30 is
    # YouTube's lane minute: an explicit time on another team's lane moves forward 1-4 min (V3 R4-L4)


def test_checker_runs_before_send(tmp_path):
    acct, post = setup(tmp_path)
    post.write_text(post.read_text().replace("#igaming", "#casino"))
    approve(acct, post)
    r = publisher.prepare(acct, post)
    assert not r.ok and "checker failed" in r.reason


def test_niche_is_passed_to_the_checker(tmp_path):
    acct, post = setup(tmp_path)
    post.write_text(post.read_text().replace("What does your onboarding look like?", "Jackpot ideas? What does your onboarding look like?"))
    approve(acct, post)
    assert "blocked phrase" in publisher.prepare(acct, post, niche="igaming").reason
    assert publisher.prepare(acct, post, niche=None).ok


def test_yes_expires_after_48_hours(tmp_path):
    from datetime import datetime, timedelta, timezone
    acct, post = setup(tmp_path)
    approve(acct, post)
    later = datetime.now(timezone.utc) + timedelta(hours=49)
    assert not publisher.prepare(acct, post, now=later).ok
