"""A simulated 14-day headless run of the LinkedIn team (dry run: no model, no network):

day 1   first run: audit, workflow, research, weekly plan, plan review; the owner says yes to the plan
daily   the owner's model drops new 4:5 clips and a carousel PDF (more than the cadence allows); packaging writes at most
        what each author's cadence can send; the LI Manager's pack review; the owner says yes to the day's pack at 17:00
day 4   a raw episode lands -> transcript -> clip picks
day 6   the PC sleeps 7 hours (no ticks): the gap is recorded, the next tick goes on
day 9   the owner says pause: nothing is sent; he resumes the next morning
Sundays new weekly plans; every 2nd Sunday a newsletter edition, routed by hand for Monday.
Checks: nothing frozen or failed, the AI budget, nothing sent without the owner's yes, never twice, one post per author a
day on the :45 lane and 24 h apart, the weekly cadence per author, HOST and PAGE never mixed, nothing sent while paused,
every output passes its checker.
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
    for k, v in (("SMM_SETTLE_S", "0"), ("SMM_PLATFORM", "linkedin"), ("SMM_OFFLINE", "1"), ("SMM_SLEEP_GUARD", "off"),
                 ("SMM_HORIZON_MIN", "1000000"), ("SMM_DEPLOY", "local")):
        mp.setenv(k, v)
    mp.delenv("SMM_AGENT_RUN", raising=False)
    tmp_path = tmp_path_factory.mktemp("run14")
    prof = json.loads(json.dumps(PROFILE))
    a = make_account(tmp_path, prof=prof)
    log = {"approved": [], "paused_ticks": [], "ticks": 0}
    for d in range(14):
        day = START + timedelta(days=d)
        for h in HOURS:
            if d == 5 and 13 <= h <= 19:
                continue                                                    # the PC sleeps
            t = runner.now_ist((day + timedelta(hours=h, minutes=20)).isoformat())
            if h == 9:
                media(tmp_path, *[f"d{d:02d}_clip{i}.mp4" for i in range(1, 4)], f"d{d:02d}_deck.pdf")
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


def _sent(a):
    return fileio.read_rows(a.ig / "board" / "published_dryrun.csv")


def test_first_run_and_weekly_chain(run14):
    ig = run14.ig
    s = run14.state()
    assert not s["first_run_pending"], s["first_run_pending"]
    assert list((ig / "audits").glob("LI_audit_*.md")) and (ig / "WORKFLOW.md").exists()
    assert len(list((ig / "research").glob("LI_research_*.md"))) >= 2
    assert len(list((ig / "plans").glob("LI_plan_*.md"))) >= 2
    assert len([r for r in approval.rows(ig) if r["kind"] == "plan" and r["decision"] == "yes"]) >= 2
    assert (ig / "episodes" / "ep1" / "transcript.txt").exists() and (ig / "clips" / "ep1.md").exists()
    assert len(list((ig / "community").glob("LI_engage_*.md"))) >= 10          # the host's daily comment list


def test_nothing_without_a_yes_never_twice_and_inside_the_cadence(run14):
    from li import cadence, post_check
    from smm_core import profile
    profile.activate(run14.dir)
    ig = run14.ig
    sent = _sent(run14)
    assert len(sent) >= 8, len(sent)
    yes = {r["sha256"] for r in approval.rows(ig) if r["kind"] == "post" and r["decision"] == "yes"}
    assert {r["sha256"] for r in sent} <= yes                                # nothing without the owner's yes
    assert len({r["sha256"] for r in sent}) == len(sent)                      # never twice
    assert len({r["scheduled_at"] for r in sent}) == len(sent)                # one slot each
    per = Counter()
    by_author: dict = {"host": [], "page": [], "newsletter": []}
    for r in sent:
        text = (ig / r["path"]).read_text()
        g = post_check.slot_group(text)
        assert post_check.fields(text)["Author"] in ("host", "page")          # HOST / PAGE on every item (LD-01)
        when = fileio.parse_time(r["scheduled_at"]).astimezone(profile.TZ)
        assert when.minute == 45, r                                           # the :45 lane
        assert cadence.day_cap(ig, when.date(), g) == 1, (g, when)            # only on the author's days
        per[(g, when.date())] += 1
        by_author[g].append(when)
    assert max(per.values()) == 1                                             # one post per author a day
    for g, ts in by_author.items():
        ts.sort()
        assert all((b - a).total_seconds() >= 24 * 3600 for a, b in zip(ts, ts[1:], strict=False)), g
    assert by_author["host"] and by_author["page"]
    weeks = Counter((g, t.isocalendar()[1]) for g, ts in by_author.items() for t in ts)
    for (g, w), n in weeks.items():
        assert n <= {"host": 3, "page": 3, "newsletter": 1}[g], (g, w, n)     # weeks 1-2: host 3, Page 3 (LD-02)


def test_the_newsletter_went_by_hand_on_its_monday(run14):
    from li import post_check
    ig = run14.ig
    nl = [r for r in _sent(run14) if post_check.fields((ig / r["path"]).read_text())["Kind"] == "newsletter"]
    assert nl and all(fileio.parse_time(r["scheduled_at"]).strftime("%a") in ("Mon", "Tue") for r in nl)
    assert "by hand" in " ".join(r["note"] for r in nl)


def test_the_newsletter_draft_runs_in_every_newsletter_week(run14):
    """V3 L1-M2: the draft job ran for each edition in the 14 days (Mon 28 Dec and Sun 10 Jan), once each."""
    runs = [r for r in fileio.read_rows(run14.ig / "logs" / "runs.csv") if r["job"] == "newsletter" and r["ok"] == "1"]
    days = sorted({fileio.parse_time(r["time"]).astimezone(runner.TZ).date().isoformat() for r in runs})
    assert days == ["2026-12-28", "2027-01-10"], days
    assert len(runs) == 2


def test_pause_stopped_sending_and_the_sleep_gap_was_recorded(run14):
    assert run14.log["paused_ticks"] and all(n == 0 for n in run14.log["paused_ticks"])
    s = run14.state()
    assert any(g["from"].startswith("2027-01-02") for g in s.get("offline", [])), s.get("offline")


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
    assert not [r for r in runs if r["ok"] == "0" and r["fail_kind"] not in ("need",)], [(r["time"], r["job"], r["fail_kind"], r["note"][:200]) for r in runs if r["ok"] == "0"][:5]


def test_outputs_pass_their_checkers(run14):
    import community_check
    import plan_check
    import research_check
    import script_check
    import verdict_check
    from smm_core import profile
    from li import post_check
    ig = run14.ig
    profile.activate(run14.dir)
    for f in (ig / "research").glob("LI_research_*.md"):
        assert research_check.check(f, f.read_text()) == [], f.name
    for f in list((ig / "scripts").glob("LI_*.md")) + list((ig / "clips").glob("*.md")):
        assert script_check.check(f, f.read_text()) == [], f.name
    for f in (ig / "plans").glob("LI_plan_*.md"):
        assert plan_check.check(f.read_text(), ig)[0] == [], f.name
    for f in (ig / "checks").glob("LI_*.md"):
        assert verdict_check.check(f, f.read_text()) == [], f.name
    for f in (ig / "community").glob("LI_engage_*.md"):
        assert community_check.check_engage(f.read_text()) == [], f.name
    for r in _sent(run14):
        assert post_check.check((ig / r["path"]).read_text(), None) == [], r["path"]


def test_report_has_the_linkedin_lines(run14):
    text = runner.report(run14, runner.now_ist("2027-01-10T14:30:00+00:00"))   # round 9: evening of the run's last day (the report reads its own time)
    assert "## Done" in text and "LI_" in text and "comment on" in text
