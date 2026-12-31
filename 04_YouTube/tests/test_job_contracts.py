"""L3 (full 5-layer test, 30 Dec 2026): every YouTube job once through the real runner with a fake `claude`
(02_Common_Teams/engine/tests/contract_kit.py): declared output + checker PASS, or NEED/BLOCKED with a reason; Python
jobs ok or NEED; every agent run restricted to its role's tools and denies."""
import sys
from pathlib import Path

from conftest import REPO, TEAM, make_account, media

sys.path.insert(0, str(REPO / "02_Common_Teams" / "engine" / "tests"))
import contract_kit as K  # noqa: E402

NOW = "2026-12-28T10:05:00+00:00"
# jobs whose input cannot arrive in one offline pass; each has its own tests (hand-in, API sender, reply sender, token)
# jobs whose input cannot arrive in one offline pass; each has its own tests (Data API collector and token check: offline
# here is a NEED, never a crash; the API sender and the upload extras: test_uploads/test_api)
PARKED = {"collect-facts", "token-check", "api-upload", "upload-extras"}


def test_every_job_runs_through_the_real_runner(tmp_path, monkeypatch):
    a = make_account(tmp_path / "repo")
    media(tmp_path / "repo", "ep1_clip1.mp4", "ep1_short1.mp4", "ep1_card.png")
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
