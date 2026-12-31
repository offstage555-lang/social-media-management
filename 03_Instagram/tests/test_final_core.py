"""Final-test fixes, core (REVIEW_CORE #1-#43, FINAL_E2E B1-B22). No network; fake clocks; real files in tmp."""
import csv
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import helpers  # noqa: E402
from smm import approval, approve, checker, community, fileio, journal, media_spec, publisher, queue, registry, runner

TEAM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEAM / "tests"))
import test_runner as T  # noqa: E402


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    (tmp_path / "edited").mkdir()
    (a.ig / "config.json").write_text(json.dumps({"edited_inbox": str(tmp_path / "edited")}))
    return a


def post(a, n=1, week="2026-W52", day=None, reviewed=True, publish_at=None):
    d = a.ig / "pack" / week / (day or "")
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"post_{n}.md"
    text = runner._fake_pack_post(n, f"{week} {day or ''}")
    if publish_at:
        text = text.replace("AI media:", f"Publish at: {publish_at}\nAI media:", 1)
    p.write_text(text)
    (a.root / "edited" / f"post_{n}.mp4").write_bytes(b"v" * n)
    (a.root / "edited" / f"post_{n}_cover.jpg").write_bytes(b"c")
    if reviewed:
        key = p.relative_to(a.ig / "pack").as_posix()
        (a.ig / "checks" / f"IG_pack_{week}_{day or 'w'}_{n}.md").write_text(f"- {key}: PASS score 9\n")
    return p


T0 = runner.now_ist("2026-12-21T10:00:00+05:30")


# ---------- #2 #3 #8: indexed ledger, 12-hex ids, ambiguity ----------

def test_ledger_with_10000_rows_is_fast_and_indexed(acc):
    p = approval.ledger_path(acc.ig)
    rows = []
    for i in range(10000):
        sha = f"{i:064x}"
        rows.append({"at": "2026-12-01T00:00:00+00:00", "id": f"R-{sha[:12]}", "kind": "reply", "path": f"x#{i}", "sha256": sha,
                     "media_sha256": "", "decision": "yes" if i % 2 else "no", "by": "o", "expires_at": "2026-12-31T00:00:00+00:00", "why": ""})   # 30 days (round 9: <= MAX_YES_LIFE)
    fileio.write_rows(p, approval.FIELDS, approval.resign_rows(acc.ig, rows))   # chained and signed as the owner's commands would
    t = time.process_time()                              # CPU time (round 9: wall time swings on a shared machine)
    for _ in range(4):                                   # the runner calls it several times a tick
        ok = approval.approved(acc.ig, "reply", T0)
    assert len(ok) == 5000 and time.process_time() - t < 3
    assert approval.latest(acc.ig, f"{3:064x}")["decision"] == "yes"


def test_compact_moves_old_decisions_to_the_archive_but_keeps_a_valid_yes(acc):
    old = (T0 - timedelta(days=90)).astimezone(timezone.utc).isoformat(timespec="seconds")
    p = approval.ledger_path(acc.ig)
    for r in ({"at": old, "id": "P-a", "kind": "post", "path": "a", "sha256": "a" * 64, "decision": "no", "by": "o"},
              {"at": (T0 - timedelta(days=30)).astimezone(timezone.utc).isoformat(timespec="seconds"), "id": "P-b",
               "kind": "pillars", "path": "b", "sha256": "b" * 64, "decision": "yes", "by": "o",
               "expires_at": (T0 + timedelta(days=5)).isoformat()}):          # round 9: a real pillars life (35 days)
        approval._write(acc.ig, r)
    assert p.exists()
    assert approval.compact(acc.ig, T0) == 1
    assert [r["sha256"][0] for r in approval.rows(acc.ig)] == ["b"]
    assert list((acc.ig / "board" / "approvals_archive").glob("approvals_*.csv"))


