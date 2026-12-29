"""Tools reach the agents: per-agent --tools from frontmatter, numbers blocks before analyst runs, tool outputs in the
prompt, new Python jobs scheduled, the IG Manager holding every tool. No model call, no network."""
import json
import sys
from pathlib import Path

import pytest

from smm import runner, toolbox

TEAM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEAM / "tools"))
import analytics_check  # noqa: E402


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    return a


def job(jid):
    return next(j for j in runner.jobs() if j["id"] == jid)


def test_least_privilege_per_agent():
    t = {a: set(runner.agent_tools(a).split(",")) for a in ("ig-manager", "researcher", "auditor", "analyst", "writer", "clip-finder", "community")}
    assert "Agent" not in t["ig-manager"] and {"Bash", "WebSearch", "WebFetch"} <= t["ig-manager"]
    assert "Bash" in t["auditor"] and "WebFetch" not in t["auditor"] and "Bash" in t["writer"]
    assert "Edit" in t["analyst"] and "Bash" not in t["analyst"]
    assert not t["community"] & {"Bash", "WebFetch", "WebSearch"}
    for v in t.values():
        assert v <= set(runner.AI_TOOLS.split(","))


def test_cli_gets_the_agents_own_tools(acc, monkeypatch):
    (acc.root / ".claude" / "agents").mkdir(parents=True)
    (acc.root / ".claude" / "agents" / "auditor.md").write_text("x")
    seen = {}

    class P:
        returncode, stdout, stderr = 0, json.dumps({"result": "DONE"}), ""

    def fake_run(cmd, **k):
        if cmd and str(cmd[0]).endswith("claude"):
            seen["cmd"] = cmd
        return P()
    monkeypatch.setattr(runner.shutil, "which", lambda n: "/usr/bin/claude" if n == "claude" else None)
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    monkeypatch.setattr(runner, "run_agent", lambda a, jid, cmd, timeout, env: fake_run(cmd))   # the agent's own process group
    runner.run_ai(job("first-audit"), acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=False)
    cmd = seen["cmd"]
    assert cmd[cmd.index("--tools") + 1] == runner.agent_tools("auditor") == "Read,Glob,Grep,Write,Bash"
    prompt = cmd[cmd.index("-p") + 1]
    assert "media/<id>/" in prompt and "not available" in prompt
    assert "buffer_publish" not in cmd[cmd.index("--allowedTools") + 1]


def test_analyst_jobs_get_a_python_numbers_block_and_the_checker(acc):
    for jid in ("reel-check", "analysis-weekly", "spike-check", "competitor-analysis", "monthly-audience", "growth-report", "growth-month"):
        j = job(jid)
        assert j["check"] == "analytics_check" and j["numbers"]["blocks"], jid
    now = runner.now_ist("2026-12-25T12:30:00+05:30")
    j = job("growth-report")
    ok, kind, note, outs = runner.run_ai(j, acc, now, fake=True)
    assert ok, note
    text = (acc.root / outs[0]).read_text()
    assert "<!-- numbers:start" in text and analytics_check.check(text) == []
    p = runner.prompt_for(j, acc, ["reports/x.md"])
    assert "numbers block" in p and "Edit" in p


def test_untouched_prefill_is_no_output_and_tampered_block_fails(acc, monkeypatch):
    now = runner.now_ist("2026-12-25T12:30:00+05:30")
    j = job("growth-report")
    monkeypatch.setattr(runner, "fake_output", lambda job, a, out, n: "DONE")
    ok, kind, note, _ = runner.run_ai(j, acc, now, fake=True)
    assert not ok and kind == "no_output"

    def tamper(job, a, out, n):
        t = out.read_text().replace("Source:", "Source (edited):")
        out.write_text(t + "\n## Findings\n- x\n")
        return "DONE"
    monkeypatch.setattr(runner, "fake_output", tamper)
    ok, kind, note, _ = runner.run_ai(j, acc, now, fake=True)
    assert not ok and kind == "check_failed" and "E-19" in note


