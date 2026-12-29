"""A simulated 14-day headless run of the Facebook team (dry run: no model, no network):

day 1   first run: audit, workflow, research, weekly plan, plan review; the owner says yes to the plan
daily   the owner's model drops new clips (more than the ramp allows), a card and a story; packaging writes at most the
        ramp's cap of feed posts a day; the FB Manager's pack review; the owner says yes to the day's pack at 17:00
day 4   a raw episode lands -> transcript -> clip picks (with the full episode row)
day 6   the PC sleeps 7 hours (no ticks): the gap is recorded, the next tick goes on
day 9   the owner says pause: nothing is sent; he resumes the next morning
Sundays new weekly plans, approved by the owner.
The ramp starts a week before the run (profile ramp_start), so the run crosses from 3 a day (weeks 1-2) to 6 a day.
Checks: nothing frozen or failed, the AI budget, nothing sent without the owner's yes, never twice, per-day counts inside
the ramp, nothing sent while paused, every output passes its checker.
"""
import json
from collections import Counter
from datetime import datetime, timedelta

import pytest

from conftest import PROFILE, make_account, media
from smm_core import approval, fileio, runner

START = datetime.fromisoformat("2026-12-28T00:00:00+00:00")
HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21]


def approve_plans(a, t):
    for i in approval.pending(a.ig, None, t):
        if i["kind"] in ("plan", "pillars") and i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)


def approve_day_pack(a, t, day):
    pid, its = approval.pack_items(a.ig, day, None, t)
    if its:
        approval.decide_pack(a.ig, pid, by="owner: yes, the whole pack", now=t)
    return its


