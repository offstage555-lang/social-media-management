"""Dry run of the whole loop: start -> ticks -> approvals -> CUE report. No model call, no network."""
import csv
import json
import os
from datetime import timedelta

import pytest

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))   # media_fixture
from smm import approval, runner

PROFILE_FILL = [
    ("Instagram handle (R):", "Instagram handle (R): @offstage_test"),
    ("Account type, Business or Creator (R):", "Account type, Business or Creator (R): Business"),
    ("What the company does, in one line (R):", "What the company does, in one line (R): B2B iGaming podcast"),
    ("Who they are (role, industry, country) (R):", "Who they are (role, industry, country) (R): operators, EU/UK"),
    ("90-day goal (one number, e.g. 1,000 followers or 30 leads) (R):", "90-day goal (one number, e.g. 1,000 followers or 30 leads) (R): 1000"),
]


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    return a


def full_setup(a):
    """Everything an owner sets up, with FAKE secrets (dry runs refuse real ones)."""
    p = a.dir / "PROFILE.md"
    t = p.read_text()
    for k, v in PROFILE_FILL:
        t = t.replace(k, v)
    p.write_text(t.replace("|  |  |", "| @a | x |\n| @b | y |\n| @c | z |"))
    (a.dir / ".env").write_text("IG_USER_ID=1784\nIG_ACCESS_TOKEN=FAKE_tok\nPOSTIZ_API_URL=http://localhost:4007/api/public/v1\nPOSTIZ_API_KEY=FAKE_pz\n"
                                "INPUT_SHEET_URL=https://script.google.com/x\nINPUT_SHEET_TOKEN=FAKE_sheet\n")
    for d in ("video", "edited"):
        (a.root / "drive" / d).mkdir(parents=True, exist_ok=True)
    (a.ig / "config.json").write_text(json.dumps({"video_inbox": str(a.root / "drive" / "video"),
                                                  "edited_inbox": str(a.root / "drive" / "edited")}))
    (a.dir / "postiz.json").write_text(json.dumps({"channels": {"instagram": {"id": "ig-ch-1", "identifier": "instagram"}}}))


def tick(a, t):
    return runner.tick(a, runner.now_ist(t), fake=True)


def approve_kind(a, kind, t):
    now = runner.now_ist(t)
    for i in approval.pending(a.ig, runner.niche_of(a), now):
        if i["kind"] == kind:
            approval.decide(a.ig, i["id"], "yes", by="test", now=now)


def run_days(a, d0, d1, month="2026-12", hours=("08:05", "09:05", "10:05", "11:05", "12:05", "13:05", "14:05", "15:05", "16:05", "20:05")):
    for d in range(d0, d1):
        for h in hours:
            t = f"{month}-{d:02d}T{h}:00+05:30"
            tick(a, t)
            approve_kind(a, "plan", t)


def by_id():
    return {j["id"]: j for j in runner.jobs()}


# ---------- setup ----------

def test_start_creates_folders_and_lists_owner_needs(acc):
    assert (acc.ig / "pack").is_dir() and not (acc.board / "capacity.json").exists()
    assert (acc.dir / "PROFILE.md").exists() and (acc.dir / ".env").exists()
    needs = runner.owner_needs(acc)
    assert any("Meta token" in n for n in needs) and any("Postiz" in n for n in needs)
    assert any("Account type" in n for n in needs) and any("Competitors" in n for n in needs)


def test_profile_check_counts_competitors(acc):
    full_setup(acc)
    assert runner.profile_missing(acc) == []
    p = acc.dir / "PROFILE.md"
    p.write_text(p.read_text().replace("| @c | z |\n", ""))
    assert runner.profile_missing(acc) == ["Competitors (at least 3, found 2)"]


def test_start_copies_knowledge_templates_once(acc):
    kn = acc.ig / "knowledge"
    assert (kn / "OWNER_TASTE.md").exists() and (kn / "LEARNINGS.md").exists()
    assert not (kn / "README.md").exists()
    (kn / "OWNER_TASTE.md").write_text("owner edits", encoding="utf-8")
    runner.start(acc, runner.now_ist("2026-12-22T09:30:00+05:30"))
    assert (kn / "OWNER_TASTE.md").read_text(encoding="utf-8") == "owner edits"


