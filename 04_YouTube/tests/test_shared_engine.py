"""Regressions for the shared engine changes the YouTube team needed (docs/SHARED_CHANGES.md, applied 29 Dec 2026) and
for the combined CUE -> Instagram + YouTube E2E of 29 Dec 2026 (/tmp/E2E_CUE_IG_YT.md). No run-time bridge any more."""
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path

from conftest import make_account
from smm_core import approval, checker, fileio, publisher
from test_uploads import NOW, approve_all, pack_post
from yt import uploads, yt_jobs

TEAM = Path(__file__).resolve().parents[1]


def test_the_compat_bridge_is_gone_and_the_engine_has_the_changes():
    assert not (TEAM / "src" / "yt" / "compat.py").exists() and not (TEAM / "tests" / "_bridge").exists()
    src = inspect.getsource(approval)
    assert 'glob("IG_' not in src and '"plans/IG_' not in src and '"community/IG_' not in src
    assert "post_check" in inspect.getsource(checker.check) or "_hook" in inspect.getsource(checker.check)
    assert "postiz_settings" in inspect.getsource(publisher.prepare)
    from smm_core import postiz_publish
    assert "postiz_settings" in inspect.getsource(postiz_publish.build_payload)


def test_checker_dispatches_to_the_youtube_upload_checker(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a)
    text = post.read_text()
    assert checker.check(text, None) == []                          # Title/Description/Chapters/Tags, not Hooks/Caption
    assert any("Kind" in p for p in checker.check(text.replace("Kind: long\n", ""), None))


def test_publisher_payload_has_youtube_fields_thumbnail_and_description(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a)
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, NOW, strict_media=False, jit=False)
    assert r.ok, r.reason
    pf = r.payload["platform_fields"]
    assert pf["title"] and pf["kind"] == "long" and r.payload["caption"] == pf["description"]
    assert [Path(f).name for f in r.payload["media_files"]] == ["ep1.mp4", "ep1_thumb.png"]     # the video, then the thumbnail
    assert not any("not sent to Instagram" in w for w in r.payload["warnings"])
    assert r.payload["post_file"] == str(post)


def test_build_payload_uses_the_youtube_settings_hook():
    from smm_core import postiz_publish as pp
    prep = {"platform_fields": {"title": "A title", "privacy": "public", "tags": ["x"], "thumbnail": "t.png", "description": "Desc"},
            "caption": "ignored", "media_kind": "video"}
    body = pp.build_payload(prep, "yt-ch-1", "youtube", [{"id": "v", "path": "pv"}, {"id": "t", "path": "pt"}],
                            datetime(2027, 1, 2, 18, 0, tzinfo=timezone.utc), "youtube")
    post = body["posts"][0]
    assert post["settings"]["__type"] == "youtube" and post["settings"]["title"] == "A title" and post["settings"]["thumbnail"]["id"] == "t"
    assert post["value"][0]["content"] == "Desc" and post["value"][0]["image"] == [{"id": "v", "path": "pv"}]


def test_the_caption_file_is_part_of_the_owners_yes(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a)
    assert "ep1.en.srt" in approval.media_names(post.read_text())
    missing, joined = approval.media_state(a.ig, post.read_text())
    assert not missing and "ep1.en.srt:" in joined
    approve_all(a)
    yes = [r for r in approval.rows(a.ig) if r["decision"] == "yes"][-1]
    assert "ep1.en.srt:" in yes["media_sha256"]


def _published(a, posts, slot="2026-12-30T18:30:00+00:00"):
    for p in posts:
        fileio.append_row(a.ig / "board" / "published.csv", ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"],
                          {"time": "2026-12-30T18:00", "path": approval._rel(a.ig, p), "sha256": approval.file_hash(p), "mode": "queue",
                           "scheduled_at": slot, "postiz_post_id": "p1", "note": ""})


