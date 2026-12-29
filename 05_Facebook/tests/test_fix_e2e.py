"""Regressions from the IG + YT + FB headless E2E (29 Dec 2026, /tmp/FB_BUILD.md)."""
from conftest import make_account
from fb import fb_jobs, community
from smm_core import fileio, runner


def test_dry_run_comment_drafts_reach_a_new_item_behind_many_handled_ones(tmp_path):
    """E2E: the fixture looked only at the first 40 collected items, all handled already, wrote a file with no blocks,
    and the comments job looped on community_check."""
    a = make_account(tmp_path)
    rows = [{"item": f"old{i}", "source": "comment", "target": f"old{i}", "received": "2026-12-29T08:00:00+00:00", "thread": "p", "text": "x"}
            for i in range(45)]
    rows.append({"item": "new1", "source": "comment", "target": "new1", "received": "2026-12-29T09:00:00+00:00", "thread": "p", "text": "q?"})
    fileio.write_rows(a.ig / "community" / "items_seen.csv", community.SEEN_FIELDS, rows)
    fileio.write_rows(a.ig / "community" / "sent.csv", community.SENT_FIELDS,
                      [{"time": "x", "item": f"old{i}", "kind": "comment_reply", "sha256": f"s{i}", "status": "sent", "result": ""} for i in range(45)])
    job = {j["id"]: j for j in runner.jobs()}["comments"]
    out = a.ig / "community" / "FB_comment-drafts_2026-12-29_1115.md"
    fb_jobs.fake_output(job, a, out, runner.now_ist("2026-12-29T11:20:00+00:00"))
    assert "## item new1" in out.read_text() and community.check_file(out) == []


def test_three_teams_get_fair_shares_of_the_tick(tmp_path, monkeypatch):
    """E2E: with Instagram and YouTube first, Facebook got no AI run on day one (now shares + an hourly rotation)."""
    from smm_core import cue
    import datetime as dt
    teams = ["a", "b", "c"]
    firsts = {cue.rotation(teams, dt.datetime(2027, 1, 4, h, tzinfo=dt.timezone.utc))[0] for h in range(3)}
    assert firsts == set(teams)