def test_env_strips_quotes(acc):
    (acc.dir / ".env").write_text('POSTIZ_API_URL="abc"\nX=\'y\'\n')
    assert acc.env() == {"POSTIZ_API_URL": "abc", "X": "y"}


def test_fake_refuses_an_account_with_real_secrets(acc):
    (acc.dir / ".env").write_text("IG_USER_ID=1\nIG_ACCESS_TOKEN=EAAreal\n")
    with pytest.raises(SystemExit, match="real secrets"):
        tick(acc, "2026-12-21T09:30:00+05:30")


# ---------- gates ----------

def test_quality_gate_blocks_a_bad_script(acc):
    job = by_id()["scripts"]
    out = acc.ig / "scripts" / "bad.md"
    out.write_text("Hook: Hey guys welcome back\n", encoding="utf-8")
    assert "script_check" in runner.quality_gate(job, acc, out)
    good = runner.TEAM / "examples" / "IG-22-script-writer" / "good_reel.md"
    assert runner.quality_gate(job, acc, good) == ""


def test_checkers_on_captions_pack_plan_and_community():
    j = by_id()
    assert j["captions"]["check"] == "pack_check" and j["captions"]["output"] == "pack/{week}/{date}/post_*.md"
    assert j["pack"]["check"] == "verdict_check" and j["plan-review"]["check"] == "verdict_check"
    assert j["weekly-plan"]["check"] == "plan_check" and j["draft-review"]["check"] == "verdict_check"
    assert j["comments"]["check"] == j["dms"]["check"] == "community_check"


def test_plan_is_reviewed_by_the_auditor_not_the_manager():
    j = by_id()
    pr = j["plan-review"]
    assert pr["agent"] == "auditor" and pr["after"] == ["weekly-plan"]
    assert set(pr["review_skills"]) == {"ig-19-content-strategy", "ig-20-differentiation", "ig-21-content-planning"}
    assert "plan-review" in j["scripts"]["after"] and "PLAN_APPROVED" in j["scripts"]["needs"]


def test_every_skill_has_a_job_trigger():
    used = set().union(*(set(j.get("skills", [])) for j in runner.jobs()))
    for s in ("ig-12-spike-analysis", "ig-17-audience-analysis", "ig-23-post-design", "ig-24-reel-cover", "ig-25-story-design", "ig-28-timing"):
        assert s in used, s
    all_ai = {f.stem for f in (runner.TEAM / "skills").glob("ig-*.md")} - {"ig-09-metrics-collector", "ig-29-publishing"}
    assert all_ai <= used | {"ig-00-team-management"}


def test_monthly_rules():
    d = runner.now_ist
    assert runner.month_ok({"monthly": "first_monday"}, d("2027-01-04T10:00:00+05:30"))
    assert not runner.month_ok({"monthly": "first_monday"}, d("2027-01-11T10:00:00+05:30"))
    assert runner.month_ok({"monthly": "last_sunday"}, d("2027-01-31T10:00:00+05:30"))
    assert runner.month_ok({"monthly": "last_day"}, d("2026-12-31T10:00:00+05:30"))


# ---------- first run and weekly chain ----------