def test_two_uploads_with_one_title_get_two_video_ids_and_postiz_uploads_list_owner_steps(tmp_path):
    a = make_account(tmp_path)
    p1, p2 = pack_post(a, 1, kind="short", at=""), pack_post(a, 2, kind="short", at="")
    long_ = pack_post(a, 3, at="")
    _published(a, [p1, p2, long_])
    title_s = uploads.post_check.youtube_fields(p1.read_text())["title"]
    title_l = uploads.post_check.youtube_fields(long_.read_text())["title"]
    (a.ig / "data").mkdir(exist_ok=True)
    (a.ig / "data" / "YT_videos.csv").write_text("video_id,title,kind,published_at,duration_s,privacy\n"
                                                 f"s1,{title_s},short,2026-12-30T18:30:00Z,45,public\n"
                                                 f"s2,{title_s},short,2026-12-30T18:31:00Z,45,public\n"
                                                 f"l1,{title_l},long,2026-12-30T18:30:00Z,3500,public\n")
    assert uploads.match_postiz_uploads(a.ig, NOW) == 3
    ids = [r["video_id"] for r in fileio.read_rows(uploads.videos_file(a.ig))]
    assert sorted(ids) == ["l1", "s1", "s2"]                        # never one video id for two uploads
    steps = (a.ig / "board" / uploads.OWNER_STEPS).read_text()
    assert "(l1)" in steps and "Test & Compare" in steps          # Studio-only steps for a Postiz upload too
    assert uploads.match_postiz_uploads(a.ig, NOW) == 0             # idempotent


def test_a_thumbnail_brief_is_an_owner_step_in_karna_hai(tmp_path):
    a = make_account(tmp_path)
    from helpers import example
    (a.ig / "designs").mkdir(exist_ok=True)
    (a.ig / "designs" / "YT_thumbs_2026-12-30.md").write_text(example("YT-24-thumbnail-brief/good.md", MEDIA="ep1_long.mp4"))
    todo = yt_jobs.owner_todo(a)
    assert any("Get suggestions" in t and "YT_thumbs_2026-12-30.md" in t for t in todo), todo
    (a.ig / "designs" / "YT_thumbs_2026-12-31.md").write_text(example("YT-24-thumbnail-brief/good.md", MEDIA="ep1_long.mp4"))
    yt_jobs.owner_todo(a)
    assert (a.ig / "board" / uploads.OWNER_STEPS).read_text().count("(thumb:ep1_long.mp4)") == 1      # one step per video


def test_a_video_whose_pack_the_owner_refused_is_packaged_again(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, at="")
    assert "ep1.mp4" not in yt_jobs.unpacked_media(a)
    item = next(i for i in approval.pending(a.ig, None, NOW) if i["kind"] == "post")
    approval.decide(a.ig, item["id"], "no", by="owner", why="title too long", now=NOW)
    assert "ep1.mp4" in yt_jobs.unpacked_media(a)                  # NEW_EDITED_MEDIA: the writer gets his no and rewrites
    post.write_text(post.read_text() + "\n")                        # the rewrite (a new version) names it again
    assert "ep1.mp4" not in yt_jobs.unpacked_media(a)


def test_runner_report_lists_youtube_owner_steps(tmp_path):
    from smm_core import runner
    a = make_account(tmp_path)
    uploads._owner_step(a.ig, "vidX", "A title", ["Studio > Editor: end screen and cards"], NOW)
    text = runner.report(a, runner.now_ist("2026-12-30T20:30:00+00:00"))
    todo = text.split("## ", 3)[2] if text.count("## ") >= 2 else text
    assert "end screen and cards" in todo


def test_every_agent_run_denies_linkedin_fetches(tmp_path):
    from smm_core import runner
    a = make_account(tmp_path)
    for agent in ("yt-producer", "yt-researcher", "yt-manager"):
        _, deny = runner.allowed_tools(a, agent)
        assert "WebFetch(domain:linkedin.com)" in deny and "WebFetch(domain:www.linkedin.com)" in deny


def test_runner_sends_with_the_accounts_platform(tmp_path, monkeypatch):
    from smm_core import runner
    a = make_account(tmp_path)
    seen = []
    monkeypatch.setattr(runner.subprocess, "run", lambda cmd, **k: (seen.append(cmd), runner.subprocess.CompletedProcess(cmd, 0, "{}", ""))[1])
    runner._postiz(a, "send", "--file", "x.md")
    runner._postiz(a, "health")
    assert seen[0][seen[0].index("send") + 1:seen[0].index("send") + 3] == ["--platform", "youtube"]
    assert "--platform" not in seen[1]


