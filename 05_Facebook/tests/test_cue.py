"""CUE coordinates Facebook with Instagram and YouTube: one platform list, one report, ONE combined approval id (D-32)
over every team's pack, one shared AI budget per tick, and one team that breaks never stops the others."""
import json
import subprocess

from conftest import PROFILE, make_account
from fbtest import pack_post
from smm_core import approval, cue, fileio

NOW = "2026-12-29T10:00:00+00:00"


def three(tmp_path, monkeypatch):
    p = json.loads(json.dumps(PROFILE))
    p["platforms"]["instagram"] = {"enabled": True, "handle": "@testcast", "account_type": "Business"}
    p["platforms"]["youtube"] = {"enabled": True, "channel_name": "Testcast", "sender": "postiz"}
    a = make_account(tmp_path, prof=p)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    return a


def test_cue_sees_facebook_after_instagram_and_youtube(tmp_path, monkeypatch):
    a = three(tmp_path, monkeypatch)
    assert [x.id for x in cue.team(a.name)] == ["instagram", "youtube", "facebook"]
    assert "Facebook" not in cue.not_built(a.name)


def test_one_combined_cpk_covers_the_facebook_pack_and_records_each_post(tmp_path, monkeypatch):
    a = three(tmp_path, monkeypatch)
    pack_post(a, "reel", n=1)
    pack_post(a, "text", n=2)
    out = cue.approvals(a.name, now=NOW)
    assert "## Instagram" in out and "## YouTube" in out and "## Facebook" in out
    cid = next(w for w in out.split() if w.startswith("CPK-"))
    rc, res = cue.decide(a.name, "yes", cid, now=NOW)
    assert rc == 0, res
    yes = [r for r in approval.rows(a.ig) if r["kind"] == "post" and r["decision"] == "yes"]
    assert len(yes) == 2 and all("pack PK-" in r["why"] for r in yes)
    log = fileio.read_rows(a.dir / "board" / "cue_packs.csv")
    assert [r["event"] for r in log][-1] == "yes" and "facebook:PK-" in log[-1]["members"]


def test_a_changed_post_changes_the_cpk_and_nothing_is_recorded(tmp_path, monkeypatch):
    a = three(tmp_path, monkeypatch)
    f = pack_post(a, "reel", n=1)
    cid = next(w for w in cue.approvals(a.name, now=NOW).split() if w.startswith("CPK-"))
    f.write_text(f.read_text().replace("Which onboarding step", "What onboarding step"))
    from fbtest import review
    review(a)
    rc, _ = cue.decide(a.name, "yes", cid, now=NOW)
    assert rc == 1 and not [r for r in approval.rows(a.ig) if r["decision"] == "yes"]


def test_the_shared_budget_and_a_broken_team_does_not_stop_the_others(tmp_path, monkeypatch, capsys):
    a = three(tmp_path, monkeypatch)
    ran = []

    class R:
        stdout, stderr, returncode = "OK\n", "", 0

    def fake(p, module, args, extra_env=None, timeout=3600):
        ran.append((p.id, (extra_env or {}).get("SMM_AI_BUDGET_LEFT")))
        if p.id == "youtube":
            raise subprocess.TimeoutExpired("runner", timeout)
        return R()
    monkeypatch.setattr(cue, "_run", fake)
    assert cue.tick(a.name) == 1
    assert sorted(x[0] for x in ran) == ["facebook", "instagram", "youtube"]                 # the order rotates every hour
    assert all(int(x[1]) <= 3 for x in ran)
    assert "[YouTube] tick FAILED" in capsys.readouterr().out


def test_real_tick_through_cue_keeps_the_budget(tmp_path, monkeypatch):
    p = json.loads(json.dumps(PROFILE))
    a = make_account(tmp_path, prof=p)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    assert cue.tick(a.name, fake=True, now="2026-12-28T10:20:00+00:00") == 0
    b = cue.budget(a.name, fileio.parse_time("2026-12-28T10:20:00+00:00"))
    assert b["by_platform"]["facebook"] >= 1 and b["used"] <= b["per_tick"]
    rep = cue.report(a.name, now="2026-12-28T11:00:00+00:00")
    assert "Facebook" in rep.split("\n", 2)[1] and "### Facebook" in rep
