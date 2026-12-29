"""The Data API fallback sender (send_due), extras and owner steps: only the owner's approved version, never twice."""
import json
from datetime import datetime, timezone

import pytest

from conftest import make_account, media
from fake_google import FakeGoogle
from helpers import example
from smm_core import approval, fileio
from yt import api, uploads

NOW = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)


def pack_post(a, n=1, at="2026-12-29 18:30", kind="long"):
    rel = f"pack/2027-W01/2026-12-29/post_{n}.md"
    f = a.ig / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    src = "YT-26-upload-pack/good_long.md" if kind == "long" else "YT-26-upload-pack/good_short.md"
    text = example(src, MEDIA=f"ep{n}.mp4", COVER=f"ep{n}_thumb.png", N=str(n), WEEK="2027-W01").replace("Captions: none", f"Captions: ep{n}.en.srt")
    if at:
        text = text.replace("Episode: ep1", f"Episode: ep1\nPublish at: {at}")
    f.write_text(text)
    media(a.root, f"ep{n}.mp4", f"ep{n}_thumb.png")
    (a.root / "drive" / "edited" / f"ep{n}.en.srt").write_text("1\n00:00:01,000 --> 00:00:02,000\nhi\n")
    rev = a.ig / "checks" / "YT_pack_2026-12-29.md"
    old = rev.read_text() if rev.exists() else "# Pack review — YT-00 — 2026-12-29\n"
    rev.write_text(old + f"2027-W01/2026-12-29/post_{n}.md: PASS score 8 (YP-04)\n")
    return f


def approve_all(a, now=NOW):
    for i in approval.pending(a.ig, None, now):
        if i["kind"] == "post":
            approval.decide(a.ig, i["id"], "yes", by="owner: haan", now=now)


@pytest.fixture
def acc(tmp_path):
    return make_account(tmp_path, sender="api")


def test_send_due_uploads_only_the_approved_version_with_publish_at(acc, monkeypatch):
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    post = pack_post(acc)
    assert uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW)) == ["nothing approved to upload"]
    approve_all(acc)
    notes = uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert any("uploaded vid1 (queue)" in n for n in notes), notes
    meta = g.uploaded["vid1"]
    assert meta["status"]["privacyStatus"] == "private" and meta["status"]["publishAt"] == "2026-12-29T18:30:00Z"
    assert meta["snippet"]["title"].startswith("Why a third") and "Alex Rivera" in meta["snippet"]["tags"]
    assert meta["status"]["selfDeclaredMadeForKids"] is False
    assert any("/thumbnails/set" in u for _, u in g.calls)
    # never twice
    assert uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW)) == ["nothing approved to upload"]
    rows = fileio.read_rows(acc.ig / "board" / "published.csv")
    assert rows[-1]["postiz_post_id"] == "yt:vid1"
    steps = (acc.ig / "board" / "owner_steps.md").read_text()
    assert "end screen" in steps and "Test & Compare" in steps and "pin" in steps
    # a changed file after the yes is not the approved version
    post.write_text(post.read_text() + "\nchanged\n")
    assert uploads.due_posts(acc.ig, NOW) == []


def test_pause_and_quota_and_audit_lock(acc, monkeypatch):
    pack_post(acc)
    approve_all(acc)
    (acc.ig / "board" / "PAUSE").write_text("owner")
    assert uploads.send_due(acc.ig, acc.env(), None, NOW)[0].startswith("PAUSED")
    (acc.ig / "board" / "PAUSE").unlink()
    q = api.Quota(acc.ig)
    for _ in range(100):
        q.take("videos.insert", NOW)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    notes = uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert notes[-1].startswith("NEED QUOTA")


def test_audit_locked_upload_becomes_an_owner_step(acc, monkeypatch):
    pack_post(acc, at="")
    approve_all(acc)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle(force_private=True))
    notes = uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert any("audit_locked" in n for n in notes)
    assert "forced this upload to PRIVATE" in (acc.ig / "board" / "owner_steps.md").read_text()