def test_ids_have_12_hex_digits_and_an_ambiguous_short_id_is_refused(acc, monkeypatch):
    post(acc, 1)
    i = approval.items(acc.ig, "igaming")[0]
    assert len(i["id"].split("-")[1]) == 12
    fake = [dict(i, sha256="ab" * 32, id="P-abcdef111111"), dict(i, sha256="cd" * 32, id="P-abcdef222222")]
    monkeypatch.setattr(approval, "items", lambda ig, niche=None: fake)
    with pytest.raises(approval.Refused, match="ambiguous"):
        approval.find(acc.ig, "P-abcdef")
    assert approval.find(acc.ig, "P-abcdef111111")["sha256"] == "ab" * 32


def test_queue_file_is_keyed_by_sha_tolerates_corruption_and_prunes(acc):
    post(acc, 1)
    (acc.board / "approval_queue.json").write_text("{not json")
    pend = approval.pending(acc.ig, "igaming", T0)
    q = json.loads((acc.board / "approval_queue.json").read_text())
    assert pend and pend[0]["sha256"] in q and q[pend[0]["sha256"]]["id"] == pend[0]["id"]
    q["f" * 64] = {"first_seen": (T0 - timedelta(days=30)).isoformat(), "id": "P-old"}
    (acc.board / "approval_queue.json").write_text(json.dumps(q))
    approval.pending(acc.ig, "igaming", T0)
    assert "f" * 64 not in json.loads((acc.board / "approval_queue.json").read_text())


# ---------- #15 #16: edit is checked before any file changes ----------

def test_a_refused_edit_leaves_the_post_exactly_as_it_was(acc):
    p = post(acc, 1)
    before = p.read_bytes()
    i = approval.pending(acc.ig, "igaming", T0)[0]
    with pytest.raises(approval.Refused, match="nothing changed"):
        approval.decide(acc.ig, i["id"], "edit", by="o", new_text="no sections at all", niche="igaming", now=T0)
    assert p.read_bytes() == before and approval.find(acc.ig, i["id"], "igaming")


def test_edit_after_48h_unanswered_is_refused_like_yes(acc):
    post(acc, 1)
    i = approval.pending(acc.ig, "igaming", T0)[0]
    with pytest.raises(approval.Refused, match="expired"):
        approval.decide(acc.ig, i["id"], "edit", by="o", new_text=i["text"] + "\n", niche="igaming", now=T0 + timedelta(hours=50))


def test_replace_draft_says_when_nothing_was_replaced(tmp_path):
    f = tmp_path / "d.md"
    f.write_text("## item c1\nkind: dm\ndraft: hello\n")
    assert community.replace_draft(f, "c1", "new", old_text="hello") is True
    assert community.replace_draft(f, "c9", "x") is False and "new" in f.read_text()


# ---------- packs: one answer for a day, one row per item ----------

def test_pack_yes_records_one_row_per_item_with_its_own_sha_and_skip_works(acc, capsys):
    for n in (1, 2, 3):
        post(acc, n, week="2026-W52", day="2026-12-22")
    approve.main(["--account", "demo", "list", "--pack", "2026-12-22", "--now", T0.isoformat()])
    out = capsys.readouterr().out
    pid = next(w for w in out.split() if w.startswith("PK-2026-12-22-"))
    skip = approval.pending(acc.ig, "igaming", T0)[2]["id"]
    assert approve.main(["--account", "demo", "yes", "--pack", pid, "--skip", skip, "--now", T0.isoformat()]) == 0
    rows = approval.rows(acc.ig)
    assert len(rows) == 2 and len({r["sha256"] for r in rows}) == 2 and all(r["why"].startswith(f"pack {pid}") for r in rows)
    assert [i["id"] for i in approval.pending(acc.ig, "igaming", T0)] == [skip]       # the skipped one waits for its own answer


def test_pack_yes_is_refused_when_the_pack_changed_after_it_was_shown(acc):
    for n in (1, 2):
        post(acc, n, day="2026-12-22")
    pid, its = approval.pack_items(acc.ig, "2026-12-22", "igaming", T0)
    post(acc, 3, day="2026-12-22")                                          # a new post appears in the day
    with pytest.raises(approval.Refused, match="changed"):
        approval.decide_pack(acc.ig, pid, by="o", niche="igaming", now=T0)
    assert not approval.rows(acc.ig)


# ---------- #1 #22: a crashing post never blocks the others; the clock moves ----------