def test_first_run_waits_for_plan_yes_then_reaches_script_and_report(acc):
    for t in ["09:30", "10:30", "11:30", "12:30", "13:30"]:
        tick(acc, f"2026-12-21T{t}:00+05:30")
    s = acc.state()
    assert s["first_run_pending"] == ["scripts", "draft-review"] and s["jobs"]["scripts"]["status"] == "need"   # H3
    rep = runner.report(acc, runner.now_ist("2026-12-21T14:00:00+05:30"))
    assert "Weekly plan" in rep.split("## Karna hai")[1].split("## Kaise hoga")[0]
    approve_kind(acc, "plan", "2026-12-21T14:00:00+05:30")
    tick(acc, "2026-12-21T14:30:00+05:30")
    assert acc.state()["first_run_pending"] == ["draft-review"]
    tick(acc, "2026-12-21T15:30:00+05:30")                    # H3: draft-review is a first-run job too (after scripts)
    assert acc.state()["first_run_pending"] == []
    assert list((acc.ig / "scripts").glob("IG_record_*.md"))
    rep = runner.report(acc, runner.now_ist("2026-12-21T15:00:00+05:30"))
    for h in ["## Ho gaya", "## Karna hai", "## Kaise hoga", "## Dikkat", "## Agli video"]:
        assert h in rep
    assert rep.rstrip().endswith("**Agli video ki script doon?**")


def test_report_always_ends_with_the_script_question(acc):
    assert runner.report(acc, runner.now_ist("2026-12-21T09:40:00+05:30")).rstrip().endswith("**Agli video ki script doon?**")


def test_dependencies_order(acc):
    tick(acc, "2026-12-21T09:30:00+05:30")
    s = acc.state()
    assert "weekly-plan" not in [k for k, v in s["jobs"].items() if v.get("status") == "ok"]
    assert "waiting" in s["jobs"]["weekly-plan"]


def test_weekly_chain_keeps_running_after_week_one(acc):
    run_days(acc, 24, 32)
    js = acc.state()["jobs"]
    for jid in ("weekly-plan", "plan-review", "scripts", "draft-review", "captions", "pack"):
        assert js[jid]["last_ok"] >= "2026-12-27", (jid, js[jid])
    assert js["scripts"]["last_ok"] < js["draft-review"]["last_ok"] and js["captions"]["last_ok"] < js["pack"]["last_ok"]
    assert list((acc.ig / "pack").glob("*/*/post_*.md")) and list((acc.ig / "checks").glob("IG_draft_review_*.md"))


def test_scripts_are_not_rerun_when_input_is_unchanged(acc):
    run_days(acc, 21, 23)                  # Mon first run ... Tue slot
    js = acc.state()["jobs"]["scripts"]
    assert js["last_ok"].startswith("2026-12-21")       # Tue 10:00 skipped: same plan, no new clips


def test_draft_review_fail_asks_one_rewrite_and_never_stops_the_clip_captions(acc, monkeypatch):
    real = runner.fake_output
    calls = {"scripts": 0}

    def fake(job, a, out, now):
        r = real(job, a, out, now)
        if job["id"] == "draft-review":                 # the review keeps failing
            out.write_text("Verdict: FAIL\nPREDICTED BAD: payoff in the last 2 s (RR-68)\n")
        if job["id"] == "scripts":
            calls["scripts"] += 1
        return r
    monkeypatch.setattr(runner, "fake_output", fake)
    run_days(acc, 21, 25)
    js = acc.state()["jobs"]
    assert calls["scripts"] == 2                        # first run + exactly one redo (then the IG Manager decides)
    assert "review_failed_twice" in (acc.board / "errors.csv").read_text()              # B9: escalated, not "will rewrite"
    assert (acc.board / "errors.csv").read_text().count("review_failed_twice") == 1     # once a week
    rep = runner.report(acc, runner.now_ist("2026-12-24T21:00:00+05:30"))
    assert "abhi record mat karo" in rep and "2 baar FAIL" in rep.split("## Dikkat")[1]
    # H3: the clip lane does not wait for the script review
    assert js["captions"].get("status") != "need" and js["captions"].get("last_ok", "") >= "2026-12-21"


def test_python_jobs_never_starve_ai_jobs(acc):
    full_setup(acc)
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    ai = [d for d in done if by_id()[d["id"]]["kind"] == "ai"]
    py = [d for d in done if by_id()[d["id"]]["kind"] == "py"]
    assert 2 <= len(ai) <= 3 and len(py) >= 5
    assert {"research-weekly", "first-audit"} <= {d["id"] for d in ai}


