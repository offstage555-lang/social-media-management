"""A simulated 14-day headless run of the YouTube team (dry run: no model, no network), with a guest episode end to end:

day 1  the owner confirms a guest (CUE -> guest_intake) -> guest research -> interview script + host prep -> review
day 1  first run: audit, workflow, research, weekly plan, plan review; the owner says yes to the plan
day 4  the raw episode lands in INPUT/01_VIDEO -> transcript -> moment list
day 5  the owner's model drops the long cut, two Shorts and the thumbnail in INPUT/02_EDITED/youtube -> upload packs
       -> the YT Manager's pack review -> the owner says yes to the day's pack (D-23) -> publish-due (Postiz dry run)
Sundays: new weekly plans, approved by the owner. Checks: nothing frozen, the AI budget, every upload went through
the owner's yes, the senders never ran for the other sender, and the outputs pass the checkers.
"""
import json
from datetime import datetime, timedelta

import pytest

from conftest import make_account, media
from smm_core import approval, fileio, registry, runner  # noqa: F401
from yt import guest

START = datetime.fromisoformat("2026-12-28T00:00:00+00:00")
HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21]


def tick(a, t):
    return runner.tick(a, t, fake=True)


def approve_plans(a, t):
    for i in approval.pending(a.ig, None, t):
        if i["kind"] == "plan" and i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: haan", now=t)


def approve_day_pack(a, t, day):
    pid, its = approval.pack_items(a.ig, day, None, t)
    if its:
        approval.decide_pack(a.ig, pid, by="owner: haan, poora pack", now=t)
    return its