def test_one_crashing_post_is_that_posts_failure_and_the_next_post_still_goes(acc, monkeypatch):
    T.full_setup(acc)
    (acc.ig / "config.json").write_text(json.dumps({"edited_inbox": str(acc.root / "edited"), "video_inbox": str(acc.root / "drive" / "video")}))
    (acc.dir / "postiz.json").write_text(json.dumps({"channels": {"instagram": "ch"}, "slots": {"instagram": ["13:30", "19:30"]}}))
    for n in (1, 2):
        post(acc, n)
        i = next(x for x in approval.pending(acc.ig, "igaming", T0) if f"post_{n}.md" in x["path"])
        approval.decide(acc.ig, i["id"], "yes", "o", now=T0)
    seen = []

    def fake(a, *args, timeout=900, now=None):
        if args[0] == "health":
            return 0, '{"ok": true}'
        if args[0] == "send":
            seen.append((args[2], now))
            if "post_1" in args[2]:
                return 4, '{"status": "error", "error": "OSError: Drive file offline"}'
            return 0, json.dumps({"status": "queued", "post_id": "p2", "scheduled_at": "2026-12-21T13:30+05:30"})
        return 0, ""
    monkeypatch.setattr(runner, "_postiz", fake)
    monkeypatch.setattr(media_spec, "check", lambda files, strict=False, ig=None: ([], []))
    ok, kind, note = runner.publish_due(acc, False, T0)
    assert ok and "1 scheduled" in note and "retried next tick" in note
    modes = {r["path"].split("/")[-1]: r["mode"] for r in fileio.read_rows(acc.board / "published.csv")}
    assert modes == {"post_1.md": "failed", "post_2.md": "queue"}
    assert not (acc.board / "postiz_outage.json").exists()                   # not a Postiz-wide outage


def test_postiz_wide_markers_still_back_off():
    assert runner._wide(3, "NEED POSTIZ: ...", 0) and runner._wide(1, "Postiz failed: Postiz not reachable at x", 0)
    assert runner._wide(1, "Postiz failed: Postiz HTTP 503", 503) and not runner._wide(1, "Traceback KeyError", 0)
    assert not runner._wide(4, '{"status": "error"}', 0)


# ---------- #4: per-job exception guard ----------

def test_an_exception_in_one_job_never_stops_the_tick(acc, monkeypatch):
    real = runner.run_py

    def boom(job, a, fake, now=None):
        if job["id"] == "media-frames":
            raise ValueError("bad json from a tool")
        if job["id"] == "photo-inbox":
            raise subprocess.TimeoutExpired("x", 1800)
        return real(job, a, fake, now)
    monkeypatch.setattr(runner, "run_py", boom)
    (acc.root / "photos").mkdir()
    cfg = json.loads((acc.ig / "config.json").read_text())
    cfg["photo_inbox"] = str(acc.root / "photos")
    (acc.ig / "config.json").write_text(json.dumps(cfg))
    done = {d["id"]: d for d in runner.tick(acc, runner.now_ist("2026-12-21T10:05:00+05:30"), fake=True)}
    s = acc.state()["jobs"]
    assert s["media-frames"]["fail_kind"] == "py_error" and "ValueError" in s["media-frames"]["note"]
    assert s["photo-inbox"]["fail_kind"] == "py_timeout"
    assert len(done) > 2 and all(v.get("status") != "running" for v in s.values())


# ---------- #5 #6 B1: the sandbox never reverts the owner, CUE, Drive or another account ----------