def test_profile_missing_counts_the_other_teams_answers_without_importing_them(tmp_path):
    from smm_core import platforms, runner
    ig = platforms.discover()["instagram"]
    m = runner._static_value(ig, ig.hooks["jobs"], "PROFILE_FROM_CONFIG")
    assert isinstance(m, dict) and "Instagram handle" in m
    a = make_account(tmp_path)
    assert "Instagram handle" not in runner.profile_missing(a)


def test_youtube_setup_probes(tmp_path, monkeypatch):
    from smm_core import setup_tools as S
    a = make_account(tmp_path)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    ctx = S.Ctx(a.name, yes=True)
    assert ctx.ig == a.ig                                         # accounts/<a>/youtube, not instagram
    assert S.PROBES["postiz-channel-youtube"](ctx) and S.PROBES["google-cloud-project"](ctx)
    assert S.PROBES["drive-folders-youtube"](ctx)
    assert not S.PROBES["youtube-verified"](ctx)                  # only the owner's yes counts
    ctx.save_cfg({"channel_verified": True})
    assert S.PROBES["youtube-verified"](ctx)
    assert "youtube" in S.enabled_platforms(a.name) and "--platform youtube" in S.owner_cmd(a.name)
    tools = json.loads((TEAM / "team" / "tools.json").read_text())["tools"]
    empty = [t["id"] for t in tools if t["kind"] in ("login", "api") and not t["check"]]
    assert not empty, f"a login with no check always shows as ready: {empty}"


def test_switching_to_the_api_sender_never_uploads_what_postiz_already_has(tmp_path):
    a = make_account(tmp_path, sender="api")
    post = pack_post(a, at="")
    approve_all(a)
    _published(a, [post])
    assert uploads.due_posts(a.ig, NOW) == []


def test_youtube_tools_use_the_runners_clock(tmp_path, monkeypatch):
    from yt import api
    monkeypatch.setenv("SMM_NOW", "2027-01-07T10:05:00+00:00")
    assert api.quota_day() == "2027-01-07"
    import yt_collect
    import yt_upload
    assert "fileio.utcnow()" in Path(yt_collect.__file__).read_text() and "fileio.utcnow()" in Path(yt_upload.__file__).read_text()


def test_guest_missing_info_reaches_the_owner_as_questions(tmp_path, monkeypatch):
    from helpers import example
    from yt import guest
    monkeypatch.setenv("SMM_NOW", "2026-12-29T10:00:00+00:00")
    a = make_account(tmp_path)
    guest.intake(a.ig, "Jane Doe", "https://www.linkedin.com/in/jane-doe-123", record_date="2027-01-02")
    (a.ig / "research" / "YT_guest_2026-12-29_jane-doe.md").write_text(example("YT-08-guest-research/good.md"))
    qs = [t for t in yt_jobs.owner_todo(a) if t.startswith("guest jane-doe:")]
    assert qs and "two sources differ" in qs[0] and "GQ-" in qs[0] and "smm.cue done" in qs[0]
    monkeypatch.setenv("SMM_NOW", "2027-01-05T10:00:00+00:00")       # recorded: no more questions
    assert not [t for t in yt_jobs.owner_todo(a) if t.startswith("guest ")]


def test_a_short_that_opens_with_a_greeting_or_filler_is_blocked(tmp_path):
    import script_check
    from helpers import example, activate_test_profile
    activate_test_profile(tmp_path)
    good = example("YT-23-shorts-scripts/good.md")
    f = Path("scripts/YT_short_2026-12-29_x.md")
    assert script_check.check(f, good) == []
    first = good.split("## Script\n", 1)[1].splitlines()[0]
    for bad in ("[host] So, hi everyone, welcome back to the channel.", "[guest] Um, so basically we were losing customers."):
        assert any("RR-20" in p for p in script_check.check(f, good.replace(first, bad))), bad


def test_a_title_that_opens_with_the_guests_name_gets_a_warning(tmp_path):
    from helpers import example, activate_test_profile
    from yt import post_check
    activate_test_profile(tmp_path)
    up = example("YT-26-upload-pack/good_long.md")
    assert not any("RR-07" in w for w in post_check.warnings(up))
    bad = up.replace("## Title\n", "## Title\nJane Doe on ", 1)
    assert any("RR-07" in w for w in post_check.warnings(bad))


