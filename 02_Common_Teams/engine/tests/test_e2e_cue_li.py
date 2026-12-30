"""The LinkedIn team (D-37) wired into the engine and CUE with Instagram, YouTube and Facebook: built and discovered, one
combined CPK over four teams' packs, the four minute lanes, and the one budget rule (D-36) over 14 days with four
teams' real timed jobs: <= 3 AI runs a clock hour and <= 40 a day (absolute), every daily-update and pack on time,
liveness and fairness."""
from datetime import datetime, timedelta

from conftest import write_profile
from test_e2e_cue_fb import R, Sim

from smm_core import cue, platforms

FOUR = ("instagram", "youtube", "facebook", "linkedin")


class Sim4(Sim):
    TEAMS = FOUR


def test_linkedin_is_built_with_its_lane_and_two_postiz_providers():
    assert [p.id for p in platforms.built()][:4] == list(FOUR)
    li = platforms.get("linkedin")
    assert li.raw["slot_offset_min"] == 45 and li.raw["postiz"]["providers"] == {"host": "linkedin", "page": "linkedin-page"}
    assert (20 * 60 + 50, "daily-update") in cue.timed_slots("linkedin", datetime(2027, 1, 5).date())


def test_one_cpk_over_four_teams(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", approval_mode="pack", platforms={q: {"enabled": True} for q in FOUR})
    h = {"instagram": "11111111", "youtube": "22222222", "facebook": "33333333", "linkedin": "44444444"}

    def fake(p, module, args, extra_env=None, timeout=3600):
        if "--pack" in args:
            return R(f"Pack PK-2027-01-05-{h[p.id]} (2 post(s), 2027-01-05). The owner's one yes covers ...\n")
        return R(f"P-{h[p.id]}aaaa  post    item (2027-W01 2027-01-05 #1)  sha256:{h[p.id]}aaaa media:abcd1234  waiting since x\n")
    monkeypatch.setattr(cue, "_run", fake)
    out = cue.approvals("a")
    assert "## LinkedIn" in out and out.count("ONE yes for everything above") == 1 and "4 pack(s)" in out
    assert [m[0] for m in cue.combined_members("a")] == list(FOUR)


def test_four_lanes_never_share_a_minute():
    from smm_core import publisher
    lanes = {q: set(publisher.lane_slots(9 * 60, 22 * 60, n, publisher.slot_offset(q))) for q in FOUR for n in (3, 16)}
    seen = {}
    for q in FOUR:
        for n in (1, 3, 6, 16):
            for t in publisher.lane_slots(9 * 60, 22 * 60, n, publisher.slot_offset(q)):
                assert seen.setdefault(t, q) == q, (t, q, seen[t])
    assert all(t.endswith((":45", ":52")) for t in publisher.lane_slots(9 * 60, 22 * 60, 16, publisher.slot_offset("linkedin")))
    assert lanes


def test_fourteen_days_four_teams_caps_on_time_and_fair(tmp_path, monkeypatch):
    """14 days from a Monday: real timed jobs of all four teams, untimed work every hour for IG and YT, spikes at 19-20 h,
    first-run work on day 1, a sleep (no ticks 01:00-07:00 on day 6). Absolute caps, every daily-update and pack on
    its day, liveness, fairness (STARVE_H)."""
    sim = Sim4(tmp_path, monkeypatch)
    day0 = datetime(2027, 1, 4, 0, 5, tzinfo=sim.tz)
    for d in range(14):
        off = set(range(1, 7)) if d == 5 else set()
        sim.day(day0 + timedelta(days=d), lambda q, h, d=d: (4 if (d == 0 and h == 0) else 0) + (2 if h in (19, 20) else 0)
                + (1 if q in ("instagram", "youtube") else (1 if h in (3, 10, 15) else 0)), off=off)
        sim.asleep = False
        for q in ("youtube", "facebook", "linkedin"):
            want = {"daily-update"} | ({"pack"} if q in ("facebook", "linkedin") else set())
            assert want <= sim.timed_ran.get((q, (day0 + timedelta(days=d)).date()), set()), (q, d, dict(sim.used))
    sim.check()
    assert all(sim.used[q] > 0 for q in FOUR)