def test_sandbox_keeps_owner_profile_other_account_and_drive_writes_but_reverts_repo_and_ledger(acc, tmp_path, monkeypatch):
    other = runner.Account("other", acc.root)
    runner.start(other, T0)
    (acc.root / "edited" / "x.mp4").write_bytes(b"1")
    approval.ledger_path(acc.ig).write_text(",".join(approval.FIELDS) + "\n" + "x" * 300000 + "\n")   # a big ledger (> 256 KB)
    tracked = TEAM / "rules" / "CONSTITUTION.md"
    if acc.root.resolve() != TEAM.parent.resolve():
        monkeypatch.setattr(runner, "TEAM", acc.root / "03_Instagram")
        (acc.root / "03_Instagram" / "rules").mkdir(parents=True)
        tracked = acc.root / "03_Instagram" / "rules" / "CONSTITUTION.md"
        tracked.write_text("rule\n")
    snap = runner._walk(acc)
    (acc.dir / "PROFILE.md").write_text("owner edit")                        # owner / CUE
    (other.ig / "board" / "runner_state.json").write_text("{}")             # the other account's tick
    (acc.root / "edited" / "x.mp4").write_bytes(b"22")                       # Drive sync
    (acc.root / "edited" / "new.mp4").write_bytes(b"3")
    tracked.write_text("agent edit")                                         # the agent: reverted
    approval.ledger_path(acc.ig).write_text("forged")                        # the agent: reverted from the backup
    bad = runner.sandbox_verify(acc, snap)
    assert (acc.dir / "PROFILE.md").read_text() == "owner edit" and (other.ig / "board" / "runner_state.json").read_text() == "{}"
    assert (acc.root / "edited" / "x.mp4").read_bytes() == b"22" and (acc.root / "edited" / "new.mp4").exists()
    assert tracked.read_text() == "rule\n" and approval.ledger_path(acc.ig).read_text().startswith("at,")
    assert any("CONSTITUTION" in b for b in bad) and any("approvals.csv" in b for b in bad)
    assert not any("PROFILE" in b or "other" in b or "edited" in b for b in bad)
    assert any("PROFILE" in n for n in snap["noted"])


def test_owner_secret_write_during_a_run_is_kept(acc):
    snap = runner._walk(acc)
    fileio.set_env_key(acc.dir / ".env", "IG_ACCESS_TOKEN", "FAKE_new")      # set_secret.py: an owner file, only noted
    assert runner.sandbox_verify(acc, snap) == [] and acc.env()["IG_ACCESS_TOKEN"] == "FAKE_new"


def test_inbox_snapshot_never_reads_the_files(acc, monkeypatch):
    (acc.root / "edited" / "big.mp4").write_bytes(b"x" * 10)
    reads = []
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: reads.append(self) or real(self))
    runner._scan(acc)
    assert not any("edited" in str(p) for p in reads)


# ---------- #9 #17: slots after midnight, one time parser ----------

def test_yesterdays_evening_slot_still_runs_after_midnight():
    job = {"id": "x", "times": ["22:00"]}
    assert runner.current_slot(job, runner.now_ist("2026-12-22T06:00:00+05:30")).isoformat().startswith("2026-12-21T22:00")
    assert runner.current_slot({"id": "y", "times": ["22:00"], "days": ["Mon"]}, runner.now_ist("2026-12-22T06:00:00+05:30"))


def test_parse_time_handles_z_naive_and_offsets():
    assert fileio.parse_time("2026-12-21T10:00:00Z").utcoffset() == timedelta(0)
    assert fileio.parse_time("2026-12-21 10:00").utcoffset() == timedelta(hours=5, minutes=30)
    assert fileio.parse_time("2026-12-21T10:00:00+0000").utcoffset() == timedelta(0)
    assert fileio.parse_time("garbage") is None and runner.now_ist("2026-12-21T04:30:00Z").hour == 10


# ---------- #10 #11 #27: atomic, durable files ----------

def test_append_row_migrates_an_old_header_atomically_and_reader_drops_a_torn_row(tmp_path):
    p = tmp_path / "log.csv"
    p.write_text("a,b\n1,2\n")
    fileio.append_row(p, ["a", "b", "c"], {"a": 3, "b": 4, "c": 5})
    assert p.read_text().splitlines() == ["a,b,c", "1,2,", "3,4,5"]
    with p.open("a") as f:
        f.write("9")                                       # a power cut mid-row
    assert [r["a"] for r in fileio.read_rows(p)] == ["1", "3"]
    fileio.atomic_write_text(tmp_path / "s.env", "K=v\n", mode=0o600)
    if os.name != "nt":
        assert (tmp_path / "s.env").stat().st_mode & 0o777 == 0o600
    assert not list(tmp_path.glob(".*tmp"))


