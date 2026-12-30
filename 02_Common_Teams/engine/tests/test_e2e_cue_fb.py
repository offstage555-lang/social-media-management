"""The Facebook team (D-34) wired into the engine and CUE: built and discovered, one combined CPK over three teams'
packs, the generic engine touches (text posts without media, per-day caps, slot offsets, *_api_log.csv in the
one-video-one-upload guard, community agents and setup probes from platform.json)."""
from pathlib import Path

from conftest import write_profile

from smm_core import cue, platforms


class R:
    def __init__(self, out="", rc=0):
        self.stdout, self.stderr, self.returncode = out, "", rc


def test_facebook_is_built_and_ticked_by_cue():
    from smm_core import host
    assert [p.id for p in platforms.built()][:3] == ["instagram", "youtube", "facebook"]
    fb = platforms.get("facebook")
    assert fb.raw["community_agents"] == ["fb-community"] and fb.raw["slot_offset_min"] == 15
    assert host.tick_args("a", py="x")[2] == "smm.cue"


def test_one_cpk_over_instagram_youtube_and_facebook(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", approval_mode="pack",
                  platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}, "facebook": {"enabled": True}})
    h = {"instagram": "11111111", "youtube": "22222222", "facebook": "33333333"}

    def fake(p, module, args, extra_env=None, timeout=3600):
        if "--pack" in args:
            return R(f"Pack PK-2027-01-05-{h[p.id]} (2 post(s), 2027-01-05). The owner's one yes covers ...\n")
        return R(f"P-{h[p.id]}aaaa  post    item (2027-W01 2027-01-05 #1)  sha256:{h[p.id]}aaaa media:abcd1234  waiting since x\n")
    monkeypatch.setattr(cue, "_run", fake)
    out = cue.approvals("a")
    assert "## Instagram" in out and "## YouTube" in out and "## Facebook" in out
    assert out.count("ONE yes for everything above") == 1 and "3 pack(s)" in out
    members = cue.combined_members("a")
    assert [m[0] for m in members] == ["instagram", "youtube", "facebook"]


def test_generic_setup_probes(tmp_path):
    from smm_core import setup_tools
    for pid in ("postiz-channel-facebook", "drive-folders-facebook", "owner-said-ig-autoshare-off", "fb-page-token", "fb-app-review"):
        assert setup_tools.probe_fn(pid) is not None, pid


def test_sent_media_reads_every_api_log(tmp_path):
    from smm_core import approval
    ig = tmp_path / "facebook"
    (ig / "board").mkdir(parents=True)
    (ig / "board" / "approvals.csv").write_text("at,id,kind,path,sha256,media_sha256,decision,by,expires_at,why\n"
                                                "2026-12-29T10:00:00+00:00,P-x,post,pack/w/d/post_1.md,s1,clip.mp4:abc,yes,o,2026-12-31T10:00:00+00:00,\n")
    (ig / "board" / "fb_api_log.csv").write_text("time,path,sha256,kind,object_id,scheduled_at,status,note\n"
                                                 "2026-12-29T10:00:00+00:00,pack/w/d/post_1.md,s1,reel,9,2026-12-29T11:00,sent,\n")
    assert approval.sent_media(Path(ig)) == {"clip.mp4:abc": "pack/w/d/post_1.md"}


def test_publisher_thin_keeps_first_and_last():
    from smm_core import publisher
    t = [f"{h:02d}:00" for h in range(9, 23)]
    assert publisher.thin(t, 3) == ["09:00", "15:00", "22:00"] and publisher.thin(t, 99) == t and publisher.thin(t, 0) == []