def test_extras_captions_and_playlist(acc, monkeypatch):
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    pack_post(acc)
    approve_all(acc)
    uploads.send_due(acc.ig, acc.env(), None, NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert uploads.extras_due(acc.ig)
    notes = uploads.extras(acc.ig, acc.env(), NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert "vid1: captions done" in notes and "vid1: playlist done" in notes
    assert uploads.extras(acc.ig, acc.env(), NOW) == ["no extras due"]
    assert api.Quota(acc.ig).load(NOW)["units"] == 50 + 400 + 50


def test_postiz_uploads_are_matched_by_title(acc):
    post = pack_post(acc)
    approve_all(acc)
    sha = approval.file_hash(post)
    fileio.append_row(acc.ig / "board" / "published.csv", uploads.PUB_FIELDS, {"time": "t", "path": "pack/2027-W01/2026-12-29/post_1.md",
                                                                                "sha256": sha, "mode": "queue", "scheduled_at": "2026-12-29T18:30+00:00"})
    (acc.ig / "data").mkdir(exist_ok=True)
    (acc.ig / "data" / "YT_videos.csv").write_text("video_id,title,kind,published_at,duration_s,privacy\n"
                                                   "vidZ,Why a third of new customers leave in week one,long,2026-12-29T18:30:00Z,3600,public\n")
    assert uploads.match_postiz_uploads(acc.ig) == 1
    assert [(v["video_id"], s) for v, s in uploads.extras_todo(acc.ig)] == [("vidZ", "captions"), ("vidZ", "playlist")]


def test_cli_refuses_agents_and_needs_login(acc, monkeypatch, capsys):
    import yt_upload
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert yt_upload.main(["--account", acc.name, "send-due"]) == 2
    monkeypatch.delenv("SMM_AGENT_RUN")
    (acc.dir / ".env").write_text("POSTIZ_API_KEY=FAKE\n")
    assert yt_upload.main(["--account", acc.name, "extras"]) == 3
    assert yt_upload.main(["--account", acc.name, "quota"]) == 0
    assert json.loads(capsys.readouterr().out.strip().splitlines()[-1])["daily_units"] == 10000


def test_extras_look_up_before_reinserting_after_a_lost_answer(acc, monkeypatch):
    """VERIFY_FB parity (H1 on YouTube): a caption or playlist insert that ended with a network error or HTTP 5xx may have
    been done; the next run looks it up and never inserts it twice."""
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    pack_post(acc)
    approve_all(acc)
    cl = api.Client(acc.env(), acc.ig, NOW)
    uploads.send_due(acc.ig, acc.env(), None, NOW, client=cl)
    v = fileio.read_rows(uploads.videos_file(acc.ig))[0]
    for step in ("captions", "playlist"):
        uploads._extra(acc.ig, v["video_id"], v["path"], v["sha256"], step, "failed", NOW, "network: TimeoutError: timed out")
    calls = []
    monkeypatch.setattr(api.Client, "has_caption", lambda self, vid: calls.append("cap?") or True)
    monkeypatch.setattr(api.Client, "in_playlist", lambda self, pid, vid: calls.append("pl?") or True)
    monkeypatch.setattr(api.Client, "insert_caption", lambda *a, **k: calls.append("CAP INSERT"))
    monkeypatch.setattr(api.Client, "add_to_playlist", lambda *a, **k: calls.append("PL INSERT"))
    monkeypatch.setattr(uploads, "playlist_id", lambda *a, **k: "PL1")
    notes = uploads.extras(acc.ig, acc.env(), NOW, client=api.Client(acc.env(), acc.ig, NOW))
    assert "CAP INSERT" not in calls and "PL INSERT" not in calls and "cap?" in calls and "pl?" in calls, calls
    assert any("already there" in n for n in notes)
    assert uploads.extras_todo(acc.ig) == []