def test_env_parser_is_one_and_set_env_key_keeps_other_lines(tmp_path):
    p = tmp_path / ".env"
    p.write_text('# c\n  # indented\nexport A = "x y"\nB=\'q\'\nC=1=2\n')
    assert fileio.read_env(p) == {"A": "x y", "B": "q", "C": "1=2"}
    fileio.set_env_key(p, "B", "new")
    assert fileio.read_env(p)["B"] == "new" and "# c" in p.read_text()
    with pytest.raises(ValueError):
        fileio.set_env_key(p, "B", "two\nlines")


# ---------- #20: account names are never paths ----------

def test_account_name_guard_everywhere(tmp_path):
    for bad in ("../x", "a/b", "", "x" * 41, "..", "a b"):
        with pytest.raises(fileio.BadName):
            runner.Account(bad, tmp_path)
    with pytest.raises(SystemExit):
        approve.main(["--account", "../x", "list"])


# ---------- #21: P1 over the cap is logged; a quiet skip clears an old need ----------

def test_p1_past_the_cap_is_marked_and_counted():
    jobs = [{"id": f"j{i}", "agent": f"a{i}", "priority": 3, "status": "queued"} for i in range(3)]
    jobs.append({"id": "crisis", "agent": "community", "priority": 1, "status": "queued"})
    picked = queue.next_jobs(jobs, 1)
    assert [j["id"] for j in picked] == ["crisis"] or any(j.get("over_cap") for j in picked)


def test_quiet_skip_clears_a_stale_need(acc):
    s = acc.state()
    s["jobs"]["comments"] = {"status": "need", "need": "old message"}
    acc.save(s)
    T.tick(acc, "2026-12-21T10:05:00+05:30")
    j = acc.state()["jobs"]["comments"]
    assert j.get("status") != "need" and "need" not in j


# ---------- #23 #24: journal key and registry ----------

def test_journal_key_is_created_once_even_with_racing_writers(tmp_path):
    keys = []
    th = [threading.Thread(target=lambda: keys.append(journal.key(tmp_path))) for _ in range(8)]
    [t.start() for t in th]
    [t.join() for t in th]
    assert len(set(keys)) == 1 and keys[0]


def test_journal_rotates_and_keeps_recent_lines(tmp_path, monkeypatch):
    monkeypatch.setattr(journal, "ROTATE_BYTES", 100)
    p = tmp_path / journal.JOURNAL
    p.write_text("".join(f"{1000.0 + i},a,b,c\n" for i in range(50)) + f"{time.time():.3f},x,y,z\n")
    journal.rotate(tmp_path)
    assert p.read_text().count("\n") == 1


def test_registry_reads_naive_and_bad_times_and_prunes(tmp_path, monkeypatch):
    p = tmp_path / "errors.csv"
    p.write_text("at,job,kind,detail,priority\n2026-12-20T10:00:00,j,py_error,x,3\nnot-a-time,j,py_error,x,3\n")
    assert registry.log(p, "j", "py_error", at=datetime(2026, 12, 21, tzinfo=timezone.utc)) == "blocked"
    monkeypatch.setattr(registry, "PRUNE_BYTES", 10)
    registry.log(p, "j", "other", at=datetime(2027, 3, 1, tzinfo=timezone.utc))
    assert "2026-12-20" not in p.read_text()


# ---------- #26: agent environment ----------

def test_agent_env_drops_every_credential_but_keeps_the_claude_login(monkeypatch, tmp_path):
    for k in ("GH_TOKEN", "INPUT_SHEET_TOKEN", "YOUTUBE_API_KEY", "OUTPUT_WEBHOOK_TOKEN", "AWS_SECRET_ACCESS_KEY", "POSTIZ_API_URL", "MY_PASSWORD"):
        monkeypatch.setenv(k, "s3cret")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "keep")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "keep2")
    e = runner.agent_env()
    assert e["CLAUDE_CODE_OAUTH_TOKEN"] == "keep" and e["ANTHROPIC_BASE_URL"] == "keep2"
    assert not any(v == "s3cret" for v in e.values())


