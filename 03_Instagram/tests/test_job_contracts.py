"""L3 (full 5-layer test, 30 Dec 2026): every Instagram job once through the real runner with a fake `claude`
(02_Common_Teams/engine/tests/contract_kit.py): declared output + checker PASS, or NEED/BLOCKED with a reason; Python
jobs ok or NEED; every agent run restricted to its role's tools and denies."""
import sys
from pathlib import Path

from smm import runner
from test_runner import full_setup

TEAM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEAM.parent / "02_Common_Teams" / "engine" / "tests"))
import contract_kit as K  # noqa: E402

NOW = "2026-12-28T10:05:00+05:30"
# jobs whose input cannot arrive in one offline pass; each has its own tests (Graph collectors and senders, the sheet,
# Drive API, news/YouTube/hashtag search need network or a key: offline here is a NEED, never a crash)
PARKED = {"sheet-pull", "collect-facts", "community-send", "drive-fetch", "token-refresh", "photo-inbox", "hashtag-search",
          "news-pull", "youtube-search", "render"}


def test_every_job_runs_through_the_real_runner(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    monkeypatch.setenv("SMM_ROOT", str(root))
    monkeypatch.setenv("SMM_OFFLINE", "1")
    a = runner.Account("demo", root)
    runner.start(a, runner.now_ist(NOW))
    full_setup(a)
    for n in ("ep1_clip1.mp4", "ep1_clip2.mp4"):
        (root / "drive" / "edited" / n).write_bytes(b"\x00\x00\x00\x18ftypmp42" + n.encode() * 4000)
    (root / "drive" / "video" / "ep1.mp4").write_bytes(b"raw")
    monkeypatch.chdir(root)
    log = K.install_fake_claude(a, tmp_path / "side", TEAM)
    rows = K.run_all(a, NOW)
    bad = [r for r in rows if not r["ok"] and r["id"] not in PARKED]
    assert {r["id"] for r in rows if not r["ok"]} <= PARKED
    assert not bad, "\n".join(f"{r['id']} {r['fail']}: {r['note']}" for r in bad)
    assert all(r["fail"] in ("need", "blocked", "token_expired") for r in rows if not r["ok"]), rows
    runs = K.argv_rows(log)
    assert len(runs) == len([r for r in rows if r["kind"] == "ai" and (r["ok"] or r["fail"] != "need")])
    problems = [p for argv in runs for p in K.check_argv(argv, TEAM)]
    assert not problems, problems[:10]
    assert Path(str(log) + ".env").exists() and not K.env_leaks(log, a), K.env_leaks(log, a)   # L5: no secret reaches an agent