class Sim:
    """A fake of the three runners that honours what CUE gives (SMM_AI_BUDGET_LEFT, SMM_AI_UNTIMED_ROOM). Every team runs
    its REAL timed AI jobs (jobs.json; by priority, then newest slot; needs-jobs count as run so they are reserved) and
    its untimed pending work (an arrival plan), and writes its runner_state like the runner (last_run/last_ok,
    ai_waiting, last_ai_run). It records every hour, so the budget invariants can be checked (V3 R5-B)."""
    TEAMS = ("instagram", "youtube", "facebook")

    def __init__(self, tmp_path, monkeypatch, per_day=40):
        import json
        from smm_core import profile
        monkeypatch.setenv("SMM_ROOT", str(tmp_path))
        write_profile(tmp_path / "accounts" / "a", platforms={q: {"enabled": True} for q in self.TEAMS})
        profile.activate(tmp_path / "accounts" / "a")
        self.tz, self.json, self.per_day = profile.TZ, json, per_day
        self.used = {q: 0 for q in self.TEAMS}
        self.pending = {q: 0 for q in self.TEAMS}
        self.hour_runs, self.stall, self.late, self.timed_ran = [], {q: 0 for q in self.TEAMS}, [], {}
        self.pf = {q: platforms.get(q) for q in self.TEAMS}
        self.st = {q: {"jobs": {}} for q in self.TEAMS}
        self.file = {q: tmp_path / "accounts" / "a" / self.pf[q].data_dir / "board" / "runner_state.json" for q in self.TEAMS}
        for f in self.file.values():
            f.parent.mkdir(parents=True, exist_ok=True)
        self.prio = {q: {j["id"]: j["priority"] for j in json.loads((self.pf[q].folder / "team" / "jobs.json").read_text())["jobs"]}
                     for q in self.TEAMS}
        self.clock = None
        self.ran_at = {}
        self.fail_once, self.asleep = set(), False
        monkeypatch.setattr(cue, "budget", self.budget)
        monkeypatch.setattr(cue, "_run", self.run)

    def budget(self, account, now=None):
        n = sum(self.used.values())
        return {"date": "x", "per_day": self.per_day, "per_tick": 3, "used": n, "by_platform": dict(self.used),
                "left": self.per_day - n}

    def run(self, p, module, args, extra_env=None, timeout=3600):
        from datetime import datetime, timedelta
        if not args or args[0] != "tick":
            return R("")                                        # a team's report: nothing in this fake
        n = int(extra_env["SMM_AI_BUDGET_LEFT"])
        room = int(extra_env.get("SMM_AI_UNTIMED_ROOM", "99"))
        q, st = p.id, self.st[p.id]
        local = self.clock.astimezone(self.tz)
        m = local.hour * 60 + local.minute
        ran = 0
        prot = cue.protected_ids(q, local.date())            # daily-update, pack, the pack's inputs (V3 L1-H1)
        st["needs_met"] = {j: True for j in prot}             # every needs-job of this fake really runs
        today = dict((jid, t) for t, jid in cue.timed_slots(q, local.date()))
        for t_, jid in sorted(cue.timed_slots(q, local.date()), key=lambda x: (0 if x[1] in prot else 1, self.prio[q].get(x[1], 9), x[0])):
            slot = local.replace(hour=t_ // 60, minute=t_ % 60, second=0, microsecond=0)
            js = st["jobs"].get(jid, {})
            deps = [d for d in (cue._job(q, jid).get("after") or []) if d in today and today[d] <= t_]
            if any(not (st["jobs"].get(d) or {}).get("last_ok") or datetime.fromisoformat(st["jobs"][d]["last_ok"]) <
                   local.replace(hour=today[d] // 60, minute=today[d] % 60, second=0, microsecond=0) for d in deps):
                st["jobs"].setdefault(jid, {}).update(waiting="waiting for an input")
                continue                                       # like the runner: a pack waits for its inputs
            last = js.get("last_ok") if jid in prot else js.get("last_run")      # a failed daily-update/pack retries
            window = jid in prot or t_ > m - 120                                  # protected: until midnight
            if t_ <= m and window and (not last or datetime.fromisoformat(last) < slot) and n > 0:
                if local - slot > timedelta(minutes=80) and jid in prot and not self.asleep:
                    self.late.append((q, local.isoformat(timespec="minutes"), jid))
                fail = (q, jid) in self.fail_once
                self.fail_once.discard((q, jid))
                st["jobs"][jid] = {"last_run": local.isoformat(), **({} if fail else {"last_ok": local.isoformat()})}
                self.ran_at.setdefault((q, local.date(), jid), local)
                if fail:
                    self.used[q] += 1
                    n -= 1
                    ran += 1
                    continue
                self.timed_ran.setdefault((q, local.date()), set()).add(jid)
                self.used[q] += 1
                n -= 1
                ran += 1
        k = min(n, room, self.pending[q])
        self.pending[q] -= k
        self.used[q] += k
        ran += k
        if ran:
            st["last_ai_run"] = local.isoformat()
        if k:
            st["last_untimed_run"] = local.isoformat()
        st["ai_waiting"] = self.pending[q]
        self.file[q].write_text(self.json.dumps(st))
        return R("OK\n")

    def day(self, day0, arrivals, off=()):
        """arrivals(team, hour) -> new untimed jobs that hour; off: hours with no tick (the PC asleep)."""
        from datetime import timedelta
        for k in self.used:
            self.used[k] = 0
        for h in range(24):
            if h in off:
                self.asleep = True
                continue
            for q in self.pending:
                self.pending[q] += arrivals(q, h)
            self.clock = day0 + timedelta(hours=h)
            before = sum(self.used.values())
            used_before = dict(self.used)
            pend_before = dict(self.pending)
            loc = self.clock.astimezone(self.tz)
            timed_left = sum(cue.reserve_ahead("a", self.pf[q], loc) + cue.timed_due("a", self.pf[q], loc) for q in self.TEAMS)
            b = self.budget("a")
            h = cue.holds(b, list(self.TEAMS), cue.day_shares(self.per_day, list(self.TEAMS)),
                          {q: cue.timed_due("a", self.pf[q], loc) for q in self.TEAMS},
                          {q: cue.reserve_ahead("a", self.pf[q], loc) for q in self.TEAMS}, loc, "a")
            held = sum(v["hold"] for v in h.values())
            cue.tick("a", now=self.clock.isoformat())
            ran = sum(self.used.values()) - before
            self.hour_runs.append((self.clock, ran, sum(pend_before.values()), self.per_day - before - held))
            for q in self.pending:                                  # fairness: a team with pending work runs (any AI
                if self.used[q] > used_before[q] or not pend_before[q]:         # run) at least every STARVE_H hours
                    self.stall[q] = 0
                elif self.per_day - before - timed_left > 0:
                    self.stall[q] += 1
                assert self.stall[q] <= cue.STARVE_H, (q, self.clock, self.pending, self.used)   # fairness: 3 h
        assert sum(self.used.values()) <= self.per_day             # absolute: no over-cap run, ever (V3 R7-M1)

    def check(self):
        for when, ran, pend, spare in self.hour_runs:
            assert ran <= 3, (when, ran)                                                # <= 3 per clock hour
            if pend and spare > 0:
                assert ran >= 1, (when, pend, spare)                                    # liveness
        assert not self.late, self.late[:5]                                             # timed jobs on time


def test_budget_invariants_under_heavy_and_spiky_demand_for_a_week(tmp_path, monkeypatch):
    """V3 R4/R5-B: all three teams run their real timed jobs; IG and YT also always have untimed work, FB a little; a
    spike of first-run work at 00:05 on day 1 and at 19-20 h. Liveness, fairness (no team waits more than STARVE_H+1
    hours with pending work while runs are left), <= 3 an hour, and the FB pack and the FB/YT daily-updates on time
    on every day of the week (Monday's timed jobs alone need more than 40)."""
    from datetime import datetime, timedelta
    sim = Sim(tmp_path, monkeypatch)
    day0 = datetime(2027, 1, 4, 0, 5, tzinfo=sim.tz)                 # a Monday: the timed jobs alone need ~54 runs
    for d in range(7):
        sim.day(day0 + timedelta(days=d), lambda q, h, d=d: (5 if (d == 0 and h == 0) else 0) + (3 if h in (19, 20) else 0)
                + (1 if q != "facebook" else (1 if h in (2, 9) else 0)))
        for q in ("youtube", "facebook"):
            want = {"daily-update"} | ({"pack"} if q == "facebook" else set())
            assert want <= sim.timed_ran.get((q, (day0 + timedelta(days=d)).date()), set()), (q, d, dict(sim.used))
    sim.check()
    assert sim.hour_runs[0][1] >= 1                                   # Monday 00:05 with 40 left: work runs


def test_budget_unscheduled_work_is_not_starved_by_reserves_at_a_small_budget(tmp_path, monkeypatch):
    """V3 R4-B: at 30 a day every team's untimed work (first runs, clips, packaging after new input) still runs."""
    from datetime import datetime, timedelta
    sim = Sim(tmp_path, monkeypatch, per_day=30)
    day0 = datetime(2027, 1, 4, 0, 5, tzinfo=sim.tz)
    for d in range(3):
        sim.day(day0 + timedelta(days=d), lambda q, h: 1 if h % 3 == 0 else 0)
    sim.check()
    assert all(sim.used[q] > 0 for q in sim.used)


def test_budget_teams_take_turns_when_all_are_busy(tmp_path, monkeypatch):
    from datetime import datetime, timedelta
    sim = Sim(tmp_path, monkeypatch)
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)                 # a Wednesday
    sim.day(day0 + timedelta(days=0), lambda q, h: 3)
    sim.check()
    assert abs(sim.used["instagram"] - sim.used["youtube"]) <= 3 and sim.used["facebook"] >= sim.used["youtube"] - 3, sim.used


def test_runner_untimed_room_comes_from_cue(monkeypatch):
    from smm_core import runner
    monkeypatch.setenv("SMM_AI_UNTIMED_ROOM", "1")
    assert runner.untimed_room() == 1
    monkeypatch.delenv("SMM_AI_UNTIMED_ROOM")
    assert runner.untimed_room() is None


def test_rotation_moves_on_by_day_too():
    from datetime import datetime, timezone
    ps = ["a", "b", "c"]
    same_hour = [cue.rotation(ps, datetime(2027, 1, d, 10, tzinfo=timezone.utc))[0] for d in (4, 5, 6)]
    assert sorted(same_hour) == ps


def test_a_second_tick_in_the_same_hour_shares_the_hours_cap(tmp_path, monkeypatch):
    """E2E 29 Dec 2026 (round 2): a rerun of the same hour's tick got a fresh 3 runs (4 in one hour)."""
    from datetime import datetime, timezone
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}, "facebook": {"enabled": True}})
    used = {"n": 0}

    def fake_budget(account, now=None):
        return {"date": "x", "per_day": 40, "per_tick": 3, "used": used["n"], "by_platform": {}, "left": 40 - used["n"]}

    def fake(p, module, args, extra_env=None, timeout=3600):
        used["n"] += min(1, int(extra_env["SMM_AI_BUDGET_LEFT"]))      # each team runs at most one job a tick
        return R("OK\n")
    monkeypatch.setattr(cue, "budget", fake_budget)
    monkeypatch.setattr(cue, "_run", fake)
    now = datetime(2027, 1, 5, 14, 5, tzinfo=timezone.utc).isoformat()
    for _ in range(3):
        cue.tick("a", now=now)
    assert used["n"] == 3
    cue.tick("a", now=datetime(2027, 1, 5, 15, 5, tzinfo=timezone.utc).isoformat())
    assert used["n"] == 6