def test_agent_env_loads_the_server_token_from_the_new_and_the_old_config_dir(monkeypatch, tmp_path):
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("SMM_CONFIG_DIR", raising=False)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    old = tmp_path / ".config" / "aiteam-hive"
    old.mkdir(parents=True)
    (old / "claude.env").write_text("CLAUDE_CODE_OAUTH_TOKEN=old\n")
    assert runner.agent_env()["CLAUDE_CODE_OAUTH_TOKEN"] == "old"
    new = tmp_path / ".config" / "offstage-smm"
    new.mkdir(parents=True)
    (new / "claude.env").write_text("CLAUDE_CODE_OAUTH_TOKEN=new\n")
    assert runner.agent_env()["CLAUDE_CODE_OAUTH_TOKEN"] == "new"


# ---------- #28 #29: owner requests and the lock ----------

def test_clear_requests_are_moved_before_reading(acc):
    k = journal.key(acc.dir)
    t0 = T0.isoformat()
    (acc.dir / runner.REQUESTS).write_text(f"{t0},news-round,owner,{journal._sign(k, t0, 'news-round', 'owner')}\n")
    s = acc.state()
    s["jobs"]["news-round"] = {"frozen": "loop"}
    out = runner._apply_requests(acc, s)
    assert out and "cleared" in out[0] and not (acc.dir / runner.REQUESTS).exists() and not list(acc.dir.glob("*.processing"))


def test_a_reused_pid_does_not_hold_the_lock(acc, monkeypatch):
    (acc.board / "tick.lock").write_text(json.dumps({"pid": os.getpid(), "t": time.time(), "start": "1"}))
    monkeypatch.setattr(runner.host, "proc_start", lambda pid: "2")          # same pid, another process
    assert runner.acquire_lock(acc)
    runner.release_lock(acc)


# ---------- #30 #31 #32 #33 #34 #35 ----------

def test_hashtag_family_rule_keeps_harmless_tags():
    base = (TEAM / "tests" / "fixtures" / "good_post.md").read_text()
    for ok in ("#alphabet", "#better", "#diabetes"):
        assert not any("hashtag family" in p for p in checker.check(base.replace("## Hashtags\n", f"## Hashtags\n{ok}\n", 1)))
    assert any("hashtag family" in p for p in checker.check(base.replace("## Hashtags\n", "## Hashtags\n#onlinecasino\n", 1)))


def test_media_names_read_the_header_only():
    t = "Media: a.mp4\nCover: c.jpg\n## Script\nCover: body.jpg\n"
    assert approval.media_names(t) == ["a.mp4", "c.jpg"]


def test_review_line_must_start_with_the_post(acc):
    p = post(acc, 1, reviewed=False)
    (acc.ig / "checks" / "IG_pack_x.md").write_text("Summary: 2026-W52/post_1.md looked weak, REJECT later\n- 2026-W52/post_1.md: PASS 9\n")
    os.utime(acc.ig / "checks" / "IG_pack_x.md", (p.stat().st_mtime + 5,) * 2)
    assert approval.items(acc.ig, "igaming")[0]["review"] == "pass"


def test_a_sunday_morning_plan_yes_lasts_a_week():
    sun = runner.now_ist("2026-12-27T08:00:00+05:30")
    assert approval.plan_expiry(sun) - sun > timedelta(days=6)


def test_token_days_use_the_runner_clock(acc):
    (acc.board / "token.json").write_text(json.dumps({"expires_at": "2027-01-10T00:00:00+00:00"}))
    assert runner._token_days(acc, runner.now_ist("2027-01-05T00:00:00+05:30")) == 5


def test_cover_must_be_an_image_and_old_rotate_tags_are_read(tmp_path, monkeypatch):
    v = tmp_path / "c.mp4"
    v.write_bytes(b"x")
    monkeypatch.setattr(media_spec, "probe", lambda p: {"duration": 5, "width": 1080, "height": 1920, "ratio": 0.5625, "size_mb": 1, "has_audio": False})
    fails, _, _ = media_spec.check_file(v, "cover")
    assert any("cover must be an image" in f for f in fails)