def test_a_video_whose_pack_the_review_rejected_is_packaged_again(tmp_path):
    import os
    import time
    a = make_account(tmp_path)
    post = pack_post(a, at="")
    assert "ep1.mp4" not in yt_jobs.unpacked_media(a)
    rev = a.ig / "checks" / "YT_pack_2026-12-29.md"
    rev.write_text("# Pack review\n2027-W01/2026-12-29/post_1.md: REJECT YP-04 the title repeats the thumbnail\n")
    t = time.time() + 5
    os.utime(rev, (t, t))
    assert "ep1.mp4" in yt_jobs.unpacked_media(a)                  # NEW_EDITED_MEDIA: redo_on pack can run
    assert post.exists()


def test_one_video_one_upload_a_rewrite_next_to_its_old_version(tmp_path):
    import os
    import time
    a = make_account(tmp_path)
    old = pack_post(a, 1, at="")
    new = old.parent / "post_4.md"
    new.write_text(old.read_text().replace("## Title\n", "## Title\nNew angle: ", 1))
    t = time.time() + 5
    os.utime(new, (t, t))
    rev = a.ig / "checks" / "YT_pack_2026-12-29.md"
    rev.write_text(rev.read_text() + "2027-W01/2026-12-29/post_4.md: PASS score 8 (YP-04)\n")
    os.utime(rev, (t + 1, t + 1))
    posts = [i["path"] for i in approval.pending(a.ig, None, NOW) if i["kind"] == "post"]
    assert posts == ["pack/2027-W01/2026-12-29/post_4.md"]          # only the newest version of one video is offered


def test_a_second_version_of_a_sent_video_is_never_sent(tmp_path):
    a = make_account(tmp_path)
    first = pack_post(a, 1, at="")
    approve_all(a)
    _published(a, [first])
    second = first.parent / "post_5.md"
    second.write_text(first.read_text().replace("## Title\n", "## Title\nAgain: ", 1))
    rec = a.ig / "checks" / "YT_pack_2026-12-29.md"
    rec.write_text(rec.read_text() + "2027-W01/2026-12-29/post_5.md: PASS score 8 (YP-04)\n")
    it = next(i for i in approval.items(a.ig, None) if i["path"].endswith("post_5.md"))
    assert not it["ready"] and any("already went out" in p for p in it["problems"])     # never offered
    from smm_core import approval as ap
    led = a.ig / "board" / "approvals.csv"
    sha = ap.file_hash(second)
    _, media = ap.media_state(a.ig, second.read_text())
    fileio.append_row(led, ap.FIELDS, {"at": NOW.isoformat(), "id": ap.make_id("post", sha), "kind": "post", "path": ap._rel(a.ig, second),
                                       "sha256": sha, "media_sha256": media, "decision": "yes", "by": "owner",
                                       "expires_at": "2027-01-05T00:00:00+00:00", "why": "test"})
    r = publisher.prepare(a.ig, second, None, NOW, strict_media=False, jit=False)
    assert not r.ok and "already sent: its video ep1.mp4" in r.reason


def test_the_approval_list_carries_the_pack_keys_even_when_the_title_is_cut(tmp_path, capsys):
    from smm_core import approve
    a = make_account(tmp_path)
    pack_post(a, 1, at="")
    approve.main(["--account", a.name, "list", "--now", NOW.isoformat()])
    line = next(ln for ln in capsys.readouterr().out.splitlines() if " post " in ln)
    assert "pack:2027-W01,2026-12-29" in line


def test_after_a_no_on_the_rewrite_the_older_passed_version_does_not_hide_the_video(tmp_path):
    import os
    import time
    a = make_account(tmp_path)
    old = pack_post(a, 1, at="")                                     # reviewed PASS (pack_post writes the review)
    new = old.parent / "post_4.md"
    new.write_text(old.read_text().replace("## Title\n", "## Title\nNew angle: ", 1))
    t = time.time() + 5
    os.utime(new, (t, t))
    rev = a.ig / "checks" / "YT_pack_2026-12-29.md"
    rev.write_text(rev.read_text() + "2027-W01/2026-12-29/post_4.md: PASS score 8 (YP-04)\n")
    os.utime(rev, (t + 1, t + 1))
    item = next(i for i in approval.pending(a.ig, None, NOW) if i["path"].endswith("post_4.md"))
    approval.decide(a.ig, item["id"], "no", by="owner", why="lead with the number", now=NOW)
    assert "ep1.mp4" in yt_jobs.unpacked_media(a)