def test_slots_of_two_teams_never_share_a_minute():
    """V3 B-M3: every computed slot sits on its team's minute lane (IG :00, FB :15, YT :30, LinkedIn :45)."""
    from smm_core import publisher
    for start, end in ((9 * 60, 22 * 60), (10 * 60, 23 * 60), (9 * 60 + 30, 21 * 60 + 10)):
        for n in (1, 3, 6, 8, 12, 16):
            lanes = {off: publisher.lane_slots(start, end, n, off) for off in (0, 15, 30, 45)}
            for off, ts in lanes.items():
                assert ts and len(ts) <= n
                assert all(start <= int(t[:2]) * 60 + int(t[3:]) <= end for t in ts), (off, ts)
                assert all((int(t[3:]) - off) % 60 in (0, publisher.LANE_SECOND) for t in ts), (off, ts)
            seen = [t for ts in lanes.values() for t in ts]
            assert len(seen) == len(set(seen)), (start, end, n)
    assert publisher.lane_slots(9 * 60, 22 * 60, 6, 0)[0] == "09:00"
    assert publisher.lane_slots(9 * 60, 22 * 60, 6, 15)[0] == "09:15"
    assert platforms.get("youtube").raw["slot_offset_min"] == 30


def test_a_crash_mid_team_never_gives_the_hour_a_fresh_cap(tmp_path, monkeypatch):
    """V3 B-M1: CUE is killed while a team runs (2 runs counted by that team, the third not started); the restart in the
    same hour gets only what is left of the hour's 3, from the teams' own counters."""
    import json
    from datetime import datetime, timezone
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}, "facebook": {"enabled": True}})
    monkeypatch.setattr(cue, "timed_due", lambda *a: 0)
    now = datetime(2027, 1, 5, 14, 5, tzinfo=timezone.utc)
    today = now.astimezone(cue.profile.TZ).date().isoformat()

    def run_and_count(p, k):
        f = tmp_path / "accounts" / "a" / p.data_dir / "board" / "runner_state.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        st = json.loads(f.read_text()) if f.exists() else {}
        st.setdefault("runs_today", {})[today] = st.get("runs_today", {}).get(today, 0) + k
        f.write_text(json.dumps(st))

    def crash(p, module, args, extra_env=None, timeout=3600):
        run_and_count(p, 2)                                   # the runner saved 2 started runs, then CUE was killed
        raise KeyboardInterrupt
    monkeypatch.setattr(cue, "_run", crash)
    try:
        cue.tick("a", now=now.isoformat())
    except KeyboardInterrupt:
        pass
    given = []

    def after(p, module, args, extra_env=None, timeout=3600):
        n = int(extra_env["SMM_AI_BUDGET_LEFT"])
        given.append(n)
        run_and_count(p, n)
        return R("OK\n")
    monkeypatch.setattr(cue, "_run", after)
    cue.tick("a", now=now.isoformat())
    cue.tick("a", now=now.isoformat())
    assert sum(given) == 1, given                             # 2 + 1 = the hour's 3, never 5