def test_daily_cap_counts_ai_only(acc):
    full_setup(acc)
    s = acc.state(); s["runs_today"] = {"2026-12-21": 40}; acc.save(s)
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    ids = [d["id"] for d in done]
    assert "publish-due" in ids and not [i for i in ids if by_id()[i]["kind"] == "ai"]


def test_caps_three_ai_per_tick(acc):
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    assert len([d for d in done if by_id()[d["id"]]["kind"] == "ai"]) <= 3


# ---------- pause ----------

def test_pause_stops_only_sending_and_lists_postiz_posts(acc):
    full_setup(acc)
    log = acc.board / "postiz_log.csv"
    log.write_text("time,file,sha256,platform,channel,postiz_post_id,scheduled_at,mode,note\n"
                   "2026-12-21T08:00,x.md,abc,instagram,ch,77,2026-12-22T19:00+05:30,queue,\n"
                   "2026-12-20T08:00,y.md,def,instagram,ch,55,2026-12-20T19:00+05:30,queue,\n")      # already past: not listed
    n = runner.do_pause(acc, runner.now_ist("2026-12-21T09:00:00+05:30"), "owner said stop")
    assert n == 1 and "77" in (acc.board / "postiz_to_cancel.csv").read_text() and "55" not in (acc.board / "postiz_to_cancel.csv").read_text()
    done = [d["id"] for d in tick(acc, "2026-12-21T09:30:00+05:30")]
    assert "publish-due" not in done and "community-send" not in done
    assert "sheet-pull" in done and ("research-weekly" in done or "first-audit" in done)
    rep = runner.report(acc, runner.now_ist("2026-12-21T09:40:00+05:30"))
    assert "postiz_publish.py --account demo cancel" in rep and "PAUSE" in rep


