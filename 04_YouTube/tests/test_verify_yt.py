"""Regressions for the independent verification of 29 Dec 2026 (/tmp/VERIFY_YT.md, B1-B17). The first ten are the
verifier's own tests, unchanged; the rest cover the other findings."""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

from conftest import make_account
from fake_google import FakeGoogle
from fake_postiz import FakePostiz
from test_uploads import approve_all, pack_post
from smm_core import approval, fileio, publisher
from yt import api, uploads

TEAM = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)
JIT = "2026-12-29T17:15:00+00:00"          # ~75 min before the 18:30 slot


def pp(a, *args, now=JIT):
    env = dict(os.environ, SMM_ROOT=str(a.root), PYTHONIOENCODING="utf-8")
    env.pop("SMM_AGENT_RUN", None)
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", a.name, "--now", now, *args],
                       capture_output=True, text=True, cwd=a.root, env=env, timeout=120)
    return json.loads((r.stdout.strip().splitlines() or ["{}"])[-1]) if r.stdout.strip().startswith("{") or r.stdout.strip().splitlines()[-1:][0:1] and r.stdout.strip().splitlines()[-1].startswith("{") else {"raw": r.stdout + r.stderr}


@pytest.fixture
def pz():
    f = FakePostiz()
    yield f
    f.close()


def _rewrite(a, first, n, title_prefix="Again: "):
    second = first.parent / f"post_{n}.md"
    second.write_text(first.read_text().replace("## Title\n", "## Title\n" + title_prefix, 1))
    t = time.time() + 5
    os.utime(second, (t, t))
    rev = a.ig / "checks" / "YT_pack_2026-12-29.md"
    rev.write_text(rev.read_text() + f"2027-W01/2026-12-29/post_{n}.md: PASS score 8 (YP-04)\n")
    os.utime(rev, (t + 1, t + 1))
    return second


def test_vy_direct_cli_send_then_rewrite_of_same_video_is_not_sent_twice(tmp_path, pz):
    """Direct tools/postiz_publish.py send (a documented entry point) of v1, then the owner approves a rewrite v2 of the same
    video and v2 is sent the same way: must never be a second upload."""
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    first = pack_post(a, 1)
    approve_all(a)
    r1 = pp(a, "send", "--file", first.relative_to(a.root).as_posix())
    assert r1.get("status") == "queued", r1
    second = _rewrite(a, first, 7)
    offered = [i for i in approval.pending(a.ig, None, NOW) if i["kind"] == "post" and i["path"].endswith("post_7.md")]
    for i in offered:
        approval.decide(a.ig, i["id"], "yes", by="owner", now=NOW)
    r2 = pp(a, "send", "--file", second.relative_to(a.root).as_posix())
    assert len(pz.posts) == 1, f"double upload: {r2} offered={bool(offered)}"


def test_vy_runner_publish_due_two_approved_versions_of_one_video_in_one_tick(tmp_path, pz):
    """v1 approved; v2 (rewrite, same video) also approved before either was sent: one tick must send only one."""
    from smm_core import runner
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    first = pack_post(a, 1)
    approve_all(a)
    second = _rewrite(a, first, 8)
    sha = approval.file_hash(second)
    _, media = approval.media_state(a.ig, second.read_text())
    fileio.append_row(a.ig / "board" / "approvals.csv", approval.FIELDS,
                      {"at": NOW.isoformat(), "id": approval.make_id("post", sha), "kind": "post", "path": approval._rel(a.ig, second),
                       "sha256": sha, "media_sha256": media, "decision": "yes", "by": "owner", "expires_at": "2026-12-31T00:00:00+00:00", "why": "t"})
    runner.publish_due(a, False, datetime.fromisoformat(JIT))
    assert len(pz.posts) == 1, f"{len(pz.posts)} uploads of one video in one tick"


