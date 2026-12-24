import csv
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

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
        (inbox / "week-one.mp4").write_bytes(b"video")
        (inbox / "week-one_cover.jpg").write_bytes(b"cover")
    cfg = {"edited_inbox": str(inbox)}
    if template:
        cfg["media_url_template"] = "https://media.example.com/offstage/{name}"
    (acct / "config.json").write_text(json.dumps(cfg))
    return acct, post


def approve(acct, post):
    _, media = approval.media_state(acct, post.read_text())
    approval.record(acct / "board" / "approvals.csv", post, "owner", media_sha256=media)


def test_blocked_without_approval(tmp_path):
    acct, post = setup(tmp_path)
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_ready_after_approval_with_public_media_url(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    r = publisher.prepare(acct, post)
    assert r.ok and r.payload["mode"] == "queue"
    assert r.payload["media_kind"] == "video" and r.payload["media_urls"] == ["https://media.example.com/offstage/week-one.mp4"]


def test_edit_after_approval_needs_new_yes(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    post.write_text(post.read_text().replace("week one", "week 1"))
    r = publisher.prepare(acct, post)
    assert not r.ok and "not approved" in r.reason


def test_media_changed_after_yes_is_refused(tmp_path):
    acct, post = setup(tmp_path)
    approve(acct, post)
    (tmp_path / "edited" / "week-one.mp4").write_bytes(b"another cut")
    r = publisher.prepare(acct, post)
    assert not r.ok and "media changed" in r.reason


def test_missing_media_url_is_a_clear_need(tmp_path):
    acct, post = setup(tmp_path, template=False)
    approve(acct, post)
    r = publisher.prepare(acct, post)
    assert not r.ok and r.reason.startswith("NEED MEDIA_URL")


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


def test_buffer_publish_uses_the_one_ledger_and_never_queues_twice(tmp_path):
    acct, post = setup(tmp_path)
    (tmp_path / "accounts" / "a" / ".env").write_text("BUFFER_API_KEY=FAKE\n")
    rel = post.relative_to(tmp_path).as_posix()
    cmd = [sys.executable, str(TEAM / "tools" / "buffer_publish.py"), "--account", "a", "draft", "--file", rel, "--channel", "c"]
    env = dict(os.environ, SMM_ROOT=str(tmp_path))
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    assert "REFUSED" in p.stderr and "approvals.csv" in p.stderr
    approve(acct, post)
    log = acct / "board" / "buffer_log.csv"
    with log.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "file", "channel", "buffer_post_id", "mode", "sha256"])
        w.writerow(["t", rel, "c", "1", "queue", approval.file_hash(post)])
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    assert "already in board/buffer_log.csv" in p.stderr