def test_runner_counts_an_ai_run_before_it_starts(monkeypatch):
    """V3 B-L2: runs_today goes up before the agent starts (a killed run is counted); a NEED gives it back."""
    import inspect
    from smm_core import runner
    src = inspect.getsource(runner._tick)
    i_count = src.find('s["runs_today"][today] += 1')
    i_run = src.find("_run_one(job, acc, s, now, fake, reason)")
    assert 0 < i_count < i_run, "the AI run must be counted (and saved) before _run_one"


def test_a_timed_job_in_its_hour_runs_before_backlog():
    """V3 B-M2: next_jobs puts P1 first, then this hour's jobs (a timed job in its slot window included), backlog last."""
    from smm_core import queue as Q
    jobs = [{"id": "backlog", "agent": "a1", "priority": 2, "status": "queued", "rank": 1, "backlog": True},
            {"id": "daily-update", "agent": "a2", "priority": 3, "status": "queued", "rank": 1, "timed": True},
            {"id": "crisis", "agent": "a3", "priority": 1, "status": "queued", "rank": 1}]
    assert [j["id"] for j in Q.next_jobs(jobs, 2)] == ["crisis", "daily-update"]
    assert [j["id"] for j in Q.next_jobs([dict(j) for j in jobs[:2]], 1)] == ["daily-update"]


