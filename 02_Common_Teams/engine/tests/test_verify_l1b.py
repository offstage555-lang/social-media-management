"""Independent check round 1, part B (30 Dec 2026), 4 teams: L1-H1 a pack's hold covers the jobs it needs that day
(planned back from its slot), CUE tells the owner when the day's timed work does not fit the cap, and a pack that could
not be built is reported that evening; L1-M1 a protected job whose fixed run passed without OK is in the evening
report (the real report text); L1-M2 the newsletter is held on its days; L1-L1 a late daily update keeps its slot's
date. Plus B's over-cap probe (3 an hour, the day cap, absolute)."""
import json
from datetime import datetime, timedelta

from conftest import write_profile
from test_e2e_cue_fb import R
from test_e2e_cue_li import FOUR, Sim4

from smm_core import cue, platforms, profile


def _acc(tmp_path, monkeypatch, per_day=40):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", ai_runs_per_day=per_day, platforms={q: {"enabled": True} for q in FOUR})
    profile.activate(tmp_path / "accounts" / "a")
    return tmp_path / "accounts" / "a"


def _state(d, pid, st):
    f = d / platforms.get(pid).data_dir / "board" / "runner_state.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(st))
    cue._STATE.clear()


def _report(monkeypatch):
    monkeypatch.setattr(cue, "_run", lambda p, module, args, extra_env=None, timeout=3600: R(""))


# -- L1-H1: the pack's inputs are held --------------------------------------------------------------------------------

def test_h1_protected_jobs_include_the_packs_inputs_and_the_newsletter():
    mon, tue, sun = datetime(2027, 1, 4).date(), datetime(2027, 1, 5).date(), datetime(2027, 1, 3).date()
    assert {"captions", "pack", "daily-update", "research-weekly"} <= cue.protected_ids("instagram", mon)
    assert {"packaging", "pack", "daily-update"} <= cue.protected_ids("linkedin", tue)
    assert "weekly-plan" in cue.protected_ids("facebook", sun) and "first-audit" not in cue.protected_ids("facebook", sun)
    assert "newsletter" in cue.protected_ids("linkedin", sun) and "newsletter" not in cue.protected_ids("linkedin", tue)
    assert "newsletter" not in cue.protected_ids("youtube", sun)