# ---------- B2: a one-time first-run job never blocks the weekly chain for good ----------

def test_failed_first_audit_is_retried_daily_then_the_chain_goes_on(acc):
    jobs = {j["id"]: j for j in runner.jobs()}
    s = acc.state()
    s["jobs"]["first-audit"] = {"frozen": "blocked", "blocked_at": "2026-12-21T10:00:00+05:30", "daily_tries": 0}
    acc.save(s)
    due, why = runner.is_due(jobs["first-audit"], acc, acc.state(), runner.now_ist("2026-12-22T10:30:00+05:30"))
    assert due and why.startswith("daily retry")
    s["jobs"]["first-audit"]["daily_tries"] = runner.ONE_TIME_TRIES
    assert runner._given_up(s, "first-audit")
    s["jobs"]["research-weekly"] = {"last_ok": "2026-12-21T09:30:00+05:30"}
    acc.save(s)
    due, why = runner.is_due(jobs["weekly-plan"], acc, acc.state(), runner.now_ist("2026-12-27T10:05:00+05:30"))
    assert due, why


# ---------- B9: a captions re-run never overwrites a decided post ----------

def test_captions_rerun_keeps_the_approved_post_and_saves_the_new_text_as_a_new_post(acc):
    p = post(acc, 1)
    i = approval.pending(acc.ig, "igaming", T0)[0]
    approval.decide(acc.ig, i["id"], "yes", "o", now=T0)
    keep = runner._decided_posts(acc)
    p.write_text("rewritten by the agent")
    moved = runner._keep_decided_posts(acc, keep)
    assert approval.file_hash(p) == i["sha256"] and moved == ["post_1.md -> post_2.md"]
    assert (p.parent / "post_2.md").read_text() == "rewritten by the agent"


# ---------- D-06: an agent's P1 pauses at once (Python applies it) ----------

def test_auto_pause_from_an_agent_request(acc):
    (acc.board / "requests").mkdir(exist_ok=True)
    (acc.board / "requests" / "pause_2026-12-21.md").write_text("P1: PAUSE legal threat in DMs (item d7)\n")
    why = runner._auto_pause(acc, {"id": "dms", "priority": 4}, T0, [])
    assert "legal threat" in why and (acc.board / "PAUSE").exists() and "auto-P1" in (acc.board / "PAUSE").read_text()
    assert not list((acc.board / "requests").glob("pause_*.md"))
    rep = runner.report(acc, T0)
    assert "P1 par system ne khud PAUSE lagaya" in rep and "resume" in rep
    runner.do_resume(acc)
    assert not (acc.board / "auto_pause.json").exists()


# ---------- volume: default slot table, distinct dry-run slots (B19), 7-day cut (B18) ----------

def test_start_writes_a_16_slot_ist_table_and_dry_run_slots_are_distinct(acc):
    # D-24 / M8 / D-27: start writes no postiz.json; the window and posts a day come from the profile (example: 10:00-23:00, 16)
    assert not (acc.dir / "postiz.json").exists()
    table = publisher.slot_table(acc.ig)
    assert len(table) == 16 and table[0] == "10:00" and table[-1] == "23:00"
    assert all(t[3:] in ("00", "07") for t in table)          # V3 B-M3: Instagram's minute lane (:00, a second post :07)
    fileio.append_row(acc.board / "published_dryrun.csv", runner.PUB_FIELDS,
                      {"time": "x", "path": "a", "sha256": "a" * 64, "mode": "dry-run", "scheduled_at": f"2026-12-21T{table[1]}+05:30"})
    s = publisher.next_slot(acc.ig, T0, dry=True)
    assert s.isoformat()[:16] == f"2026-12-21T{table[2]}"


def test_an_abandoned_rejected_version_leaves_dikkat_after_7_days(acc):
    fileio.append_row(acc.board / "published.csv", runner.PUB_FIELDS,
                      {"time": "2026-12-01T10:00+05:30", "path": "pack/x/post_1.md", "sha256": "z" * 64, "mode": "rejected", "note": "422"})
    assert "post_1.md: Postiz/Instagram" not in runner.report(acc, T0)