def test_new_python_jobs_are_scheduled_and_quiet_without_input(acc):
    ids = {j["id"] for j in runner.jobs()}
    for jid in ("media-frames", "photo-inbox", "hashtag-search", "news-pull", "youtube-search", "render"):
        assert jid in ids and job(jid)["kind"] == "py"
    for t in toolbox.load()["jobs"]:
        assert (TEAM / t["file"]).exists()
    s = acc.state()
    now = runner.now_ist("2026-12-21T09:30:00+05:30")
    assert not runner.need_ok("NEW_BRIEFS", acc, s, now) and runner.NEEDS["NEW_BRIEFS"][1] == ""
    (acc.ig / "designs" / "x").mkdir(parents=True)
    (acc.ig / "designs" / "x" / "brief.json").write_text('{"kind": "carousel", "slides": [{"headline": "Hi"}]}')
    assert runner.need_ok("NEW_BRIEFS", acc, s, now)
    assert not runner.need_ok("PHOTO_INBOX", acc, s, now) and runner.NEEDS["PHOTO_INBOX"][1]


def test_render_runs_in_a_dry_tick_when_a_brief_lands(acc):
    pytest.importorskip("PIL")
    (acc.ig / "designs" / "x").mkdir(parents=True)
    (acc.ig / "designs" / "x" / "brief.json").write_text('{"kind": "carousel", "slides": [{"headline": "Hi there"}]}')
    done = runner.tick(acc, runner.now_ist("2026-12-21T09:30:00+05:30"), fake=True)
    r = next(d for d in done if d["id"] == "render")
    assert r["ok"] and (acc.ig / "designs" / "x" / "slide_01.png").exists()


def test_python_owned_tool_outputs_are_protected_from_agents(acc):
    for p in ("media", "inputs", "board/tools_status.json", "data"):
        assert p in runner.PROTECTED


def test_report_lists_missing_must_tools(acc):
    (acc.board / "tools_status.json").write_text(json.dumps({"must_missing": ["meta-graph", "buffer"]}))
    r = runner.report(acc, runner.now_ist("2026-12-21T09:30:00+05:30"))
    assert "zaroori tools/logins baaki (meta-graph, buffer)" in r and "smm.setup_tools --account demo" in r and "install.py demo" in r


def test_manager_has_every_tool_and_skills_list_their_tools():
    d = toolbox.load()
    for t in d["tools"] + d["jobs"]:
        if t["used_by"]["agents"]:
            assert "ig-manager" in t["used_by"]["agents"], t["id"]
    mgr = (TEAM / "agents" / "ig-manager.md").read_text()
    for t in d["tools"] + d["jobs"]:
        if t["used_by"]["agents"]:
            assert f"`{t['id']}`" in mgr
    for f in (TEAM / "skills").glob("ig-*.md"):
        assert "<!-- tools:start" in f.read_text(), f.name
    hs = (TEAM / "skills" / "ig-05-keyword-hashtag.md").read_text()
    assert "`hashtag-search`" in hs and "`meta-app-review`" in hs


def test_build_team_docs_catches_an_unknown_tool(tmp_path, monkeypatch):
    import build_team_docs as B
    r = json.loads(B.ROSTER.read_text())
    files = B.build()
    f = TEAM / "skills" / "ig-04-audio-scout.md"
    files[f] = files[f].replace("- None beyond", "- `trend-scraper` (job): bad\n- None beyond")
    assert any("trend-scraper" in e for e in B.tools_check(r, files))
    files[f] = files[f] + "\nRun python3 03_Instagram/tools/scrape_reels.py\n"
    assert any("scrape_reels.py" in e for e in B.tools_check(r, files))


def test_runner_refuses_bad_account_names():
    for bad in ("../x", "r&d", "a b"):
        with pytest.raises(SystemExit):
            runner.main(["status", "--account", bad])