@pytest.fixture(scope="module")
def run14(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    mp.setenv("SMM_SETTLE_S", "0")
    tmp_path = tmp_path_factory.mktemp("run14")
    a = make_account(tmp_path)
    log = {"approved": [], "ticks": 0}
    for d in range(14):
        day = START + timedelta(days=d)
        for h in HOURS:
            t = runner.now_ist((day + timedelta(hours=h, minutes=5)).isoformat())
            if d == 0 and h == 10:
                guest.intake(a.ig, "Jane Doe", "https://www.linkedin.com/in/jane-doe-123", company="Acme", role="COO",
                             record_date=(day + timedelta(days=3)).date().isoformat(), confirmed_by="owner: haan, Jane confirmed")
            if d == 3 and h == 9:
                (tmp_path / "drive" / "video" / "ep1.mp4").write_bytes(b"raw episode placeholder")
            if d == 4 and h == 12:
                media(tmp_path, "ep1_long.mp4", "ep1_short1.mp4", "ep1_short2.mp4", "ep1_long_thumb.png")
            tick(a, t)
            log["ticks"] += 1
            approve_plans(a, t)
            if h == 17:
                log["approved"] += approve_day_pack(a, t, t.date().isoformat())
    a.log = log
    yield a
    mp.undo()


def test_fourteen_days_with_a_guest_episode(run14):
    a = run14
    ig = a.ig
    s = a.state()
    # first run and weekly chain
    assert not s["first_run_pending"], s["first_run_pending"]
    assert list((ig / "audits").glob("YT_audit_*.md")) and (ig / "WORKFLOW.md").exists()
    assert len(list((ig / "research").glob("YT_research_*.md"))) >= 2
    plans = sorted((ig / "plans").glob("YT_plan_*.md"))
    assert len(plans) >= 3
    plan_yes = [r for r in approval.rows(ig) if r["kind"] == "plan" and r["decision"] == "yes"]
    assert len(plan_yes) >= 3
    assert list((ig / "scripts").glob("YT_short_*.md")) and list((ig / "checks").glob("YT_draft_review_*.md"))
    # the guest pipeline
    assert guest.research_for(ig, "jane-doe") and guest.scripts_for(ig, "jane-doe") and guest.reviews_for(ig, "jane-doe")
    rec = list((ig / "scripts").glob("YT_record_*_jane-doe.md"))
    assert rec and "record by 2026-12-31" in rec[0].read_text().splitlines()[0]
    assert "PASS" in guest.reviews_for(ig, "jane-doe")[-1].read_text()
    assert guest.new_guests(ig) == [] and guest.interviews_todo(ig) == [] and guest.reviews_todo(ig) == []
    assert len(guest.scripts_for(ig, "jane-doe")) == 1                     # no extra AI runs once done
    # episode -> transcript -> moments
    assert (ig / "episodes" / "ep1" / "transcript.txt").exists() and (ig / "clips" / "ep1.md").exists()
    # uploads: packs for exactly the three edited videos, approved as a day pack, sent once each (Postiz dry run)
    posts = approval.post_files(ig)
    named = sorted(fileio.read_rows(ig / "board" / "published_dryrun.csv"), key=lambda r: r["path"])
    assert len(posts) == 3, posts
    kinds = sorted(p.read_text().split("Kind: ", 1)[1].split("\n", 1)[0] for p in posts)
    assert kinds == ["long", "short", "short"]
    assert len(a.log["approved"]) == 3
    assert len(named) == 3 and all(r["mode"] == "dry-run" for r in named)
    yes = {r["sha256"] for r in approval.rows(ig) if r["kind"] == "post" and r["decision"] == "yes"}
    assert {r["sha256"] for r in named} <= yes                               # nothing went out without the owner's yes
    assert not (ig / "board" / "yt_api_log.csv").exists()                   # the profile says postiz: the API sender never ran
    assert len({r["scheduled_at"] for r in named}) == 3                     # one slot each


def test_nothing_frozen_and_budget_kept(run14):
    a = run14
    s = a.state()
    frozen = {k: v.get("frozen") for k, v in s["jobs"].items() if v.get("frozen")}
    assert not frozen, frozen
    failed = {k: v.get("note") for k, v in s["jobs"].items() if v.get("status") == "failed"}
    assert not failed, failed
    runs = fileio.read_rows(a.ig / "logs" / "runs.csv")
    per_day: dict = {}
    for r in runs:
        if r["kind"] == "ai":
            per_day[r["time"][:10]] = per_day.get(r["time"][:10], 0) + 1
    assert per_day and max(per_day.values()) <= runner.PER_DAY
    assert not [r for r in runs if r["ok"] == "0" and r["fail_kind"] not in ("need",)], [r for r in runs if r["ok"] == "0"][:5]
    errs = fileio.read_rows(a.ig / "board" / "errors.csv")
    assert not [e for e in errs if "loop" in json.dumps(e).lower()]


def test_outputs_pass_their_checkers(run14):
    import analytics_check  # noqa: F401
    import plan_check
    import research_check
    import script_check
    import verdict_check
    from smm_core import profile
    from yt import post_check
    ig = run14.ig
    profile.activate(run14.dir)                                   # host names from the account's profile
    for f in (ig / "research").glob("YT_*.md"):
        if f.name.startswith(("YT_research_", "YT_guest_", "YT_keywords_")):
            assert research_check.check(f, f.read_text()) == [], f.name
    for f in (ig / "scripts").glob("YT_*.md"):
        assert script_check.check(f, f.read_text()) == [], f.name
    for f in (ig / "plans").glob("YT_plan_*.md"):
        assert plan_check.check(f.read_text()) == [], f.name
    for f in (ig / "checks").glob("YT_*.md"):
        assert verdict_check.check(f, f.read_text()) == [], f.name
    for f in approval.post_files(ig):
        assert post_check.check(f.read_text(), None) == [], f.name


def test_report_lists_the_record_brief_and_youtube(run14):
    a = run14
    text = runner.report(a, runner.now_ist("2027-01-10T20:30:00+00:00"))
    assert "jane-doe" in text or "YT_record" in text or "record" in text.lower()


def test_guest_script_that_fails_twice_is_escalated(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_FAKE_INTERVIEW_VERDICT", "FAIL")
    a = make_account(tmp_path)
    guest.intake(a.ig, "Sam Lee", "https://www.linkedin.com/in/sam-lee")
    for h in range(9, 16):
        tick(a, runner.now_ist(f"2026-12-29T{h:02d}:05:00+00:00"))
    assert len(guest.scripts_for(a.ig, "sam-lee")) == 2                     # the first script and exactly one rewrite
    assert guest.escalations(a.ig) == ["sam-lee"]
    from yt import yt_jobs
    assert any("sam-lee" in x for x in yt_jobs.owner_todo(a))


def test_api_sender_profile_uses_the_fallback_not_postiz(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    js = {j["id"]: j for j in runner.jobs()}
    t = runner.now_ist("2026-12-29T10:05:00+00:00")
    s = a.state()
    assert not runner.need_ok("POSTIZ_SENDER", a, s, t) and runner.need_ok("API_SENDER", a, s, t)
    assert "API_SENDER" in js["api-upload"]["needs"]
