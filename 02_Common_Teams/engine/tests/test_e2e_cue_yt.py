"""Regressions from the combined CUE -> Instagram + YouTube E2E of 29 Dec 2026 (/tmp/E2E_CUE_IG_YT.md)."""
import subprocess

from conftest import write_profile

from smm_core import cloud, cue, platforms


class R:
    def __init__(self, out="", rc=0):
        self.stdout, self.stderr, self.returncode = out, "", rc


def _two(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}}, approval_mode="pack")


def test_one_yes_line_covers_every_platforms_pack(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)

    def fake(p, module, args, extra_env=None, timeout=3600):
        h = "11111111" if p.id == "instagram" else "22222222"
        if "--pack" in args:
            return R(f"Pack PK-2027-01-05-{h} (2 post(s), 2027-01-05). The owner's one yes covers ...\n")
        return R(f"P-{h}aaaa  post    item (2027-W01 2027-01-05 #1)  sha256:{h}aaaa  waiting since x\n")
    monkeypatch.setattr(cue, "_run", fake)
    out = cue.approvals("a")
    assert "## Instagram" in out and "## YouTube" in out
    assert out.count("ONE yes for everything above") == 1          # D-32: one combined id, not a list of team ids
    assert "decide --account a yes CPK-" in out and "2 pack(s)" in out


def test_decide_routes_the_owners_words_to_the_team_that_has_the_item(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)
    calls = []

    def fake(p, module, args, extra_env=None, timeout=3600):
        calls.append((p.id, args))
        if args[2] == "show":
            return R("ok", 0 if (p.id == "youtube" and args[3] == "P-yt0000000000") else 1)
        if args[2] == "list" and "--pack" in args:
            return R("Pack PK-2027-01-05-22222222 (1 post(s)" if p.id == "youtube" else "Pack PK-2027-01-05-11111111 (1 post(s)")
        return R("APPROVED")
    monkeypatch.setattr(cue, "_run", fake)
    rc, out = cue.decide("a", "no", "P-yt0000000000", why="title too long")
    assert rc == 0 and "[YouTube]" in out
    sent = [c for c in calls if c[1][2] == "no"]
    assert sent == [("youtube", ["--account", "a", "no", "P-yt0000000000", "--by", "owner-chat", "--why", "title too long"])]
    rc, out = cue.decide("a", "yes", packs="PK-2027-01-05-11111111,PK-2027-01-05-22222222")
    yes = [(c[0], c[1][3:5]) for c in calls if c[1][2] == "yes"]
    assert yes == [("instagram", ["--pack", "PK-2027-01-05-11111111"]), ("youtube", ["--pack", "PK-2027-01-05-22222222"])]
    rc, out = cue.decide("a", "yes", "P-nowhere00000")
    assert rc == 1 and "in no platform's list" in out


def test_a_hanging_team_does_not_stop_the_other(tmp_path, monkeypatch, capsys):
    _two(tmp_path, monkeypatch)
    ran = []

    def fake(p, module, args, extra_env=None, timeout=3600):
        ran.append(p.id)
        if p.id == "instagram":
            raise subprocess.TimeoutExpired("runner", timeout)
        return R("OK   x\n")
    monkeypatch.setattr(cue, "_run", fake)
    assert cue.tick("a") == 1
    assert sorted(ran) == ["instagram", "youtube"] and "[Instagram] tick FAILED: TimeoutExpired" in capsys.readouterr().out   # order rotates hourly


def test_cloud_knows_the_youtube_secrets_and_each_teams_update_note(tmp_path, monkeypatch):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "YOUTUBE_API_KEY"):
        assert k in cloud.SECRET_ENV
    monkeypatch.setenv("SMM_PLATFORM", "youtube")
    cloud.note_secret_update(tmp_path / "a", ["YT_REFRESH_TOKEN"], "refreshed", environ={})
    assert (tmp_path / "a" / "youtube" / "board" / "secret_update_needed.json").exists()
    assert not (tmp_path / "a" / "instagram").exists()


def test_youtube_is_built_and_ticked_by_cue():
    from smm_core import host
    assert "youtube" in [p.id for p in platforms.built()]
    assert host.tick_args("a", py="x")[2] == "smm.cue"


def test_combined_report_shows_an_account_level_to_do_once(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)
    rep = "## Done\n- x\n## To do\n- You: Still to fill in: 90-day goal\n- {own}\n## How it happens\n- y\n## Problems\n- none\n"
    monkeypatch.setattr(cue, "_run", lambda p, m, a, *x, **k: R(rep.format(own=f"{p.name} own step")))
    monkeypatch.setattr(cue, "budget", lambda *a, **k: {"used": 0, "per_day": 40, "per_tick": 3, "left": 40})
    out = cue.report("a")
    assert out.count("90-day goal") == 1 and "Instagram own step" in out and "YouTube own step" in out


def test_onboarding_asks_the_90_day_goal_once_for_every_team():
    import json
    from conftest import REPO
    qs = {q["id"]: q for q in json.loads((REPO / "02_Common_Teams/onboarding/questions.json").read_text())["questions"]}
    assert qs["goal_90d"]["required"] and qs["goal_90d"]["platform"] == "all"
    for pid in ("yt_sender", "yt_long_slot", "yt_default_privacy", "yt_channel_id"):
        assert qs[pid]["platform"] == "youtube"
    for pf in platforms.built():
        from smm_core import runner
        m = runner._static_value(pf, pf.hooks["jobs"], "PROFILE_FROM_CONFIG")
        assert "goal_90d" in m.values(), pf.id


def test_approve_now_is_the_same_instant_whatever_the_machine_zone(tmp_path, monkeypatch):
    """E2E 29 Dec 2026: --now was parsed before the account's zone was active, so on an IST machine a London account's
    yes was stored 5:30 h late (21:05 UTC became 02:35 UTC)."""
    import os
    import sys
    from pathlib import Path
    from conftest import ENGINE
    root = tmp_path
    write_profile(root / "accounts" / "a", platforms={"instagram": {"enabled": True}}, timezone="Europe/London")
    plan = root / "accounts" / "a" / "instagram" / "plans" / "IG_plan_2026-12-27.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("# Weekly plan\n")
    rev = root / "accounts" / "a" / "instagram" / "checks" / "IG_plan_review_2026-12-27.md"
    rev.parent.mkdir(parents=True)
    rev.write_text("Verdict: PASS\n")
    from smm_core import approval
    env = dict(os.environ, SMM_ROOT=str(root), TZ="Asia/Kolkata", SMM_TZ="Asia/Kolkata", SMM_PLATFORM="instagram")
    r = subprocess.run([sys.executable, "-m", "smm_core.approve", "--account", "a", "list", "--now", "2026-12-28T21:05:00+00:00"],
                       cwd=str(ENGINE), env=env, capture_output=True, text=True)
    iid = next((ln.split()[0] for ln in r.stdout.splitlines() if " plan " in ln), None)
    assert iid, r.stdout + r.stderr
    r = subprocess.run([sys.executable, "-m", "smm_core.approve", "--account", "a", "yes", iid, "--now", "2026-12-28T21:05:00+00:00"],
                       cwd=str(ENGINE), env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    row = approval.rows(Path(root / "accounts" / "a" / "instagram"))[-1]
    assert row["at"].startswith("2026-12-28T21:05"), row["at"]