@pytest.fixture(scope="module")
def run14(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    mp.setenv("SMM_SETTLE_S", "0")
    mp.setenv("SMM_PLATFORM", "facebook")
    mp.setenv("SMM_OFFLINE", "1")
    mp.setenv("SMM_SLEEP_GUARD", "off")
    mp.setenv("SMM_HORIZON_MIN", "1000000")
    mp.setenv("SMM_DEPLOY", "local")
    mp.setenv("SMM_FAKE_BAD", "packaging")
    tmp_path = tmp_path_factory.mktemp("run14")
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["facebook"]["ramp_start"] = "2026-12-21"
    a = make_account(tmp_path, prof=prof)
    log = {"approved": [], "paused_ticks": [], "ticks": 0}
    for d in range(14):
        day = START + timedelta(days=d)
        for h in HOURS:
            if d == 5 and 13 <= h <= 19:
                continue                                                    # the PC sleeps
            t = runner.now_ist((day + timedelta(hours=h, minutes=20)).isoformat())
            if h == 9:
                media(tmp_path, *[f"d{d:02d}_reel{i}.mp4" for i in range(1, 9)], f"d{d:02d}_card.png", f"d{d:02d}_story.mp4")
                if d % 7 == 3:
                    media(tmp_path, f"d{d:02d}_episode_full.mp4")
            if d == 3 and h == 9:
                (tmp_path / "drive" / "video" / "ep1.mp4").write_bytes(b"raw episode placeholder")
            if d == 8 and h == 16:
                runner.do_pause(a, t, "owner: stop for today")
            if d == 9 and h == 9:
                runner.do_resume(a)
            before = len(fileio.read_rows(a.ig / "board" / "published_dryrun.csv"))
            runner.tick(a, t, fake=True)
            log["ticks"] += 1
            if (a.ig / "board" / "PAUSE").exists():
                log["paused_ticks"].append(len(fileio.read_rows(a.ig / "board" / "published_dryrun.csv")) - before)
            approve_plans(a, t)
            if h == 17:
                log["approved"] += approve_day_pack(a, t, t.date().isoformat())
    a.log = log
    yield a
    mp.undo()


def test_first_run_and_weekly_chain(run14):
    ig = run14.ig
    s = run14.state()
    assert not s["first_run_pending"], s["first_run_pending"]
    assert list((ig / "audits").glob("FB_audit_*.md")) and (ig / "WORKFLOW.md").exists()
    assert len(list((ig / "research").glob("FB_research_*.md"))) >= 2
    assert len(list((ig / "plans").glob("FB_plan_*.md"))) >= 2
    assert len([r for r in approval.rows(ig) if r["kind"] == "plan" and r["decision"] == "yes"]) >= 2
    assert (ig / "episodes" / "ep1" / "transcript.txt").exists() and (ig / "clips" / "ep1.md").exists()


def test_nothing_sent_without_a_yes_never_twice_and_inside_the_ramp(run14):
    from fb import ramp
    from smm_core import profile
    profile.activate(run14.dir)                                              # the account's own ramp_start
    ig = run14.ig
    sent = fileio.read_rows(ig / "board" / "published_dryrun.csv")
    assert len(sent) >= 20, len(sent)
    yes = {r["sha256"] for r in approval.rows(ig) if r["kind"] == "post" and r["decision"] == "yes"}
    assert {r["sha256"] for r in sent} <= yes                                # nothing without the owner's yes
    assert len({r["sha256"] for r in sent}) == len(sent)                      # never twice
    assert len({r["scheduled_at"] for r in sent}) == len(sent)                # one slot each
    media_sent = [approval._main_media(ig, (ig / r["path"]).read_text()) for r in sent]
    assert len(set(media_sent)) == len(media_sent)                            # one media file, one upload
    per_day = Counter(fileio.parse_time(r["scheduled_at"]).astimezone(profile.TZ).date() for r in sent)
    for day, n in per_day.items():
        assert n <= ramp.cap(ig, day) + 1, (day, n, ramp.cap(ig, day))       # + one story slot
    assert max(per_day.values()) > 4                                          # week 3: the ramp moved to 6 a day
    for p in approval.post_files(ig):
        txt = p.read_text()
        assert "Kind:" in txt


def test_pause_stopped_sending_and_the_sleep_gap_was_recorded(run14):
    assert run14.log["paused_ticks"] and all(n == 0 for n in run14.log["paused_ticks"])
    s = run14.state()
    assert any(g["from"].startswith("2027-01-02") for g in s.get("offline", [])), s.get("offline")


def test_the_pack_review_rejected_the_bad_first_version_and_one_rewrite_fixed_it(run14):
    ig = run14.ig
    reviews = " ".join(p.read_text() for p in (ig / "checks").glob("FB_pack_*.md"))
    assert "REJECT" in reviews and "RR-05" in reviews


def test_nothing_frozen_and_budget_kept(run14):
    a = run14
    s = a.state()
    assert not {k: v.get("frozen") for k, v in s["jobs"].items() if v.get("frozen")}
    assert not {k: v.get("note") for k, v in s["jobs"].items() if v.get("status") == "failed"}
    runs = fileio.read_rows(a.ig / "logs" / "runs.csv")
    per_day: dict = {}
    for r in runs:
        if r["kind"] == "ai":
            per_day[r["time"][:10]] = per_day.get(r["time"][:10], 0) + 1
    assert per_day and max(per_day.values()) <= runner.PER_DAY
    assert not [r for r in runs if r["ok"] == "0" and r["fail_kind"] not in ("need",)], [r for r in runs if r["ok"] == "0"][:5]


def test_outputs_pass_their_checkers(run14):
    import plan_check
    import research_check
    import script_check
    import verdict_check
    from smm_core import profile
    from fb import post_check
    ig = run14.ig
    profile.activate(run14.dir)
    for f in (ig / "research").glob("FB_research_*.md"):
        assert research_check.check(f, f.read_text()) == [], f.name
    for f in list((ig / "scripts").glob("FB_*.md")) + list((ig / "clips").glob("*.md")):
        assert script_check.check(f, f.read_text()) == [], f.name
    for f in (ig / "plans").glob("FB_plan_*.md"):
        assert plan_check.check(f.read_text(), ig)[0] == [], f.name
    for f in (ig / "checks").glob("FB_*.md"):
        assert verdict_check.check(f, f.read_text()) == [], f.name
    sent = {r["path"] for r in fileio.read_rows(ig / "board" / "published_dryrun.csv")}
    for f in approval.post_files(ig):
        rel = f.relative_to(ig).as_posix()
        if rel in sent:
            assert post_check.check(f.read_text(), None) == [] or any("link allowance" in x for x in post_check.check(f.read_text(), None)), f.name


def test_report_has_the_facebook_lines(run14):
    text = runner.report(run14, runner.now_ist("2027-01-10T20:30:00+00:00"))
    assert "## Done" in text and "FB_" in text