def test_vy_pack_id_changes_when_media_is_swapped_after_listing(tmp_path):
    """The owner is shown a pack; then the video file is replaced before his yes: the old pack id must not approve it."""
    a = make_account(tmp_path)
    pack_post(a, 1)
    pack_post(a, 2, kind="short")
    pid, its = approval.pack_items(a.ig, "2026-12-29", None, NOW)
    assert len(its) == 2
    v = a.root / "drive" / "edited" / "ep2.mp4"
    v.write_bytes(v.read_bytes() + b"\x00swapped")
    pid2, _ = approval.pack_items(a.ig, "2026-12-29", None, NOW)
    assert pid2 != pid, "pack id ignores the media: a swapped video is approved by the yes for the old list"


def test_vy_pack_id_refuses_after_text_change_and_after_growth(tmp_path):
    a = make_account(tmp_path)
    p1 = pack_post(a, 1)
    pid, _ = approval.pack_items(a.ig, "2026-12-29", None, NOW)
    p1.write_text(p1.read_text().replace("Why a third", "Why half", 1))
    with pytest.raises(approval.Refused):
        approval.decide_pack(a.ig, pid, by="owner", now=NOW)
    p1.write_text(p1.read_text().replace("Why half", "Why a third", 1))
    pid, _ = approval.pack_items(a.ig, "2026-12-29", None, NOW)
    pack_post(a, 2, kind="short")
    with pytest.raises(approval.Refused):
        approval.decide_pack(a.ig, pid, by="owner", now=NOW)