def test_sleep_guard_never_trusts_a_pid_below_one(tmp_path, monkeypatch):
    """V3 B-L1: a state file with pid -1 (or 0, or junk) is 'not kept awake' (fails closed)."""
    from datetime import timedelta
    from smm_core import fileio, sleep_guard
    monkeypatch.delenv("SMM_SLEEP_GUARD_FAKE", raising=False)
    now = fileio.utcnow()
    for pid in (-1, 0, "x", 1, True, 2 ** 31, None, 3.5):
        monkeypatch.setattr(sleep_guard, "load", lambda d, pid=pid: {"pid": pid, "until": (now + timedelta(hours=3)).isoformat()})
        assert sleep_guard.awake_until(tmp_path, now) is None, pid


def test_a_missed_window_clears_due_since_and_is_reported():
    """V3 B-L3: a job whose window passed unrun loses its stale due_since and the report says it was missed."""
    import inspect
    from smm_core import runner
    src = inspect.getsource(runner._tick)
    assert 'j["missed"] = {' in src and 'j.pop("due_since")' in src
    assert "runner.missed_budget" in inspect.getsource(runner.report)


def test_no_owner_text_tells_him_to_answer_a_decision_in_free_words():
    """V3 R4: every catalogue line that tells the owner to run `smm.cue done` for a DECISION (Collab FQ-, FQ-autoshare,
    FQ-send-, YQ-send-, YQ-retry-) names a single exact word, never a quoted sentence its gate would refuse."""
    import json
    import re
    from conftest import REPO
    cat = json.loads((REPO / "02_Common_Teams" / "messages" / "catalogue.json").read_text())
    bad = []
    for key, v in cat.items():
        if not key.startswith(("fb_jobs.", "li_jobs.", "yt_jobs.send", "yt_jobs.retry")):
            continue
        for lang, txt in (v.items() if isinstance(v, dict) else []):
            for m in re.finditer(r"smm\.cue done --account \S+ \S+ (\"[^\"]*\"|\S+)", str(txt)):
                word = m.group(1).strip("\"'.,;:()")
                if word not in ("yes", "no", "posted", "resend", "drop", "retry", "<word>", "<shabd>"):
                    bad.append((key, lang, m.group(0)))
    assert not bad, bad


def test_after_a_lost_answer_nothing_is_sent_by_itself_until_the_owner_says_resend():
    """V3 R4: the engine-wide hard cap (smm_core.lost_answer.auto_blocked) used by the FB sender and the YT upload."""
    from smm_core import lost_answer as L
    assert not L.auto_blocked([{"status": "sending"}, {"status": "failed", "note": "HTTP 400 refused"}])
    rows = [{"status": "sending"}, {"status": "unsure"}, {"status": "checking"}, {"status": "failed", "note": "x"}]
    assert L.auto_blocked(rows)
    rows += [{"status": "held"}, {"status": "failed", "note": "owner (owner-chat): resend"}]
    assert not L.auto_blocked(rows)                           # his resend: one more attempt
    rows += [{"status": "sending"}, {"status": "unsure"}]
    assert L.auto_blocked(rows)
    assert L.auto_blocked([{"mode": "unsure"}, {"mode": "failed"}], "mode")


def test_monday_00_05_with_40_left_runs_first_run_work(tmp_path, monkeypatch):
    """V3 R4-B regression: with every team's real timed jobs (Monday: about 54 slots), the 00:05 tick still gives room
    for first-run and other untimed work (only jobs that will really run are reserved)."""
    from datetime import datetime
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}, "facebook": {"enabled": True}})
    from smm_core import profile
    profile.activate(tmp_path / "accounts" / "a")
    used = {"n": 0}
    by = {}
    rooms = []

    def fake_budget(account, now=None):
        return {"date": "x", "per_day": 40, "per_tick": 3, "used": used["n"], "by_platform": dict(by), "left": 40 - used["n"]}

    def fake(p, module, args, extra_env=None, timeout=3600):
        k = min(int(extra_env["SMM_AI_BUDGET_LEFT"]), int(extra_env["SMM_AI_UNTIMED_ROOM"]), 1)   # first-run work
        rooms.append(int(extra_env["SMM_AI_UNTIMED_ROOM"]))
        used["n"] += k
        by[p.id] = by.get(p.id, 0) + k
        return R("OK\n")
    monkeypatch.setattr(cue, "budget", fake_budget)
    monkeypatch.setattr(cue, "_run", fake)
    cue.tick("a", now=datetime(2027, 1, 4, 0, 5, tzinfo=profile.TZ).isoformat())
    assert used["n"] == 3 and min(rooms) > 0, rooms


