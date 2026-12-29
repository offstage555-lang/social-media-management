"""CUE coordinates YouTube with the other teams: one platform list, one report, one approval list, one tick budget."""
import json

from conftest import PROFILE, make_account
from test_uploads import pack_post


def test_cue_sees_youtube_next_to_instagram(tmp_path):
    from smm_core import cue
    p = json.loads(json.dumps(PROFILE))
    p["platforms"]["instagram"] = {"enabled": True, "handle": "@testcast", "account_type": "Business"}
    a = make_account(tmp_path, prof=p)
    assert [x.id for x in cue.team(a.name)] == ["instagram", "youtube"]


def test_one_report_one_approval_list_one_tick(tmp_path, monkeypatch):
    from smm_core import cue
    a = make_account(tmp_path)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    pack_post(a, at="")
    rc = cue.tick(a.name, fake=True, now="2026-12-28T10:05:00+00:00")
    assert rc == 0
    from smm_core import fileio
    b = cue.budget(a.name, fileio.parse_time("2026-12-28T10:05:00+00:00"))     # the tick's own clock, never the wall clock
    assert b["by_platform"]["youtube"] >= 1 and b["used"] <= b["per_tick"]
    rep = cue.report(a.name, now="2026-12-28T11:00:00+00:00")
    assert "YouTube" in rep.split("\n", 2)[1] and "### YouTube" in rep
    ap = cue.approvals(a.name, now="2026-12-29T10:00:00+00:00")
    assert "## YouTube" in ap and "P-" in ap