def test_vy_owner_no_after_yes_blocks_both_senders(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    post = pack_post(a, 1)
    approve_all(a)
    iid = next(r["id"] for r in approval.rows(a.ig) if r["decision"] == "yes")
    approval.decide(a.ig, iid, "no", by="owner", why="wrong guest", now=NOW)
    r = publisher.prepare(a.ig, post, None, NOW, strict_media=False, jit=False)
    assert not r.ok and "not approved" in r.reason
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    notes = uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    assert not g.uploaded, notes


def test_vy_postiz_then_api_sender_no_double(tmp_path, pz, monkeypatch):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\nYT_CLIENT_ID=FAKE_cid\nYT_CLIENT_SECRET=FAKE_cs\nYT_REFRESH_TOKEN=FAKE_rt\n")
    post = pack_post(a, 1)
    approve_all(a)
    from smm_core import runner
    runner.publish_due(a, False, datetime.fromisoformat(JIT))
    assert len(pz.posts) == 1
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["youtube"]["sender"] = "api"
    (a.dir / "config.json").write_text(json.dumps(cfg))
    from smm_core import profile
    profile.activate(a.dir)
    a.cache.clear()
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    assert not g.uploaded
    assert post.exists()


def test_vy_upload_quota_bucket_is_100_and_configurable(tmp_path, monkeypatch):
    src = (TEAM / "src" / "yt" / "api.py").read_text()
    assert "100" in src
    a = make_account(tmp_path, sender="api")
    for n in range(1, 4):
        pack_post(a, n, at="")
    approve_all(a)
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    configurable = any(k in src for k in ("SMM_YT_UPLOADS_PER_DAY", "SMM_YT_UPLOAD_BUCKET", "SMM_YT_BUCKET"))
    monkeypatch.setitem(api.BUCKETS, "videos.insert", 2)
    c = api.Client(a.env(), a.ig, NOW)
    notes = uploads.send_due(a.ig, a.env(), None, NOW, client=c)
    print(notes)
    assert len(g.uploaded) == 2, notes
    assert any("QUOTA" in n.upper() for n in notes), notes
    assert configurable, "the 100/day upload bucket is hard-coded (only SMM_YT_DAILY_UNITS / SMM_YT_UPLOAD_COST are env)"


def test_vy_unaudited_project_upload_is_private_and_owner_step(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    g = FakeGoogle(force_private=True)
    monkeypatch.setattr(api, "_urlopen", g)
    notes = uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    steps = (a.ig / "board" / "owner_steps.md").read_text()
    assert any("private" in n.lower() for n in notes) or "private" in steps.lower(), (notes, steps)


def test_vy_upload_refused_by_quota_is_retried_the_next_day(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    for n in range(1, 4):
        pack_post(a, n, at="")
    approve_all(a)
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    monkeypatch.setitem(api.BUCKETS, "videos.insert", 2)
    uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    assert len(g.uploaded) == 2
    later = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)        # next Pacific day, yes still valid (48 h)
    notes = uploads.send_due(a.ig, a.env(), None, later, client=api.Client(a.env(), a.ig, later))
    assert len(g.uploaded) == 3, f"the quota-refused upload is never retried: {notes}"


def test_vy_crash_during_api_upload_is_reported_not_silent(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)

    def boom(*a_, **k):
        raise KeyboardInterrupt
    c = api.Client(a.env(), a.ig, NOW)
    monkeypatch.setattr(c, "insert_video", boom)
    with pytest.raises(KeyboardInterrupt):
        uploads.send_due(a.ig, a.env(), None, NOW, client=c)
    notes = uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    print(notes)
    assert notes != ["nothing approved to upload"], "an upload interrupted mid-way vanishes silently (no retry, no owner note)"


# ---------- B2: failed uploads retry with backoff, then the owner is told ----------

def test_b2_network_failure_retries_with_backoff_then_tells_the_owner(tmp_path, monkeypatch):
    from datetime import timedelta
    from yt import yt_jobs
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    c = api.Client(a.env(), a.ig, NOW)

    def down(*a_, **k):                # V3 H-YT: a failure at the upload START (no session, nothing made) is retried;
        raise api.ApiError("network down", reason="upload_start")    # a lost answer later in the upload is looked up
    monkeypatch.setattr(c, "insert_video", down)
    uploads.send_due(a.ig, a.env(), None, NOW, client=c)
    assert uploads.upload_state(a.ig, approval.approved(a.ig, "post", NOW)[0]["sha256"], NOW + timedelta(minutes=30))[0] == "wait"
    t = NOW
    for n in range(1, uploads.MAX_TRIES):
        t = t + timedelta(hours=uploads.BACKOFF_H[n - 1], minutes=1)
        c2 = api.Client(a.env(), a.ig, t)
        monkeypatch.setattr(c2, "insert_video", down)
        uploads.send_due(a.ig, a.env(), None, t, client=c2)
    sha = approval.approved(a.ig, "post", t)[0]["sha256"]
    assert uploads.upload_state(a.ig, sha, t)[0] == "gave_up"
    monkeypatch.setenv("SMM_NOW", t.isoformat())
    assert any("still not done" in x for x in yt_jobs.owner_todo(a))
    assert not g.uploaded


def test_b2_crash_mid_upload_is_looked_up_on_the_channel_never_uploaded_twice(tmp_path, monkeypatch):
    from datetime import timedelta
    a = make_account(tmp_path, sender="api")
    post = pack_post(a, 1, at="")                                   # title = FakeGoogle's vidA: Google already has it
    approve_all(a)
    sha = approval.file_hash(post)
    fileio.append_row(uploads.api_log(a.ig), uploads.LOG_FIELDS, {"time": fileio.ist_stamp(NOW), "path": approval._rel(a.ig, post),
                                                                  "sha256": sha, "mode": "sending"})
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    later = NOW + timedelta(hours=1)
    notes = uploads.send_due(a.ig, a.env(), None, later, client=api.Client(a.env(), a.ig, later))
    assert not g.uploaded and any("is on the channel (vidA)" in n for n in notes), notes
    assert uploads.upload_state(a.ig, sha, later)[0] == "done"


# ---------- B4: English reports carry no Hinglish ----------

def test_b4_youtube_owner_lines_follow_owner_language(tmp_path):
    from smm_core import runner
    make_account(tmp_path)
    en = str(runner.needs_table()["YT_OAUTH"][1]) + str(runner.needs_table()["YT_DATA"][1])
    assert "nahi" not in en and "chalaye" not in en and "phir" not in en and "No YouTube login" in en
    for f in ("src/yt/yt_jobs.py", "src/yt/uploads.py", "CLAUDE.md"):
        assert "Karna hai" not in (TEAM / f).read_text(), f


# ---------- B5: long_slot and default_privacy are used ----------

def test_b5_long_video_goes_to_the_profiles_long_slot_and_default_privacy_applies(tmp_path):
    import copy
    from conftest import PROFILE
    from yt import post_check
    prof = copy.deepcopy(PROFILE)
    prof["platforms"]["youtube"].update(long_slot="Wed 18:30", default_privacy="unlisted")
    a = make_account(tmp_path, prof=prof)
    post = pack_post(a, 1, at="")
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, NOW, strict_media=False, jit=False)
    assert r.ok, r.reason
    assert r.payload["scheduled_at"].startswith("2026-12-30T18:30") and r.payload["slot_from"] == "profile slot"
    short = pack_post(a, 2, kind="short", at="")
    assert post_check.preferred_slot(short.read_text(), NOW) is None
    no_priv = post.read_text().replace("Privacy: public\n", "")
    assert post_check.check(no_priv, None) == [] and post_check.youtube_fields(no_priv)["privacy"] == "unlisted"


# ---------- B6: upload bucket configurable; Postiz uploads counted ----------

def test_b6_upload_bucket_env_and_postiz_uploads_count(tmp_path, monkeypatch):
    from yt import postiz_settings
    monkeypatch.setenv("SMM_YT_UPLOADS_PER_DAY", "7")
    assert api.bucket("videos.insert") == 7
    monkeypatch.delenv("SMM_YT_UPLOADS_PER_DAY")
    assert api.bucket("videos.insert") == 100
    a = make_account(tmp_path)
    postiz_settings.after_send(a.ig, {"platform_fields": {"thumbnail": "t.png"}}, NOW)
    q = api.Quota(a.ig).load(NOW)
    assert q["calls"]["videos.insert"] == 1 and q["units"] == api.cost("thumbnails.set")


# ---------- B7, B17: guest intake ----------

def test_b7_guest_card_time_is_the_accounts_zone(tmp_path):
    a = make_account(tmp_path)
    env = dict(os.environ, SMM_ROOT=str(a.root), SMM_NOW="2026-12-29T10:00:00+00:00", SMM_TZ="Asia/Tokyo", TZ="Asia/Tokyo")
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "guest_intake.py"), "--account", a.name, "--name", "Ana Lima",
                        "--linkedin", "https://www.linkedin.com/in/ana-lima"], capture_output=True, text=True, env=env, cwd=a.root)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Added: 2026-12-29 10:00" in (a.ig / "inputs" / "guests" / "ana-lima.md").read_text()      # London, not the machine's zone (Tokyo 19:00)