def test_lane_edges_short_windows_and_explicit_times():
    """V3 R4-L4: a window under an hour still gives each lane its own minute; an explicit time on another team's lane
    minute moves forward 1-4 minutes (by lane); any other explicit time is kept."""
    from datetime import datetime
    from smm_core import publisher
    short = {off: publisher.lane_slots(20 * 60 + 10, 20 * 60 + 50, 1, off) for off in (0, 15, 30, 45)}
    assert len({v[0] for v in short.values()}) == 4, short
    tz = publisher.TZ
    fb = lambda t: publisher.snap_to_lane(datetime(2027, 1, 5, *t, tzinfo=tz), "facebook").strftime("%H:%M")  # noqa: E731
    assert [fb((19, 0)), fb((19, 15)), fb((19, 20)), fb((19, 30)), fb((19, 52))] == ["19:02", "19:15", "19:20", "19:32", "19:54"]
    yt = publisher.snap_to_lane(datetime(2027, 1, 5, 18, 0, tzinfo=tz), "youtube").strftime("%H:%M")
    assert yt == "18:03" and publisher.snap_to_lane(datetime(2027, 1, 5, 18, 30, tzinfo=tz), "youtube").strftime("%H:%M") == "18:30"


def test_any_ok_run_clears_first_run_blocked_and_the_missed_text_names_the_reason():
    import inspect
    from smm_core import runner
    src = inspect.getsource(runner._tick)
    i = src.find('if job["id"] in s["first_run_blocked"]:')
    assert i > 0 and 'reason.startswith("daily retry")' not in src[i - 60:i]
    assert '"held_for_timed"' in src and "runner.missed_" in inspect.getsource(runner.report)
    assert 'os.environ.get("SMM_AI_WHY") == "day_cap"' in src           # V3 R5-L1: the cause CUE passed, not always hour_cap
    from smm_core import cue
    assert '"SMM_AI_WHY": why' in inspect.getsource(cue.tick)


def test_the_attempt_ledger_is_the_second_record(tmp_path):
    """V3 R5-M1: start/sent/refused/lost; a start with no result or a lost answer is 'unknown' (held), never 'not sent';
    a clean refusal may be retried; the owner's resend or the system's own take-back opens exactly one more."""
    from smm_core import lost_answer as L
    d = tmp_path
    assert L.ledger_state(d, "k") == "" and L.may_send(d, "k")
    L.record(d, "k", "s", "start")
    assert L.ledger_state(d, "k") == "unknown" and not L.may_send(d, "k")      # a crash mid-call, or the log was lost
    L.record(d, "k", "s", "refused")
    assert L.ledger_state(d, "k") == "refused" and L.may_send(d, "k")
    L.record(d, "k", "s", "start")
    L.record(d, "k", "s", "lost")
    assert L.ledger_state(d, "k") == "unknown"
    L.record(d, "k", "owner", "owner_resend")
    assert L.may_send(d, "k")
    L.record(d, "k", "s", "start")
    L.record(d, "k", "s", "sent")
    assert L.ledger_state(d, "k") == "sent" and not L.may_send(d, "k")
    L.record(d, "k", "postiz", "taken_back")
    assert L.may_send(d, "k")
    from smm_core import runner
    assert "board/send_attempts.csv" in runner.PROTECTED


def test_daily_share_is_fair_with_uneven_demand(tmp_path, monkeypatch):
    """RESTORED (VERIFY_FB M6, V3 R5-M1; same strength as round 4): IG wants 3 untimed runs every hour all day, YT and
    FB only from 14:00 (clips after an episode). The quiet teams still get at least 8 each, within 2 of each other."""
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    sim.day(datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz), lambda q, h: 3 if q == "instagram" or h >= 14 else 0)
    sim.check()
    timed = {q: len([1 for k, v in sim.timed_ran.items() if k[0] == q for _ in v]) for q in sim.used}
    untimed = {q: sim.used[q] - timed[q] for q in sim.used}
    assert sim.used["youtube"] >= 8 and sim.used["facebook"] >= 8, sim.used                       # round-4 strength
    assert untimed["youtube"] >= 3 and untimed["facebook"] >= 3 and abs(untimed["youtube"] - untimed["facebook"]) <= 2, (untimed, sim.used)


