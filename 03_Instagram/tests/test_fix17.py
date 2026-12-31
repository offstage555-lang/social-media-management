"""The 17 issues of the independent test (H1-H3, M1-M8, L1-L6), the owner decisions D-23 (bulk approval) and D-24 (the PC
is the server: nothing runs while it is off, it catches up when it wakes) and D-25 (the host's name). No network."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from smm import approval, checker, fileio, host, publisher, runner, setup_tools

TEAM = Path(__file__).resolve().parents[1]
REPO = TEAM.parent
sys.path.insert(0, str(TEAM / "tests"))
sys.path.insert(0, str(TEAM / "tools"))
import test_runner as T  # noqa: E402
from test_postiz import NOW, approve, pz  # noqa: E402,F401  (pz is a fixture)

STATE_SYNC = REPO / "01_Main_Manager" / "setup" / "state_sync.py"


@pytest.fixture
def acc(tmp_path, monkeypatch, pz):  # noqa: F811
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    T.full_setup(a)
    env = (a.dir / ".env").read_text().replace("POSTIZ_API_URL=http://localhost:4007/api/public/v1", f"POSTIZ_API_URL={pz.url}")
    (a.dir / ".env").write_text(env.replace("POSTIZ_API_KEY=FAKE_pz", f"POSTIZ_API_KEY={pz.key}"))
    return a


def t(s):
    return runner.now_ist(s)


def rows(p):
    return fileio.read_rows(p)


# ---------- H1: two writers on the state repo lose nothing ----------

def _sync(root, *args, env=None):
    e = dict(os.environ, SMM_ROOT=str(root), SMM_STATE_PRIVATE_OK="1", **(env or {}))
    return subprocess.run([sys.executable, str(STATE_SYNC), "--account", "demo", *args], capture_output=True, text=True, env=e)


def test_h1_merge_driver_merges_json_by_key_and_takes_the_later_time():
    sys.path.insert(0, str(STATE_SYNC.parent))
    import state_sync as ss
    base = {"jobs": {"a": {"last_ok": "2026-12-21T10:00"}}, "last_tick": "2026-12-21T10:02"}
    ours = {"jobs": {"a": {"last_ok": "2026-12-21T11:00"}}, "last_tick": "2026-12-21T11:02"}
    theirs = {"jobs": {"a": {"last_ok": "2026-12-21T10:00"}, "b": {"last_ok": "2026-12-21T10:30"}}, "last_tick": "2026-12-21T10:40"}
    m = ss._merge(base, ours, theirs)
    assert m["jobs"]["a"]["last_ok"] == "2026-12-21T11:00" and m["jobs"]["b"]["last_ok"] == "2026-12-21T10:30"
    assert m["last_tick"] == "2026-12-21T11:02"
    assert ss._merge([1], [1, 2], [1, 3]) == [1, 2, 3]


@pytest.mark.skipif(not shutil.which("git"), reason="git needed")
def test_h1_cue_session_and_hourly_tick_pushing_at_once_keep_every_row(tmp_path):
    bare = tmp_path / "state.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    r1, r2 = tmp_path / "tick", tmp_path / "cue"
    b1 = r1 / "accounts" / "demo" / "instagram" / "board"
    b1.mkdir(parents=True)
    head = "at,id,kind,path,sha256,media_sha256,decision,by,expires_at,why\n"
    (b1 / "approvals.csv").write_text(head + "2026-12-21T09:00,P-1,post,p1,s1,,yes,owner,x,\n")
    (b1 / "runner_state.json").write_text(json.dumps({"jobs": {"a": {"last_ok": "2026-12-21T09:00"}}}))
    assert _sync(r1, "init", "--remote", f"file://{bare}").returncode == 0
    (r2 / "accounts").mkdir(parents=True)
    subprocess.run(["git", "clone", "-q", str(bare), str(r2 / "accounts" / "demo")], check=True)
    b2 = r2 / "accounts" / "demo" / "instagram" / "board"
    with open(b1 / "approvals.csv", "a") as f:                                       # the hourly tick
        f.write("2026-12-21T10:00,P-2,post,p2,s2,,yes,owner,x,\n")
    (b1 / "runner_state.json").write_text(json.dumps({"jobs": {"a": {"last_ok": "2026-12-21T10:00"}}}))
    with open(b2 / "approvals.csv", "a") as f:                                       # the owner's yes in a CUE chat
        f.write("2026-12-21T10:01,P-3,post,p3,s3,,yes,owner-chat,x,\n")
    (b2 / "runner_state.json").write_text(json.dumps({"jobs": {"a": {"last_ok": "2026-12-21T09:00"}, "b": {"last_ok": "2026-12-21T10:01"}}}))
    assert _sync(r1, "push").returncode == 0
    p = _sync(r2, "push")
    assert p.returncode == 0 and "pushed" in p.stdout, p.stdout + p.stderr
    assert _sync(r1, "pull").returncode == 0
    for b in (b1, b2):
        text = (b / "approvals.csv").read_text()
        assert all(f"P-{n}" in text for n in (1, 2, 3)) and text.count("at,id,kind") == 1
        st = json.loads((b / "runner_state.json").read_text())
        assert st["jobs"]["a"]["last_ok"] == "2026-12-21T10:00" and st["jobs"]["b"]["last_ok"] == "2026-12-21T10:01"
    assert "merge=union" in (r1 / "accounts" / "demo" / ".gitattributes").read_text()


@pytest.mark.skipif(not shutil.which("git"), reason="git needed")
def test_h1_a_push_that_keeps_failing_exits_1_and_reaches_dikkat(tmp_path, monkeypatch):
    bare = tmp_path / "state.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    a = runner.Account("demo", tmp_path)
    runner.start(a, t("2026-12-21T09:30:00+05:30"))
    assert _sync(tmp_path, "init", "--remote", f"file://{bare}").returncode == 0
    subprocess.run(["git", "-C", str(a.dir), "remote", "set-url", "origin", f"file://{tmp_path}/gone.git"], check=True)
    (a.board / "x.csv").write_text("a\n1\n")
    r = _sync(tmp_path, "push")
    assert r.returncode == 1 and "PUSH CONFLICT" in r.stdout and (a.board / "sync_conflict.json").exists()
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    assert "State repo push nahi hua" in runner.report(a, t("2026-12-21T10:00:00+05:30")).split("## Dikkat")[1]


# ---------- H2: a lost log row never sends a post twice ----------

def test_h2_lost_log_rows_never_send_a_post_twice(acc, pz):  # noqa: F811
    T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=t(NOW))
    assert pz.creates() == 1
    for f in ("postiz_log.csv", "published.csv", "postiz_media.csv"):          # a session that never pushed, a restored backup
        (acc.board / f).unlink()
    ok, kind, note = runner.publish_due(acc, fake=False, now=t("2026-12-21T10:20:00+05:30"))
    assert pz.creates() == 1 and len(pz.posts) == 1, note
    last = rows(acc.board / "postiz_log.csv")[-1]
    assert last["mode"] == "queue" and last["postiz_post_id"] == "p1" and "not sent again" in last["note"]
    assert publisher.send_state(acc.ig, last["sha256"]) == "queued"


def test_h2_same_caption_other_version_is_still_sent(acc, pz):  # noqa: F811
    T._post(acc, n=1)
    T._post(acc, n=2)                     # the fixture gives both the same caption; only the log tells them apart
    approve(acc, 1)
    approve(acc, 2)
    runner.publish_due(acc, fake=False, now=t(NOW))
    assert pz.creates() == 2


# ---------- H3: the clip captions never wait for the script draft review ----------

def test_h3_captions_depend_only_on_research_and_plan_and_draft_review_is_a_first_run_job():
    jobs = {j["id"]: j for j in runner.jobs()}
    assert jobs["captions"]["after"] == ["research-weekly", "weekly-plan"]
    assert "DRAFT_REVIEW_PASS" not in jobs["captions"].get("needs", [])
    assert "draft-review" in runner.FIRST_RUN and jobs["draft-review"]["event"] == "first_run"
    assert jobs["draft-review"]["after"] == ["scripts"]


def test_h3_install_on_a_friday_gives_the_first_pack_the_same_day(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, t("2026-12-25T09:30:00+05:30"))                 # Friday
    T.full_setup(a)
    (a.root / "drive" / "edited" / "clip_1.mp4").write_bytes(b"v")
    for h in range(9, 17):
        T.tick(a, f"2026-12-25T{h:02d}:05:00+05:30")
    js = a.state()["jobs"]
    assert js["captions"].get("last_ok", "").startswith("2026-12-25"), js["captions"]
    assert list((a.ig / "pack").glob("*/2026-12-25/post_*.md"))


# ---------- M1: the cloud session installs only its extras ----------

def test_m1_cloud_session_skips_media_tools_unless_media_is_asked(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_EXTRAS", "youtube")
    only = "faster-whisper,whisper-model,opencv,playwright,matplotlib,google-api-client"
    doc = setup_tools.run(setup_tools.Ctx("demo", check_only=True, out=lambda *a: None), only=only)
    r = {x["id"]: x for x in doc["tools"]}
    assert all(r[k]["action"] == "n/a" for k in ("faster-whisper", "whisper-model", "opencv", "playwright", "matplotlib"))
    assert r["google-api-client"]["action"] != "n/a"
    monkeypatch.setenv("SMM_EXTRAS", "youtube,media")
    doc = setup_tools.run(setup_tools.Ctx("demo", check_only=True, out=lambda *a: None), only=only)
    assert {x["id"]: x for x in doc["tools"]}["faster-whisper"]["action"] != "n/a"
    assert "SMM_EXTRAS=extras" in (REPO / "install.py").read_text()


# ---------- M2, M3: cron PATH, Windows task with spaces ----------

def test_m2_cron_line_gives_the_tick_a_path_with_local_bin(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "linux")
    line = host.cron_line("demo", py="/srv/r/.venv/bin/python", root=tmp_path)
    tick_part = line.split("&&", 1)[1]
    assert tick_part.strip().startswith("PATH=") and str(Path.home() / ".local" / "bin") in tick_part
    assert "/srv/r/.venv/bin" in tick_part and line.endswith("# smm demo")


def test_m3_windows_task_runs_one_quoted_cmd_file_that_logs(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "windows")
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_SCHED_DIR", str(tmp_path / "sched"))
    root = tmp_path / "Harsh Pandey" / "repo"
    host.install_schedule("demo", root)
    cmd = host.tick_cmd_path("demo", root)
    body = cmd.read_text()
    assert f'cd /d "{runner.TEAM}"' in body and ">> \"" in body and "tick.log" in body and "2>&1" in body
    args = host.schtasks_args("demo", root=root)
    xml = host.task_xml_path("demo", root).read_text(encoding="utf-16")
    assert f"<Command>{cmd}</Command>" in xml and args[args.index("/XML") + 1] == str(host.task_xml_path("demo", root))
    # VERIFY_PC bug 5: runs on battery, not stopped when unplugged, a missed start runs after wake, one at a time
    for k in ("<DisallowStartIfOnBatteries>false", "<StopIfGoingOnBatteries>false", "<StartWhenAvailable>true",
              "<MultipleInstancesPolicy>IgnoreNew"):
        assert k in xml, k


# ---------- M4: inbox paths survive a new checkout ----------

def test_m4_inbox_paths_resolve_under_this_checkout(tmp_path):
    ig = tmp_path / "accounts" / "demo" / "instagram"
    (ig.parent / "cache" / "drive" / "edited_inbox").mkdir(parents=True)
    ig.mkdir(parents=True)
    (ig / "config.json").write_text(json.dumps({"edited_inbox": "/sessions/old-123/accounts/demo/cache/drive/edited_inbox",
                                                "video_inbox": "cache/drive/video_inbox", "photo_inbox": str(tmp_path / "drive")}))
    cfg = fileio.load_config(ig)
    assert cfg["edited_inbox"] == str(ig.parent / "cache" / "drive" / "edited_inbox")
    assert cfg["video_inbox"] == str(ig.parent / "cache" / "drive" / "video_inbox")
    assert cfg["photo_inbox"] == str(tmp_path / "drive")                    # a Drive for Desktop path stays as it is
    assert approval._cfg(ig)["edited_inbox"] == cfg["edited_inbox"]


# ---------- M5: expired posts, one line per pack, relist --pack, gone after 72 h ----------

def _day_pack(a, day="2026-12-22", n=4):
    for i in range(1, n + 1):
        T._post(a, n=i)
        src = a.ig / "pack" / "2026-W52" / f"post_{i}.md"
        d = a.ig / "pack" / "2026-W52" / day
        d.mkdir(parents=True, exist_ok=True)
        os.replace(src, d / f"post_{i}.md")
    (a.ig / "checks" / f"IG_pack_{day}.md").write_text("".join(f"- 2026-W52/{day}/post_{i}.md: PASS score 9\n" for i in range(1, n + 1)))


def test_m5_expired_posts_are_one_line_per_pack_with_relist_and_leave_after_72h(acc):
    _day_pack(acc)
    approval.pending(acc.ig, "igaming", t("2026-12-21T10:00:00+05:30"))            # first seen
    rep = runner.report(acc, t("2026-12-23T11:00:00+05:30"))                       # 49 h later
    karna = rep.split("## Karna hai")[1].split("## Kaise hoga")[0]
    assert karna.count("relist --pack 2026-12-22") == 1 and "4 post" in karna and "agle pack mein dobara" not in karna
    ids = approval.relist_pack(acc.ig, "2026-12-22", "igaming", t("2026-12-23T11:00:00+05:30"))
    assert len(ids) == 4
    pid, its = approval.pack_items(acc.ig, "2026-12-22", "igaming", t("2026-12-23T11:05:00+05:30"))
    assert len(its) == 4                                                            # offered again as one pack
    approval.pending(acc.ig, "igaming", t("2026-12-23T11:05:00+05:30"))
    late = runner.report(acc, t("2026-12-26T12:00:00+05:30"))                      # > 72 h after the relist
    assert "relist --pack 2026-12-22" not in late
    r = subprocess.run([sys.executable, "-m", "smm.approve", "--account", "demo", "relist", "--pack", "2026-12-22",
                        "--now", "2026-12-26T12:00:00+05:30"], cwd=TEAM, capture_output=True, text=True,
                       env=dict(os.environ, SMM_ROOT=str(acc.root)))
    assert "4 expired post(s)" in r.stdout, r.stdout + r.stderr


# ---------- M6: one bad post never fails the day's batch ----------

def test_m6_a_bad_post_is_moved_aside_and_only_it_is_retried(acc, monkeypatch):
    job = next(j for j in runner.jobs() if j["id"] == "captions")
    now = t("2026-12-22T14:05:00+05:30")

    def fake_output(job_, a, out, now_):
        d = a.ig / "pack" / runner.week_of(now_) / now_.date().isoformat()
        d.mkdir(parents=True, exist_ok=True)
        for n in (1, 2, 3):
            (d / f"post_{n}.md").write_text(runner._fake_pack_post(n, "W x"))
        return "DONE"
    monkeypatch.setattr(runner, "fake_output", fake_output)
    monkeypatch.setattr(runner, "quality_gate", lambda j, a, o: "pack_check: FAIL hook" if o.name == "post_2.md" else "")
    s = acc.state()
    ok, kind, note, outs = runner.run_ai(job, acc, now, True, "Tue 14:00 IST", s)
    day = acc.ig / "pack" / runner.week_of(now) / "2026-12-22"
    assert ok and kind == "ok" and "1 failed the checker" in note
    assert (day / "rejected" / "post_2.md").exists() and not (day / "post_2.md").exists() and (day / "post_1.md").exists()
    assert len(outs) == 2 and s["jobs"]["captions"]["rejected_items"]["files"] == ["post_2.md"]
    s["jobs"]["captions"]["retry_only"] = ["post_2.md"]
    p = runner.prompt_for(job, acc, ["pack/x/post_*.md"], "retry", s)
    assert "ONLY for the items the checker rejected: post_2.md" in p
    assert not [x for x in approval.post_files(acc.ig) if "rejected" in x.as_posix()]  # never offered to the owner


# ---------- M7, L6: agents' reads and the check-tool commands ----------

def test_m7_only_the_community_agent_reads_followers_data_and_nobody_reads_other_accounts(acc):
    (acc.root / "accounts" / "other" / "instagram").mkdir(parents=True)
    _, deny_r = runner.allowed_tools(acc, "researcher")
    _, deny_c = runner.allowed_tools(acc, "community")
    assert "Read(accounts/*/instagram/community/**)" in deny_r and "Read(accounts/*/instagram/leads/**)" in deny_r
    assert "Read(accounts/*/instagram/community/**)" not in deny_c
    assert "Read(accounts/other/**)" in deny_r and "Read(accounts/other/**)" in deny_c


def test_l6_windows_agents_can_run_the_check_tools_with_python_or_py(acc, monkeypatch):
    monkeypatch.setenv("SMM_OS", "windows")
    allow, deny = runner.allowed_tools(acc, "writer")
    assert "Bash(python 03_Instagram/tools/pack_check.py:*)" in allow and "Bash(py 03_Instagram/tools/pack_check.py:*)" in allow
    assert "Bash(py 03_Instagram/tools/postiz_publish.py:*)" in deny
    assert runner.agent_env()["PATH"].split(os.pathsep)[0] == str(Path(sys.executable).parent)
    job = next(j for j in runner.jobs() if j["id"] == "captions")
    assert "run the check tools as `python 03_Instagram/tools" in runner.prompt_for(job, acc, ["pack/x/post_*.md"], "", acc.state())


# ---------- M8 + D-24: the posting window ----------

def test_m8_default_window_has_16_even_slots_and_no_night(tmp_path):
    ig = tmp_path / "accounts" / "demo" / "instagram"
    ig.mkdir(parents=True)
    table = publisher.slot_table(ig)
    assert len(table) == 16 and table[0] == "10:00" and table[-1] == "23:00" and all("10:00" <= x <= "23:00" for x in table)
    (ig.parent / "postiz.json").write_text(json.dumps({"slots": {"instagram": list(publisher.OLD_DEFAULT_SLOTS)}}))
    assert publisher.slot_table(ig) == table                                   # the old night table is not used
    (ig.parent / "postiz.json").write_text(json.dumps({"window": {"instagram": "12:00-20:00"}, "per_day": {"instagram": 5}}))
    assert publisher.slot_table(ig) == ["12:00", "14:00", "16:00", "18:00", "20:00"]
    (ig.parent / "postiz.json").write_text(json.dumps({"slots": {"instagram": ["02:00", "11:00", "19:00"]}}))
    assert publisher.slot_table(ig) == ["11:00", "19:00"]                       # the owner's own list, kept inside the window
    (ig.parent / "postiz.json").write_text(json.dumps({"per_day": {"instagram": 40}}))
    assert len(publisher.slot_table(ig)) == 16                                  # never more than 16 a day


def test_m8_start_replaces_the_old_night_table(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    a.dir.mkdir(parents=True)
    (a.dir / "postiz.json").write_text(json.dumps({"channels": {"instagram": {"id": "x"}}, "slots": {"instagram": list(publisher.OLD_DEFAULT_SLOTS)}}))
    runner.start(a, t("2026-12-21T09:30:00+05:30"))
    cfg = json.loads((a.dir / "postiz.json").read_text())
    assert "slots" not in cfg and "window" not in cfg and cfg["channels"]["instagram"]["id"] == "x"
    assert publisher.slot_table(a.ig)[0] == "10:00"                    # the profile's window (D-27)


def _gap(a, frm, to):
    s = a.state()
    s.setdefault("offline", []).append({"from": frm, "to": to})
    a.save(s)


def test_d24_posts_missed_while_the_pc_was_off_move_to_the_next_free_slots_once(acc, pz):  # noqa: F811
    for n in (1, 2):
        T._post(acc, n=n)
        approve(acc, n, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))     # slots 11:00 and 11:07 (V3 B-M3 lanes)
    assert pz.creates() == 2
    old = sorted(p["publishDate"] for p in pz.posts.values())
    _gap(acc, "2026-12-21T10:05+05:30", "2026-12-21T21:05+05:30")             # PC off from 10:05 to 21:05
    ok, kind, note = runner.publish_due(acc, fake=False, now=t("2026-12-21T21:05:00+05:30"))
    assert pz.creates() == 4 and len(pz.posts) == 2, note                      # old ones deleted, never two
    new = sorted(datetime_ist(p["publishDate"]) for p in pz.posts.values())
    assert new[0] >= "2026-12-21T22:00" and all("10:00" <= x[11:16] <= "23:00" for x in new) and len(set(new)) == 2, (old, new)
    runner.publish_due(acc, fake=False, now=t("2026-12-21T22:05:00+05:30"))
    assert pz.creates() == 4                                                    # moved once, not again
    rep = runner.report(acc, t("2026-12-21T22:10:00+05:30"))
    # round 2 C: the exact assert again (V3 B loosened it). post_2's yes reserved 11:00 (post_1's own 10:00 had passed, so
    # it took 11:07); the missed posts get their new slots in the order of their OLD slots: 11:00 -> 22:00, 11:07 -> 23:00
    assert "PC band hone se 2 post" in rep and "12-21 11:00 -> 12-21 22:00" in rep and "PC band/so raha tha" in rep
    assert "  - pack/2026-W52/post_2.md: 12-21 11:00 -> 12-21 22:00" in rep.splitlines(), rep
    assert "  - pack/2026-W52/post_1.md: 12-21 11:07 -> 12-21 23:00" in rep.splitlines(), rep


def datetime_ist(z):
    from datetime import datetime
    return datetime.fromisoformat(z.replace("Z", "+00:00")).astimezone(runner.TZ).isoformat()[:16]


def test_d24_a_missed_post_whose_yes_expired_is_not_sent_again(acc, pz):  # noqa: F811
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))
    _gap(acc, "2026-12-21T10:05+05:30", "2026-12-23T12:05+05:30")             # off for 2 days: the yes (48 h) has expired
    runner.publish_due(acc, fake=False, now=t("2026-12-23T12:05:00+05:30"))
    assert pz.creates() == 1 and not pz.posts                                  # taken back, never resent on an expired yes
    rep = runner.report(acc, t("2026-12-23T12:10:00+05:30"))
    # VERIFY_PC bug 1: offered again as a pack (relist --pack), no "moved ... abhi baaki" and no second contradicting line
    assert "relist --pack 2026-W52" in rep and "abhi baaki" not in rep and "dobara haan chahiye" not in rep


def test_d24_a_slot_passed_while_the_pc_was_on_is_left_to_postiz(acc, pz):  # noqa: F811
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))
    runner.publish_due(acc, fake=False, now=t("2026-12-21T12:05:00+05:30"))    # no gap recorded
    assert pz.creates() == 1 and len(pz.posts) == 1


def test_d24_the_tick_records_when_the_pc_was_off(acc):
    T.tick(acc, "2026-12-21T09:05:00+05:30")
    T.tick(acc, "2026-12-21T10:05:00+05:30")
    assert not acc.state().get("offline")
    T.tick(acc, "2026-12-22T08:05:00+05:30")
    assert acc.state()["offline"] == [{"from": "2026-12-21T10:05+05:30", "to": "2026-12-22T08:05+05:30"}]


def test_d24_a_weekly_job_missed_while_the_pc_was_off_runs_once(acc):
    job = next(j for j in runner.jobs() if j["id"] == "weekly-audit")          # Mon 10:00
    s = acc.state()
    s["jobs"]["weekly-audit"] = {"last_run": "2026-12-14T10:05+05:30", "last_ok": "2026-12-14T10:05+05:30"}
    s["offline"] = [{"from": "2026-12-21T08:05+05:30", "to": "2026-12-22T09:05+05:30"}]   # all of Monday
    now = t("2026-12-22T09:05:00+05:30")
    due, why = runner.is_due(job, acc, s, now)
    assert due and why.startswith("missed slot (PC off) Mon 21 Dec 10:00")
    s["jobs"]["weekly-audit"]["last_run"] = now.isoformat()
    assert not runner.is_due(job, acc, s, t("2026-12-22T10:05:00+05:30"))[0]   # once, not every tick
    s2 = acc.state()
    s2["jobs"]["weekly-audit"] = {"last_run": "2026-12-14T10:05+05:30"}
    assert not runner.is_due(job, acc, s2, now)[0]                             # no gap recorded: no catch-up


# ---------- L1, L2, L3 ----------

def test_l1_owner_cancel_updates_the_to_cancel_list(acc, pz):  # noqa: F811
    T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=t(NOW))
    runner.do_pause(acc, t("2026-12-21T10:10:00+05:30"), "stop")
    assert "pehle se Postiz" in runner.report(acc, t("2026-12-21T10:15:00+05:30"))
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", "demo", "--now", "2026-12-21T10:20:00+05:30",
                        "cancel"], cwd=acc.root, capture_output=True, text=True, env=dict(os.environ, SMM_ROOT=str(acc.root)))
    assert r.returncode == 0 and not pz.posts
    assert not (acc.board / "postiz_to_cancel.csv").exists()
    assert "pehle se Postiz" not in runner.report(acc, t("2026-12-21T10:25:00+05:30"))


def test_l2_a_pack_is_one_line_and_pause_is_one_line(acc):
    _day_pack(acc, n=5)
    now = t("2026-12-21T10:00:00+05:30")
    rep = runner.report(acc, now)
    karna = rep.split("## Karna hai")[1].split("## Kaise hoga")[0]
    assert karna.count("yes --pack PK-2026-12-22") == 1 and "yes --pack PK-2026-W52" not in karna
    assert "Aap approve karo: P-" not in karna
    pid, _ = approval.pack_items(acc.ig, "2026-12-22", "igaming", now)
    approval.decide_pack(acc.ig, pid, by="owner", now=now)
    runner.do_pause(acc, now, "stop")
    karna = runner.report(acc, now).split("## Karna hai")[1].split("## Kaise hoga")[0]
    assert karna.count("PAUSE ki wajah se ruke") == 1 and "PAUSED: board/PAUSE" not in karna


def test_l3_postiz_down_during_reconcile_is_a_wait_not_a_platform_error(acc, pz, monkeypatch):  # noqa: F811
    T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=t(NOW))
    real = runner._postiz

    def down(a, *args, **kw):
        if args and args[0] == "reconcile":
            return 1, "Postiz failed: Postiz HTTP 503"
        return real(a, *args, **kw)
    monkeypatch.setattr(runner, "_postiz", down)
    ok, kind, note = runner.publish_due(acc, fake=False, now=t("2026-12-21T12:00:00+05:30"))
    assert "platform errors" not in note and "haal abhi nahi mila" in note


# ---------- L4, L5 ----------

def test_l4_active_rule_files_name_only_scripts_that_exist():
    names = {p.name for p in REPO.rglob("*.py") if ".git" not in p.parts}
    bad = []
    for f in (REPO / "02_Common_Teams" / "core_rules").glob("*.md"):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("> **Partly historical"):
                continue
            bad += [f"{f.name}:{n}:{m}" for m in re.findall(r"[\w./-]+\.py\b", line) if Path(m).name not in names]
    assert not bad, bad


def test_l5_install_prompts_and_links_fit_the_os(monkeypatch):
    src = (TEAM.parent / "02_Common_Teams" / "messages" / "catalogue.json").read_text()      # owner lines live in the catalogue (D-27)
    assert '"sudo password aapke terminal mein' in src and '"Windows ek admin' in src
    tool = next(x for x in json.loads((TEAM / "team" / "tools.json").read_text())["tools"] if x["id"] == "drive-folders")
    assert tool["login"]["link_linux"].startswith("https://rclone.org")
    seen = []
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_NO_BROWSER", "1")
    ctx = setup_tools.Ctx("demo", check_only=True, out=seen.append)
    monkeypatch.setattr(setup_tools, "find_drive_inputs", lambda c: {})
    monkeypatch.setattr(ctx, "ask", lambda *a: "", raising=False)
    try:
        setup_tools.login_one(ctx, tool)
    except Exception:
        pass
    assert any("rclone.org" in x for x in seen) and not any("drive.google.com" in x for x in seen)


# ---------- D-23: the policy is written where CUE reads it ----------

def test_d23_bulk_approval_is_the_policy_in_claude_md_and_decisions():
    cl = (TEAM / "CLAUDE.md").read_text() + (TEAM.parent / "01_Main_Manager" / "CLAUDE.md").read_text()
    assert "Bulk approval is the policy" in cl and "open policy" not in cl and "ask him once" not in cl
    dec = (TEAM / "docs" / "DECISIONS.md").read_text()
    assert "| D-23 (answer) |" in dec and "| D-24 |" in dec and "10:00-23:00 IST" in dec


# ---------- D-25: the host's name ----------

def test_d25_host_name_tags_do_not_count_in_the_topic_cap_and_warn_when_missing():
    base = runner._fake_pack_post(1, "W x")
    assert checker.check(base, "igaming") == [] and len(checker.name_warnings(base)) == 2
    good = base.replace("## Hashtags\n#igaming", "## Hashtags\n#igaming #payments #HarshRajPandey #HarshPandey")
    good = good.replace("## Caption\n", "## Caption\nWith host Harsh Raj Pandey. ", 1)
    assert checker.check(good, "igaming") == [] and checker.name_warnings(good) == []
    too_many = good.replace("#payments", "#payments #compliance")
    assert any("3 topic hashtags" in p for p in checker.check(too_many, "igaming"))
    guest = base.replace("AI media: no", "AI media: no\nHost on screen: no", 1)
    assert checker.name_warnings(guest) == []


def test_d25_pack_check_and_script_check_warn_but_never_block(tmp_path):
    p = tmp_path / "post_1.md"
    p.write_text(runner._fake_pack_post(1, "W x"))
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "pack_check.py"), "--file", str(p), "--niche", "igaming"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "WARN host name" in r.stdout and "PACK CHECK: PASS" in r.stdout
    import script_check
    text = (TEAM / "tests" / "fixtures").glob("*reel*.md")
    f = next(iter(sorted(text)), None)
    if f is not None:
        fails, warns = script_check.check(f.read_text(), "", ".", "igaming")
        assert any("Name keywords" in w for w in warns) or "Harsh" in f.read_text()
    # D-27: the rule names the profile's hosts, never one person (the example account's names live in examples/)
    for doc in ("skills/ig-26-caption-writing.md", "skills/ig-27-seo-optimization.md"):
        text = (TEAM / doc).read_text()
        assert "profile" in text and "host" in text and "Harsh" not in text, doc
    assert "hosts" in (TEAM / "rules" / "PLAYBOOK.md").read_text()
    for d in ("YOUTUBE.md", "LINKEDIN.md"):
        assert "host from the profile" in (REPO / "02_Common_Teams" / "knowledge" / "platforms" / d).read_text()