def test_b17_two_guests_with_one_name_never_overwrite(tmp_path):
    from yt import guest
    c1 = guest.intake(tmp_path / "yt", "Sam Lee", "https://www.linkedin.com/in/sam-lee-1")
    c2 = guest.intake(tmp_path / "yt", "Sam Lee", "https://www.linkedin.com/in/sam-lee-2")
    c3 = guest.intake(tmp_path / "yt", "Sam Lee", "https://www.linkedin.com/in/sam-lee-1", role="CTO")
    assert c1.name == "sam-lee.md" and c2.name == "sam-lee-2.md" and c3 == c1
    assert "sam-lee-2" in c2.read_text() and "LinkedIn id: sam-lee-1" in c1.read_text()


# ---------- B8: interactive sessions get the LinkedIn denies too ----------

def test_b8_settings_json_denies_linkedin_and_short_links():
    from smm_core import runner, skillfinder
    d = skillfinder.session_deny()
    for x in ("WebFetch(domain:linkedin.com)", "WebFetch(domain:www.linkedin.com)", "WebFetch(domain:lnkd.in)"):
        assert x in d and x in runner.NO_SCRAPE


# ---------- B9: OAuth loopback waits for the right request ----------

def test_b9_oauth_ignores_a_request_with_the_wrong_state():
    import http.server
    import threading
    import urllib.request as ur
    import yt_oauth
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if "state=good" in self.path:
                got["code"] = "c1"
            self.send_response(200)
            self.end_headers()

        def log_message(self, *_):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    t = threading.Thread(target=yt_oauth.serve_until, args=(srv, got, 20), daemon=True)
    t.start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    ur.urlopen(base + "/favicon.ico", timeout=5).read()
    ur.urlopen(base + "/?state=good&code=c1", timeout=5).read()
    t.join(10)
    srv.server_close()
    assert got.get("code") == "c1"