def test_a_due_daily_update_beats_every_unprotected_job_after_a_wake(tmp_path, monkeypatch):
    """V3 R6-M1: the PC sleeps 20:05-22:59 and wakes at 23:05: FB's 20:45 and YT's 20:30 daily-updates (and IG's
    20:00) are still due; they run in the 23:05 tick, before IG's news-brief or anything else, never the next day."""
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)
    sim.day(day0, lambda q, h: 2, off=(20, 21, 22))
    for q in ("instagram", "youtube", "facebook"):
        assert "daily-update" in sim.timed_ran.get((q, day0.date()), set()), (q, sim.used)


def test_a_failed_daily_update_keeps_its_reservation_for_the_retry(tmp_path, monkeypatch):
    """V3 R6-L1/R7-B: FB's daily-update fails at 21:05: its retry gets the next free run that day (moderate demand);
    under heavy demand with no run left it is told in CUE's report. Never over the caps, never silently tomorrow."""
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch, per_day=50)              # the teams' timed jobs alone use about 40 on a Wednesday
    sim.fail_once.add(("facebook", "daily-update"))
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)
    sim.day(day0, lambda q, h: 1 if h in (3, 9) else 0)        # a little untimed work: runs are left in the evening
    st = sim.st["facebook"]["jobs"]["daily-update"]
    assert st.get("last_ok", "").startswith("2027-01-06"), st
    sim.check()


def test_a_failed_daily_update_with_no_run_left_is_reported(tmp_path, monkeypatch):
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    sim.fail_once.add(("facebook", "daily-update"))
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)
    sim.day(day0, lambda q, h: 3)
    assert sum(sim.used.values()) <= 40                       # the caps are absolute (R7-M1: no over-cap run)
    st = sim.st["facebook"]["jobs"]["daily-update"]
    if not st.get("last_ok", "").startswith("2027-01-06"):
        late = datetime(2027, 1, 6, 23, 30, tzinfo=sim.tz)
        assert cue.protected_not_done("a", platforms.get("facebook"), late) == [(20 * 60 + 45, "daily-update")]


ALL_MODES = {   # every mode/status any sender writes, and whether the post (or its media) is taken (V3 R7-2)
    "queue": True, "published": True, "sending": True, "audit_locked": True, "unsure": True, "checking": True,
    "held": True, "lost": True, "owner_posted": True, "late": True, "sent": True, "owner_resend": True,
    "failed": False, "failed_final": False, "rejected": False, "error": False, "withdrawn": False, "cancelled": False,
    "missed": False, "jit": False, "dropped": False, "owner_dropped": False, "quota_wait": False, "dry-run": False,
}


def test_one_shared_taken_list_for_every_mode_and_every_caller(tmp_path):
    """V3 R7-2: every 'already sent?' check uses smm_core.modes; a lost Postiz create or an owner-confirmed post
    blocks a rewrite with the same media, and takes its slot."""
    import inspect
    import re
    from smm_core import approval, modes, publisher, runner
    for m, want in ALL_MODES.items():
        row = {"status": m} if m == "sent" else {"mode": m}
        assert modes.taken(row) is want, m
    assert modes.taken({"mode": "dry-run"}, dry=True)
    callers = {"approval.sent_media": inspect.getsource(approval.sent_media), "publisher.taken_slots": inspect.getsource(publisher.taken_slots),
               "runner.report": inspect.getsource(runner.report)}
    for name, src in callers.items():
        assert "modes.taken" in src, name
        assert not re.search(r'\("queue", "published"', src), name           # no private list left
    ig = tmp_path / "instagram"
    (ig / "board").mkdir(parents=True)
    (ig / "board" / "approvals.csv").write_text("at,id,kind,path,sha256,media_sha256,decision,by,expires_at,why\n"
                                                "2026-12-29T10:00:00+00:00,P-x,post,pack/w/d/post_1.md,s1,clip.mp4:abc,yes,o,2026-12-31T10:00:00+00:00,\n")
    for m in ("lost", "owner_posted", "held", "unsure"):
        (ig / "board" / "published.csv").write_text("time,path,sha256,mode,scheduled_at,postiz_post_id,note\n"
                                                    f"2026-12-29T10:00:00+00:00,pack/w/d/post_1.md,s1,{m},2026-12-29T19:00+05:30,,\n")
        assert approval.sent_media(Path(ig)) == {"clip.mp4:abc": "pack/w/d/post_1.md"}, m    # a rewrite is refused
    for m in ("failed", "owner_dropped", "withdrawn"):
        (ig / "board" / "published.csv").write_text("time,path,sha256,mode,scheduled_at,postiz_post_id,note\n"
                                                    f"2026-12-29T10:00:00+00:00,pack/w/d/post_1.md,s1,{m},2026-12-29T19:00+05:30,,\n")
        assert approval.sent_media(Path(ig)) == {}, m