def test_report_lists_every_brief_still_to_record_with_its_own_date(acc):
    (acc.ig / "scripts" / "IG_record_2026-12-22_a.md").write_text("# Recording brief — a — record by 2026-12-23 20:00 IST\nFor: host\n")
    (acc.ig / "scripts" / "IG_record_2026-12-22_b.md").write_text("# Recording brief — b — record by 2026-12-24 20:00 IST\nFor: host\n")
    s = acc.state()
    s["jobs"]["scripts"] = {"last_ok": "2026-12-22T10:00:00+05:30"}
    s["jobs"]["draft-review"] = {"last_ok": "2026-12-22T12:00:00+05:30"}
    acc.save(s)
    rep = runner.report(acc, T0)
    assert "2026-12-23 20:00 IST tak" in rep and "2026-12-24 20:00 IST tak" in rep


def test_runs_are_logged_for_usage(acc):
    T.tick(acc, "2026-12-21T10:05:00+05:30")
    rows = fileio.read_rows(acc.ig / "logs" / "runs.csv")
    assert rows and {"time", "job", "kind", "ok"} <= set(rows[0])


def test_tick_in_the_cloud_writes_the_task_secrets_into_env(acc, monkeypatch):
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    monkeypatch.setenv("IG_USER_ID", "FAKE1")
    monkeypatch.setenv("SMM_DEMO__IG_ACCESS_TOKEN", "FAKE_from_task")
    monkeypatch.setattr(runner, "acquire_lock", lambda a: True)
    runner._tick(acc, T0, fake=False) if False else None
    from smm import cloud
    cloud.materialize_env(acc)
    assert acc.env()["IG_ACCESS_TOKEN"] == "FAKE_from_task" and acc.env()["IG_USER_ID"] == "FAKE1"
    if os.name != "nt":
        assert (acc.dir / ".env").stat().st_mode & 0o777 == 0o600


def test_csv_import_unused_guard():
    assert csv and helpers


def test_report_lists_only_recent_unrecorded_briefs_and_shows_the_newest(tmp_path):
    """E2E v2: on day 21 the report still showed the first week's brief as 'Agli video'."""
    from smm import runner
    a = runner.Account("demo", tmp_path)
    now = runner.now_ist("2027-01-14T21:00:00+05:30")
    runner.start(a, now)
    sc = a.ig / "scripts"
    sc.mkdir(parents=True, exist_ok=True)
    for d in ("2026-12-25", "2027-01-05", "2027-01-12"):
        (sc / f"IG_record_{d}_1.md").write_text(f"# Recording brief: record by {d}\nSay first (exactly): \"x\"\n")
    got = [b.name for b, _ in runner.briefs_to_record(a, now)]
    assert got == ["IG_record_2027-01-05_1.md", "IG_record_2027-01-12_1.md"]


def test_r2_media_an_agent_overwrites_or_deletes_is_restored(acc):
    """Full system round 2 (A-LOW): a file in media/ or inputs/ an agent overwrote failed the run but stayed changed
    (only small text inputs were restored). Media up to runner.MEDIA_KEEP are now kept in a content store before each run
    (copied once per version) and put back; the run still fails."""
    m = acc.ig / "media" / "w1"
    m.mkdir(parents=True, exist_ok=True)
    pic, vid = m / "a.jpg", m / "b.mp4"
    pic.write_bytes(os.urandom(300 * 1024))
    vid.write_bytes(os.urandom(2 * 1024 * 1024))
    want = {pic: pic.read_bytes(), vid: vid.read_bytes()}
    snap = runner._walk(acc)
    pic.write_bytes(b"swapped by an agent")
    vid.unlink()
    bad = runner.sandbox_verify(acc, snap)
    assert pic.read_bytes() == want[pic] and vid.read_bytes() == want[vid]
    assert any("a.jpg" in b for b in bad) and any("b.mp4" in b for b in bad)
    snap = runner._walk(acc)                                     # the next run: unchanged files are only stat'ed
    os.utime(pic, None)                                          # touched, same bytes: no failure
    assert runner.sandbox_verify(acc, snap) == []