# ---------- B10: cold open heading range ----------

def test_b10_cold_open_heading_past_30_seconds_fails(tmp_path):
    import script_check
    from helpers import example, activate_test_profile
    activate_test_profile(tmp_path)
    iv = example("YT-09-interview-script/good.md")
    f = Path("scripts/YT_interview_2026-12-29_jane-doe.md")
    assert script_check.check(f, iv) == []
    bad = iv.replace("## Cold open (0:00-0:30)", "## Cold open (0:00-1:30)")
    assert any("past 0:30" in x for x in script_check.check(f, bad))


# ---------- B11: the api hook contract ----------

def test_b11_api_get_matches_the_engine_hook_contract(tmp_path, monkeypatch):
    g = FakeGoogle()
    monkeypatch.setattr(api, "_urlopen", g)
    env = {"YT_CLIENT_ID": "c", "YT_CLIENT_SECRET": "s", "YT_REFRESH_TOKEN": "r"}
    r = api.get(env, "channels", {"part": "snippet", "mine": "true"}, ig=tmp_path)
    assert r["items"][0]["id"] == "UCme"
    assert "error" in api.get({}, "channels", {"part": "id"}, ig=tmp_path)
    assert not hasattr(uploads, "env_ready")


# ---------- B12, B15: CUE ----------

def test_b12_a_broken_team_is_not_called_not_built(tmp_path, monkeypatch):
    from smm_core import cue, platforms
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    d = tmp_path / "accounts" / "a"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"platforms": {"instagram": {"enabled": True}, "youtube": {"enabled": True},
                                                             "linkedin": {"enabled": True}}}))
    monkeypatch.setattr(platforms, "built", lambda *a: [platforms.discover()["instagram"]])
    monkeypatch.setattr(platforms, "broken", lambda *a: {"04_YouTube": "platform.json: Expecting value"})
    assert cue.not_built("a") == ["LinkedIn"]


def test_b15_decide_packs_is_all_or_nothing(tmp_path, monkeypatch):
    from smm_core import cue
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    d = tmp_path / "accounts" / "a"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"platforms": {"instagram": {"enabled": True}, "youtube": {"enabled": True}}}))
    calls = []

    class R:
        def __init__(self, out, rc=0):
            self.stdout, self.stderr, self.returncode = out, "", rc

    def fake(p, module, args, extra_env=None, timeout=3600):
        calls.append((p.id, args))
        if "list" in args:
            return R("Pack PK-2027-01-05-11111111 (1 post(s)" if p.id == "instagram" else "")
        return R("APPROVED")
    monkeypatch.setattr(cue, "_run", fake)
    rc, out = cue.decide("a", "yes", packs="PK-2027-01-05-11111111,PK-2027-01-05-99999999")
    assert rc == 1 and "Nothing was recorded" in out
    assert not [c for c in calls if "yes" in c[1]]


# ---------- B13, B14 ----------

def test_b13_shared_text_has_no_instagram_leftovers():
    from smm_core import postiz_publish, setup_tools
    src = Path(postiz_publish.__file__).read_text()
    assert "YT-29" in src
    assert '"regionCode": "IN"' not in Path(setup_tools.__file__).read_text()
    from yt import yt_jobs
    assert not [k for k in yt_jobs.PROFILE_FROM_CONFIG if "Instagram" in k]


def test_b14_account_env_gets_each_teams_key_names(tmp_path):
    from smm_core import runner
    env = tmp_path / ".env"
    env.write_text("POSTIZ_API_KEY=keep-me\n")
    added = runner.merge_env_example(env, TEAM / "accounts" / "_template" / ".env.example")
    t = env.read_text()
    assert {"YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"} <= set(added) and "POSTIZ_API_KEY=keep-me" in t
    assert t.count("POSTIZ_API_KEY=") == 1
    assert runner.merge_env_example(env, TEAM / "accounts" / "_template" / ".env.example") == []