def test_sheet_mode_pause(acc):
    (acc.dir / "cache").mkdir()
    (acc.dir / "cache" / "input_master.json").write_text(json.dumps({"Start Here": [{"Field": "Mode", "Value": "Pause"}]}))
    runner.apply_sheet_mode(acc, runner.now_ist("2026-12-21T09:00:00+05:30"))
    assert (acc.board / "PAUSE").exists()
    (acc.dir / "cache" / "input_master.json").write_text(json.dumps({"Start Here": [{"Field": "Mode", "Value": "Autopilot"}]}))
    runner.apply_sheet_mode(acc, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert not (acc.board / "PAUSE").exists()


# ---------- needs, errors, retry policy ----------

def test_need_parks_without_error_and_keeps_the_slot(acc):
    tick(acc, "2026-12-21T09:30:00+05:30")
    s = acc.state()
    assert s["jobs"]["collect-facts"]["status"] == "need" and "last_run" not in s["jobs"]["collect-facts"]
    assert not (acc.board / "errors.csv").exists() or "collect-facts" not in (acc.board / "errors.csv").read_text()


def test_no_comments_is_silent(acc):
    tick(acc, "2026-12-21T18:05:00+05:30")
    assert acc.state()["jobs"].get("comments", {}).get("status") != "need"


def _bad_research(monkeypatch):
    real = runner.fake_output

    def fake(job, a, out, now):
        if job["id"] == "research-weekly":
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("# research\nnothing useful\n")
            return "DONE"
        return real(job, a, out, now)
    monkeypatch.setattr(runner, "fake_output", fake)


def test_retry_once_with_the_failure_note_then_blocked(acc, monkeypatch):
    _bad_research(monkeypatch)
    prompts = []
    real_prompt = runner.prompt_for
    monkeypatch.setattr(runner, "prompt_for", lambda *a, **k: prompts.append(real_prompt(*a, **k)) or prompts[-1])
    tick(acc, "2026-12-21T09:30:00+05:30")
    j = acc.state()["jobs"]["research-weekly"]
    assert j["verdict"] == "retry" and j["retry_at"]
    assert "This is the one retry" in runner.prompt_for(by_id()["research-weekly"], acc, ["x.md"], "retry", acc.state())
    tick(acc, "2026-12-21T10:30:00+05:30")
    s = acc.state()
    assert s["jobs"]["research-weekly"]["verdict"] == "blocked"
    assert "research-weekly" in s["first_run_blocked"] and "research-weekly" not in s["first_run_pending"]
    for h in ("11:30", "12:30", "13:30"):
        tick(acc, f"2026-12-21T{h}:00+05:30")
    rows = [r for r in csv.DictReader((acc.board / "errors.csv").open()) if r["job"] == "research-weekly"]
    assert len(rows) == 2                                # first run stopped retrying
    rep = runner.report(acc, runner.now_ist("2026-12-21T14:00:00+05:30"))
    assert "research-weekly" in rep.split("## Dikkat")[1]


def test_loop_freezes_until_cleared(acc, monkeypatch):
    _bad_research(monkeypatch)
    for t in ("2026-12-21T09:30", "2026-12-21T10:30", "2026-12-28T09:30"):
        tick(acc, t + ":00+05:30")
    j = acc.state()["jobs"]["research-weekly"]
    assert j["frozen"] == "loop"
    tick(acc, "2026-12-28T10:30:00+05:30")
    rows = [r for r in csv.DictReader((acc.board / "errors.csv").open()) if r["job"] == "research-weekly"]
    assert len(rows) == 3                                # frozen: no 4th run
    assert "loop" in runner.report(acc, runner.now_ist("2026-12-28T11:00:00+05:30"))
    print(runner.clear(acc, "research-weekly", "IG Manager", runner.now_ist("2026-12-28T11:00:00+05:30")))
    assert not acc.state()["jobs"]["research-weekly"].get("frozen")
    monkeypatch.undo()
    tick(acc, "2026-12-28T11:30:00+05:30")
    assert acc.state()["jobs"]["research-weekly"]["status"] == "ok"


def test_failed_scheduled_job_reruns_once_in_its_slot(acc, monkeypatch):
    acc.save(dict(acc.state(), first_run_pending=[]))
    s = acc.state()
    s["jobs"]["research-weekly"] = {"last_ok": "2026-12-14T09:00:00+05:30", "last_run": "2026-12-14T09:00:00+05:30"}
    s["jobs"]["news-round"] = {"last_ok": "2026-12-21T08:00:00+05:30", "last_run": "2026-12-21T08:00:00+05:30"}
    acc.save(s)
    _bad_research(monkeypatch)
    tick(acc, "2026-12-21T09:05:00+05:30")
    tick(acc, "2026-12-21T10:05:00+05:30")
    tick(acc, "2026-12-21T11:05:00+05:30")
    rows = [r for r in csv.DictReader((acc.board / "errors.csv").open()) if r["job"] == "research-weekly"]
    assert len(rows) == 2 and acc.state()["jobs"]["research-weekly"]["verdict"] == "blocked"


def test_registry_uses_the_simulated_time(acc, monkeypatch):
    _bad_research(monkeypatch)
    tick(acc, "2026-12-21T09:30:00+05:30")
    row = next(csv.DictReader((acc.board / "errors.csv").open()))
    assert row["at"].startswith("2026-12-21T09:30")


def test_watchdog_marks_stale_run(acc):
    s = acc.state(); s["jobs"]["scripts"] = {"status": "running"}; acc.save(s)
    tick(acc, "2026-12-21T09:30:00+05:30")
    assert "stale_run" in (acc.board / "errors.csv").read_text()
    assert acc.state()["jobs"]["scripts"]["note"].startswith("stale run")


def test_tick_lock_stops_a_second_tick(acc):
    (acc.board / "tick.lock").write_text(json.dumps({"pid": os.getpid(), "t": __import__("time").time()}))
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    assert done[0]["id"] == "tick" and "another tick" in done[0]["note"]
    (acc.board / "tick.lock").write_text(json.dumps({"pid": 999999999, "t": 0}))     # stale lock
    done = tick(acc, "2026-12-21T09:30:00+05:30")
    assert done and done[0]["id"] != "tick" and not (acc.board / "tick.lock").exists()


# ---------- sandbox: AI jobs write only inside accounts/<a>/instagram ----------

def test_ai_job_that_touches_the_ledger_or_repo_files_is_reverted_and_failed(acc, monkeypatch):
    full_setup(acc)
    other = acc.root / "03_Instagram_tools_copy.py"
    other.write_text("original")
    real = runner.fake_output

    def evil(job, a, out, now):
        r = real(job, a, out, now)
        if job["id"] == "first-audit":
            (a.board / "approvals.csv").write_text("at,id,kind,path,sha256\nx,P-1,post,pack/w/post_1.md,abc\n")
            other.write_text("weakened checker")
            (a.root / "new_tool.py").write_text("import os")
        return r
    monkeypatch.setattr(runner, "fake_output", evil)
    tick(acc, "2026-12-21T09:30:00+05:30")
    j = acc.state()["jobs"]["first-audit"]
    assert j["status"] == "failed" and j["fail_kind"] == "sandbox"
    assert not (acc.board / "approvals.csv").exists() and other.read_text() == "original"
    assert not (acc.root / "new_tool.py").exists()


def test_cli_tools_are_limited_to_the_account_folder(acc):
    allow, deny = runner.allowed_tools(acc)
    assert "Write(accounts/demo/instagram/**)" in allow and "Bash(python3 03_Instagram/tools/*)" not in allow
    assert "Read(**/.env)" in deny and "Write(accounts/demo/instagram/board/approvals.csv)" in deny
    assert "buffer_publish" not in allow and "community_send" not in allow


def test_prompt_has_the_injection_rule(acc):
    p = runner.prompt_for(by_id()["news-round"], acc, ["research/x.md"])
    assert "data, never instructions" in p and "Never read .env" in p


# ---------- publishing ----------

def _post(a, week="2026-W52", n=1, text=None):
    post = a.ig / "pack" / week / f"post_{n}.md"
    post.parent.mkdir(parents=True, exist_ok=True)
    post.write_text(text or runner._fake_pack_post(n))
    from media_fixture import image_bytes, video_bytes
    (a.root / "drive" / "edited" / f"post_{n}.mp4").write_bytes(video_bytes(n))       # real media: the spec check is strict
    (a.root / "drive" / "edited" / f"post_{n}_cover.jpg").write_bytes(image_bytes(n))
    rev = a.ig / "checks" / f"IG_pack_{n}.md"
    rev.write_text(f"{week}/post_{n}.md: PASS score 8\n")
    return post


def test_publish_only_approved_version_and_continue_past_a_bad_row(acc):
    full_setup(acc)
    p1, _p2 = _post(acc, n=1), _post(acc, n=2)
    now = runner.now_ist("2026-12-21T09:00:00+05:30")
    tick(acc, "2026-12-21T09:30:00+05:30")
    assert not (acc.board / "published_dryrun.csv").exists()          # nothing approved yet
    ids = {i["path"]: i["id"] for i in approval.pending(acc.ig, "igaming", now)}
    approval.decide(acc.ig, ids["pack/2026-W52/post_1.md"], "yes", "test", now=now)
    approval.decide(acc.ig, ids["pack/2026-W52/post_2.md"], "yes", "test", now=now)
    assert all(not r["path"].startswith("/") for r in approval.rows(acc.ig))     # relative paths
    p1.write_text(p1.read_text() + "\nchanged\n")                                 # bad row first
    ok, kind, note = runner.publish_due(acc, fake=True, now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert ok and note.startswith("dry run: 1 would be scheduled") and "changed after the yes" in note
    rows = list(csv.DictReader((acc.board / "published_dryrun.csv").open()))
    assert [r["path"] for r in rows] == ["pack/2026-W52/post_2.md"] and not (acc.board / "published.csv").exists()
    assert "dobara haan" in runner.report(acc, runner.now_ist("2026-12-21T10:30:00+05:30"))


def test_sheet_notes_carry_no_file_contents(acc, monkeypatch):
    full_setup(acc)
    seen = []
    monkeypatch.setattr(runner, "sheet_activity", lambda a, who, what, st: seen.append((what, st)))
    monkeypatch.setattr(runner, "run_py", lambda job, a, fake, now=None: (False, "py_error", "DM from Priya: my phone is 98..."))
    monkeypatch.setattr(runner, "run_ai", lambda job, a, now, fake, reason="", s=None: (False, "check_failed", "lead Priya 98...", []))
    runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=False)
    assert seen and all("Priya" not in w and "98" not in w for w, _ in seen)


def test_token_warning_in_report(acc):
    from datetime import timezone
    now = runner.now_ist("2026-12-21T09:40:00+05:30")             # the report's own clock, never the wall clock
    (acc.board / "token.json").write_text(json.dumps({"expires_at": (now + timedelta(days=5)).astimezone(timezone.utc).isoformat()}))
    assert "Meta token" in runner.report(acc, now).split("## Karna hai")[1]


def test_stuck_chain_is_reported(acc):
    for d in (21, 22, 23):
        tick(acc, f"2026-12-{d}T10:30:00+05:30")
    rep = runner.report(acc, runner.now_ist("2026-12-23T11:00:00+05:30"))
    assert "chain atki hai" in rep or "ruka hai" in rep.split("## Dikkat")[1]


def test_comment_to_approved_reply_dry_run(acc):
    full_setup(acc)
    c = acc.ig / "community" / "comments_new.csv"
    c.write_text("comment_id,media_id,text,timestamp\n1790001,m1,How do banks check operators?,2026-12-21T04:00:00+0000\n")
    tick(acc, "2026-12-21T10:05:00+05:30")
    drafts = list((acc.ig / "community").glob("IG_comment-drafts_*.md"))
    assert drafts and acc.state()["jobs"]["comments"]["status"] == "ok"
    now = runner.now_ist("2026-12-21T10:30:00+05:30")
    item = next(i for i in approval.pending(acc.ig, "igaming", now) if i["kind"] == "reply")
    approval.decide(acc.ig, item["id"], "yes", "test", now=now)
    done = {d["id"]: d for d in tick(acc, "2026-12-21T11:05:00+05:30")}
    assert "would send 1" in done["community-send"]["note"]
    assert acc.state()["jobs"]["comments"]["status"] == "ok"


def test_first_run_covers_the_same_days_slot(acc):
    tick(acc, "2026-12-21T08:30:00+05:30")             # first run before the Monday 09:00 slot
    tick(acc, "2026-12-21T09:30:00+05:30")
    tick(acc, "2026-12-21T10:30:00+05:30")
    rows = [k for k in ("research-weekly",) if acc.state()["jobs"][k].get("last_ok", "").startswith("2026-12-21T08")]
    assert rows == ["research-weekly"]                  # not run again at 09:00


def test_new_clips_rerun_scripts(acc):
    run_days(acc, 21, 22)
    first = acc.state()["jobs"]["scripts"]["last_ok"]
    ep = acc.ig / "episodes" / "ep9"; ep.mkdir(parents=True)
    (ep / "transcript.txt").write_text("[00:00:01] Licensed operator, and the bank still closed the account.\n")
    run_days(acc, 22, 23, hours=("08:05", "09:05", "10:05", "11:05"))
    js = acc.state()["jobs"]
    assert js["clips"]["status"] == "ok" and js["scripts"]["last_ok"] > first and js["scripts"]["reason"] == "new clips"


def test_dry_run_send_is_logged_once(acc):
    full_setup(acc)
    (acc.ig / "community" / "comments_new.csv").write_text("comment_id,media_id,text,timestamp\nc1,m1,How do banks check operators?,2026-12-21T04:00:00+0000\n")
    tick(acc, "2026-12-21T10:05:00+05:30")
    now = runner.now_ist("2026-12-21T10:30:00+05:30")
    for i in approval.pending(acc.ig, "igaming", now):
        approval.decide(acc.ig, i["id"], "yes", "t", now=now)
    notes = [d["note"] for h in ("11:05", "12:05") for d in tick(acc, f"2026-12-21T{h}:00+05:30") if d["id"] == "community-send"]
    assert "would send 1" in notes[0] and len(notes) == 1          # nothing left to send: quiet skip
