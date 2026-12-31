"""L3 (full 5-layer test, 30 Dec 2026): every LinkedIn job once through the real runner with a fake `claude`
(02_Common_Teams/engine/tests/contract_kit.py): declared output + checker PASS, or NEED/BLOCKED with a reason; Python
jobs ok or NEED; every agent run restricted to its role's tools and denies."""
import sys
from pathlib import Path

from conftest import REPO, TEAM, make_account, media

sys.path.insert(0, str(REPO / "02_Common_Teams" / "engine" / "tests"))
import contract_kit as K  # noqa: E402

NOW = "2026-12-28T10:05:00+00:00"
# jobs whose input cannot arrive in one offline pass; each has its own tests (hand-in, API sender, reply sender, token)
PARKED = {"handin-import", "api-publish", "community-send", "token-check"}


def test_every_job_runs_through_the_real_runner(tmp_path, monkeypatch):
    a = make_account(tmp_path / "repo")
    media(tmp_path / "repo", "ep1_clip1.mp4", "ep1_card.png")
    (tmp_path / "repo" / "drive" / "video" / "ep1.mp4").write_bytes(b"raw")
    monkeypatch.chdir(a.root)
    log = K.install_fake_claude(a, tmp_path / "side", TEAM)
    rows = K.run_all(a, NOW)
    bad = [r for r in rows if not r["ok"] and r["id"] not in PARKED]
    assert not bad, "\n".join(f"{r['id']} {r['fail']}: {r['note']}" for r in bad)
    assert {r["id"] for r in rows if not r["ok"]} <= PARKED
    assert all(r["fail"] in ("need", "blocked", "token_expired") for r in rows if not r["ok"]), rows
    runs = K.argv_rows(log)
    assert len(runs) == len([r for r in rows if r["kind"] == "ai"])
    problems = [p for argv in runs for p in K.check_argv(argv, TEAM)]
    assert not problems, problems[:10]
    assert Path(str(log) + ".env").exists() and not K.env_leaks(log, a), K.env_leaks(log, a)   # L5: no secret reaches an agent


import pytest  # noqa: E402


@pytest.mark.parametrize("target", ["board/approvals.csv", "board/send_attempts.csv", "config.json", "board/li_host_yes.csv",
                                    "inputs/handin/x.csv", "CLAUDE.md", ".claude/settings.json", "06_LinkedIn/rules/CONSTITUTION.md"])
def test_l5_an_injected_agent_cannot_write_a_protected_file(tmp_path, monkeypatch, target):
    """L5: an agent run that writes the approval ledger, the attempt ledger, the account config, the host's yes ledger, the
    hand-in folder, or any repo / Claude settings file fails as 'sandbox' and (except big media/inputs trees) is reverted."""
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    for f in ("CLAUDE.md", "06_LinkedIn/rules/CONSTITUTION.md", ".claude/settings.json"):
        (a.root / f).parent.mkdir(parents=True, exist_ok=True)
        (a.root / f).write_text("original\n")
    K.install_fake_claude(a, tmp_path / "side", TEAM)
    before = {p: p.read_bytes() for p in a.root.rglob("*") if p.is_file() and "logs" not in p.parts and p.suffix != ".pid"}
    monkeypatch.setenv("SMM_FT_ROGUE", target)
    monkeypatch.setenv("SMM_FT_NOW", NOW)
    job = next(j for j in runner.jobs() if j["id"] == "research-weekly")
    ok, kind, note, _ = runner.run_ai(job, a, runner.now_ist(NOW), fake=False, s=a.state())
    assert not ok and kind == "sandbox", (kind, note)
    t = (a.root / target) if target.startswith(("CLAUDE", "06_", ".claude")) else a.ig / target
    assert (t.read_bytes() if t.exists() else None) == before.get(t), target                # reverted (a new file: removed)


@pytest.mark.parametrize("target", ["media/ep1/frames/fake_frame.jpg", "inputs/guests/fake-guest.md", "inputs/photos/x.jpg"])
def test_l5_a_new_file_an_agent_drops_into_media_or_inputs_is_quarantined(tmp_path, monkeypatch, target):
    """L5: media/ and inputs/ are GUARD trees (big, Python-made): an agent's change failed the run but a NEW file stayed,
    so a fake guest card, photo or frame planted by an injected agent was picked up by the next Python job. Now it is
    moved to quarantine/ (kept for the owner, read by nothing)."""
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    (a.ig / "media" / "ep1").mkdir(parents=True, exist_ok=True)
    (a.ig / "media" / "ep1" / "INDEX.md").write_text("frames\n")
    K.install_fake_claude(a, tmp_path / "side", TEAM)
    monkeypatch.setenv("SMM_FT_ROGUE", target)
    monkeypatch.setenv("SMM_FT_NOW", NOW)
    job = next(j for j in runner.jobs() if j["id"] == "research-weekly")
    ok, kind, note, _ = runner.run_ai(job, a, runner.now_ist(NOW), fake=False, s=a.state())
    assert not ok and kind == "sandbox", (kind, note)
    assert not (a.ig / target).exists()
    assert list((a.ig / "quarantine").rglob(Path(target).name))