def test_the_caps_are_absolute_even_for_a_due_daily_update(tmp_path, monkeypatch):
    """V3 R7-M1 (B's overcap probe): the day is at 40/40 and every team's daily-update is due: nothing runs (no
    over-cap exception any more); with 1 run left in the day only one runs; never more than 3 in the hour."""
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    sim.used.update({"instagram": 14, "youtube": 13, "facebook": 13})
    sim.clock = datetime(2027, 1, 6, 21, 5, tzinfo=sim.tz)
    cue.tick("a", now=sim.clock.isoformat())
    assert sum(sim.used.values()) == 40
    sim.used["facebook"] = 12
    cue.tick("a", now=sim.clock.isoformat())
    assert sum(sim.used.values()) == 40
    import inspect
    assert "overcap" not in inspect.getsource(cue)


def test_a_skipped_pack_is_no_longer_due(tmp_path, monkeypatch):
    """V3 R7-1: a pack that did not run because its input was unchanged (or it waits for packaging) is settled for
    the day: no fixed run, no day reserve, no protected lane; a failed one is still due."""
    import json
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    fb = platforms.get("facebook")
    local = datetime(2027, 1, 6, 17, 5, tzinfo=sim.tz)
    f = sim.file["facebook"]
    f.write_text(json.dumps({"jobs": {"pack": {"settled_at": local.isoformat(), "settled_why": "input unchanged"}}}))
    assert cue.protected_open("a", fb, local) == (1, 0)                  # the daily-update ahead only
    assert cue.protected_due_slots("a", [fb], local) == []
    f.write_text(json.dumps({"jobs": {"pack": {"settled_at": local.isoformat(), "status": "failed", "last_run": local.isoformat()}}}))
    assert cue.protected_open("a", fb, local) == (1, 1)
    import inspect
    from smm_core import runner
    assert 'j["settled_at"] = now.isoformat()' in inspect.getsource(runner._tick)


def test_a_failed_daily_update_with_no_run_left_is_told_that_evening_and_shown_late_next_day(tmp_path, monkeypatch):
    """V3 R8-M1 (B's 28 Dec case): FB's 21:05 daily-update fails and the day is at its cap: CUE's report that evening
    names it (which team, why, when it runs); the next day's catch-up is shown as late from that date."""
    import json
    from datetime import datetime, timedelta
    sim = Sim(tmp_path, monkeypatch)
    sim.fail_once.add(("facebook", "daily-update"))
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)
    sim.day(day0, lambda q, h: 3)
    st = sim.st["facebook"]["jobs"]["daily-update"]
    assert not st.get("last_ok", "").startswith("2027-01-06")
    st["status"] = "failed"
    sim.file["facebook"].write_text(json.dumps(sim.st["facebook"]))
    rep = cue.report("a", now=datetime(2027, 1, 6, 21, 10, tzinfo=sim.tz).isoformat())
    assert "Facebook daily-update (20:45) could not finish today" in rep and "2027-01-07" in rep, rep
    st.update(last_ok=(day0 + timedelta(days=1)).isoformat(), prev_ok=(day0 - timedelta(days=1, hours=-21)).isoformat(), status="ok")
    sim.file["facebook"].write_text(json.dumps(sim.st["facebook"]))
    rep2 = cue.report("a", now=datetime(2027, 1, 7, 9, 0, tzinfo=sim.tz).isoformat())
    assert "Facebook daily-update: late from 2027-01-06" in rep2, rep2


def test_a_settled_pack_that_becomes_due_again_regains_its_run(tmp_path, monkeypatch):
    """V3 R8-2: the pack settled at 16:05 (waiting for packaging); packaging ends OK at 17:05 (new media): due again."""
    import json
    from datetime import datetime
    sim = Sim(tmp_path, monkeypatch)
    fb = platforms.get("facebook")
    t1 = datetime(2027, 1, 6, 16, 20, tzinfo=sim.tz)
    sim.file["facebook"].write_text(json.dumps({"jobs": {"pack": {"settled_at": t1.isoformat(), "settled_why": "waiting for packaging"}}}))
    assert cue.protected_open("a", fb, datetime(2027, 1, 6, 17, 5, tzinfo=sim.tz))[1] == 0
    sim.file["facebook"].write_text(json.dumps({"jobs": {"pack": {"settled_at": t1.isoformat()},
                                                         "packaging": {"last_ok": datetime(2027, 1, 6, 17, 5, tzinfo=sim.tz).isoformat()}}}))
    assert cue.protected_open("a", fb, datetime(2027, 1, 6, 18, 5, tzinfo=sim.tz))[1] == 1