def test_h1_a_feeder_with_needs_is_held_only_when_it_will_run(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    li = platforms.get("linkedin")
    at = datetime(2027, 1, 5, 9, 5, tzinfo=profile.TZ)
    _state(d, "linkedin", {"jobs": {}, "needs_met": {"packaging": False}})
    assert cue.protected_ahead("linkedin", at, "a") == 2                    # pack + daily-update
    _state(d, "linkedin", {"jobs": {}, "needs_met": {"packaging": True}})
    assert cue.protected_ahead("linkedin", at, "a") == 3                    # + packaging (it has its input today)
    assert cue.protected_open("a", li, at) == (3, 0)


def test_h1_four_teams_at_30_a_day_for_two_weeks_every_pack_and_its_inputs_on_time(tmp_path, monkeypatch):
    """B's 5 Jan: budget 30, 4 teams, heavy untimed work. Every pack (and the captions/packaging it needs, Monday's
    research, Sunday's plan, LinkedIn's newsletter) runs in its own slot hour, never the next day."""
    sim = Sim4(tmp_path, monkeypatch, per_day=30)
    day0 = datetime(2027, 1, 4, 0, 5, tzinfo=sim.tz)
    for d in range(14):
        sim.day(day0 + timedelta(days=d), lambda q, h, d=d: (5 if (d == 0 and h == 0) else 0) + (3 if h in (14, 15, 19) else 0)
                + (1 if q in ("instagram", "youtube") else (1 if h in (3, 10, 15) else 0)))
        day = (day0 + timedelta(days=d)).date()
        for q in FOUR:
            for jid in cue.protected_ids(q, day):
                assert (q, day, jid) in sim.ran_at, (q, day, jid, dict(sim.used))
                slot = dict((j, t) for t, j in cue.timed_slots(q, day))[jid]
                ran = sim.ran_at[(q, day, jid)]
                assert ran.hour * 60 + ran.minute - slot <= 75, (q, day, jid, ran)    # in its slot hour
        if day.weekday() == 6:
            assert (("linkedin", day, "newsletter")) in sim.ran_at                     # L1-M2: every newsletter day
    sim.check()


def test_h1_capacity_is_told_when_the_timed_work_does_not_fit(tmp_path, monkeypatch):
    _acc(tmp_path, monkeypatch, per_day=10)
    c = cue.capacity("a", datetime(2027, 1, 4).date())
    assert c["over"] and c["protected"] > 10 and set(c["by_platform"]) == set(FOUR)
    _report(monkeypatch)
    out = cue.report("a", now="2027-01-04T09:05:00+05:30")
    assert "ai_runs_per_day" in out and "lower the volume" in out


def test_h1_capacity_at_40_keeps_the_protected_runs_inside_the_cap(tmp_path, monkeypatch):
    _acc(tmp_path, monkeypatch, per_day=40)
    for k in range(7):
        c = cue.capacity("a", datetime(2027, 1, 4).date() + timedelta(days=k))
        assert not c["over"], c


def test_h1_a_pack_waiting_for_its_input_is_reported_that_evening(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2027, 1, 5, 21, 5, tzinfo=profile.TZ)
    _state(d, "facebook", {"last_tick": ev.isoformat(), "needs_met": {"packaging": True}, "jobs": {
        "pack": {"settled_at": "2027-01-05T16:20:00+05:30", "settled_why": "waiting for packaging", "waiting": "waiting for packaging"},
        "packaging": {"status": "queued", "due_since": "2027-01-05T14:20:00+05:30", "wait_why": "day_cap"},
        "daily-update": {"last_ok": "2027-01-05T21:02:00+05:30"}}})
    _report(monkeypatch)
    out = cue.report("a", now=ev.isoformat())
    assert "Facebook pack (16:15) has not run today: it waits for its input (packaging)" in out, out
    assert "Facebook packaging (14:15) could not finish today" in out          # it waited for a run: the budget
    assert "Facebook daily-update" not in out


def test_h1_a_pack_with_nothing_to_do_is_not_reported(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2027, 1, 5, 21, 5, tzinfo=profile.TZ)
    _state(d, "facebook", {"last_tick": ev.isoformat(), "needs_met": {"packaging": False}, "jobs": {
        "pack": {"settled_at": "2027-01-05T16:20:00+05:30", "settled_why": "input unchanged"},
        "daily-update": {"last_ok": "2027-01-05T21:02:00+05:30"}}})
    _report(monkeypatch)
    assert "Facebook pack" not in cue.report("a", now=ev.isoformat())


# -- L1-M1: the evening report right after the update hour ---------------------------------------------------------

def test_m1_a_daily_update_that_did_not_get_its_run_is_in_the_2105_report(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2027, 1, 2, 21, 5, tzinfo=profile.TZ)
    for q in FOUR:
        _state(d, q, {"last_tick": ev.isoformat(), "jobs": {"daily-update": {"last_ok": "2027-01-02T21:03:00+05:30"},
                                                             "pack": {"last_ok": "2027-01-02T17:03:00+05:30"},
                                                             "captions": {"last_ok": "2027-01-02T14:03:00+05:30"},
                                                             "packaging": {"last_ok": "2027-01-02T15:03:00+05:30"}}})
    _state(d, "linkedin", {"last_tick": ev.isoformat(), "jobs": {"daily-update": {"due_since": "2027-01-02T21:05:00+05:30", "wait_why": "hour_cap"},
                                                                  "pack": {"last_ok": "2027-01-02T17:03:00+05:30"},
                                                                  "packaging": {"last_ok": "2027-01-02T15:03:00+05:30"}}})
    _report(monkeypatch)
    out = cue.report("a", now=ev.isoformat())
    assert "LinkedIn daily-update (20:50) has not finished yet today" in out, out
    assert "Instagram daily-update" not in out and "YouTube daily-update" not in out


def test_m1_a_catch_up_after_midnight_is_still_told_after_todays_own_run(tmp_path, monkeypatch):
    """B's 2 Jan: LinkedIn's update ran at 00:05 on 3 Jan (the 23:05 wake), then its own run at 21:02 on 3 Jan; the
    3 Jan evening report still says it was late from 2 Jan."""
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2027, 1, 3, 21, 5, tzinfo=profile.TZ)
    _state(d, "linkedin", {"last_tick": ev.isoformat(), "late_runs": {"daily-update": {"for": "2027-01-02", "at": "2027-01-03T00:05+05:30"}},
                           "jobs": {"daily-update": {"last_ok": "2027-01-03T21:02:00+05:30", "prev_ok": "2027-01-03T00:05:00+05:30"},
                                    "pack": {"last_ok": "2027-01-03T17:03:00+05:30"}, "packaging": {"last_ok": "2027-01-03T15:03:00+05:30"}}})
    _report(monkeypatch)
    out = cue.report("a", now=ev.isoformat())
    assert "LinkedIn daily-update: late from 2027-01-02 (it ran today at 00:05" in out, out


