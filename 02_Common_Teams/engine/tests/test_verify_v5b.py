"""V3 R5-B probe (copied in as a regression test): late untimed demand gets a fair part."""
from datetime import datetime
from test_e2e_cue_fb import Sim

def test_late_untimed_demand_gets_a_fair_part(tmp_path, monkeypatch):
    """VERIFY_FB M6 scenario: IG wants runs all day from 00:00; YT and FB only from 14:00 (untimed: clips after an episode)."""
    sim = Sim(tmp_path, monkeypatch)
    day0 = datetime(2027, 1, 6, 0, 5, tzinfo=sim.tz)          # Wednesday
    sim.day(day0, lambda q, h: 3 if q == "instagram" else (3 if h >= 14 else 0))
    sim.check()
    assert sim.used["youtube"] >= 8 and sim.used["facebook"] >= 8, sim.used