# -- L1-L1: a late update keeps its slot's date ---------------------------------------------------------------------

def test_l1_a_daily_update_run_after_midnight_is_dated_for_its_slot(monkeypatch):
    from smm_core import runner
    monkeypatch.setenv("SMM_PLATFORM", "youtube")
    platforms._ACTIVE = None if hasattr(platforms, "_ACTIVE") else None
    job = {"id": "daily-update", "times": ["20:50"], "output": "board/updates/{date}.md"}
    late = datetime(2026, 12, 30, 1, 5, tzinfo=profile.TZ)
    assert runner.out_patterns(job, None, late) == ["board/updates/2026-12-29.md"]
    assert runner.out_patterns(job, None, datetime(2026, 12, 29, 21, 2, tzinfo=profile.TZ)) == ["board/updates/2026-12-29.md"]
    other = {"id": "research-daily", "times": ["20:50"], "output": "x/{date}.md"}
    assert runner.out_patterns(other, None, late) == ["x/2026-12-30.md"]


# -- B's over-cap probe ------------------------------------------------------------------------------------------------

def test_overcap_probe_three_an_hour_and_the_day_cap_stay_absolute(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    used = {q: 10 for q in FOUR}

    def budget(account, now=None):
        n = sum(used.values())
        return {"date": "2027-01-11", "per_day": 40, "per_tick": 3, "used": n, "by_platform": dict(used), "left": 40 - n}
    given = []

    def run(p, module, args, extra_env=None, timeout=3600):
        n = int(extra_env["SMM_AI_BUDGET_LEFT"])
        given.append((p.id, n))
        used[p.id] += n
        return R("")
    monkeypatch.setattr(cue, "budget", budget)
    monkeypatch.setattr(cue, "_run", run)
    monkeypatch.setattr(cue, "protected_open", lambda account, p, local: (0, 1))
    (d / "cue_hour.json").write_text(json.dumps({"hour": "2027-01-11T23", "start_used": 37}))
    for _ in range(3):
        cue.tick("a", now="2027-01-11T23:05:00+05:30")
    assert sum(n for _, n in given) == 0 and sum(used.values()) == 40


# -- round 2 L2-M1 / L2-L1 ----------------------------------------------------------------------------------------------

def test_r2_a_pack_with_nothing_to_pack_is_not_late(tmp_path, monkeypatch):
    """B's YouTube state at the end of round 2: no YT edits, so packaging had nothing to do and the pack waits for it.
    That is 'nothing to pack', not a late pack: no line in the evening report."""
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2027, 1, 5, 21, 5, tzinfo=profile.TZ)
    _state(d, "youtube", {"last_tick": ev.isoformat(), "needs_met": {"packaging": False}, "jobs": {
        "pack": {"status": "ok", "last_ok": "2027-01-07T11:05:00+05:30", "settled_at": "2027-01-05T20:05:00+05:30",
                 "settled_why": "waiting for packaging", "waiting": "waiting for packaging"},
        "packaging": {"status": "ok", "last_ok": "2027-01-07T10:05:00+05:30", "settled_at": "2027-01-05T20:05:00+05:30",
                      "settled_why": "nothing to do (NEW_EDITED_MEDIA)"},
        "daily-update": {"last_ok": "2027-01-05T21:02:00+05:30"}}})
    assert cue.protected_not_done("a", platforms.get("youtube"), ev) == []
    _report(monkeypatch)
    assert "YouTube pack" not in cue.report("a", now=ev.isoformat())


def test_r2_the_reason_names_the_real_cause(tmp_path, monkeypatch):
    d = _acc(tmp_path, monkeypatch)
    ev = datetime(2026, 12, 29, 21, 5, tzinfo=profile.TZ)
    _state(d, "linkedin", {"last_tick": ev.isoformat(), "needs_met": {"packaging": True}, "jobs": {
        "pack": {"settled_at": "2026-12-29T17:05:00+05:30", "settled_why": "waiting for packaging", "waiting": "waiting for packaging"},
        "packaging": {"status": "queued", "due_since": "2026-12-29T15:05:00+05:30"},
        "daily-update": {"status": "failed", "last_run": "2026-12-29T21:02:00+05:30", "note": "claude exit 1: boom"}}})
    _report(monkeypatch)
    out = cue.report("a", now=ev.isoformat())
    assert "LinkedIn pack (16:35) has not run today: it waits for its input (packaging)" in out, out
    assert "LinkedIn daily-update (20:50) failed today (claude exit 1: boom)" in out
    assert "day's AI runs are used up" not in out                    # 40 a day, runs left: never blamed on the budget
