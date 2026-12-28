"""Regressions from the full headless E2E of 28 Dec 2026 (CUE -> IG Manager -> every agent, fake claude/Postiz/Meta).

1. `claude -p --restricted` ignores .claude/agents/: the real CLI (2.1.x) answered "--agent 'writer' not found", so no AI
   job could ever run headless. The runner now passes the agent with --agents <file> (and setup's settings with --settings).
2. A `claude -p` that is not logged in exits 0 with is_error true: that is a NEED (owner logs in), never a check
   failure that loops, and it does not use up the AI budget.
3. The pinned third-party skills (D-26) load only by path under --restricted: the prompt names the ones tools.json gives the job.
4. pack_check never activated the account profile, so the host-name WARN (PLAYBOOK §6a, D-25) never fired for a real
   account; the runner now also shows checker WARN lines in the job's note.
"""
import json
import os
import stat
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from smm import runner

sys.path.insert(0, str(Path(__file__).parent))
from test_runner import full_setup  # noqa: E402

TEAM = Path(__file__).resolve().parents[1]

FAKE_CLAUDE = textwrap.dedent('''\
    #!{py}
    """Behaves like Claude Code 2.1.x on the points the runner depends on."""
    import json, re, sys
    from pathlib import Path
    a = sys.argv[1:]
    opt = lambda n: a[a.index(n) + 1] if n in a else None
    Path({log!r}).write_text(json.dumps(a))
    mode = Path({mode!r}).read_text().strip() if Path({mode!r}).exists() else "ok"
    agents = json.loads(Path(opt("--agents")).read_text()) if opt("--agents") else {{}}
    if "--restricted" in a and opt("--agent") not in agents:
        print("--agent '%s' not found. Available agents: claude, general-purpose" % opt("--agent"), file=sys.stderr)
        sys.exit(1)
    if mode == "nologin":
        print(json.dumps({{"type": "result", "is_error": True, "result": "Not logged in · Please run /login"}}))
        sys.exit(0)
    m = re.search(r"Write your main output to (\\S+?)\\.(?: |$)", opt("-p"))
    out = Path(m.group(1))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("# Audit\\nreal output\\n")
    print(json.dumps({{"type": "result", "is_error": False, "result": "done\\nDONE"}}))
''')


@pytest.fixture
def real(tmp_path_factory, monkeypatch):
    """An account with the team installed into .claude/ and a fake `claude` on PATH (no --fake: the real code path)."""
    tmp_path = tmp_path_factory.mktemp("repo")
    side = tmp_path_factory.mktemp("side")                 # the fake CLI's own files live outside the repo (sandbox)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-28T09:05:00+05:30"))
    full_setup(a)
    from smm_core import install
    install.install(TEAM, tmp_path)
    (tmp_path / ".claude" / "settings.json").write_text(json.dumps({"env": {"DO_NOT_TRACK": "1"}}))
    bin_ = side / "bin"
    bin_.mkdir()
    exe = bin_ / "claude"
    exe.write_text(FAKE_CLAUDE.format(py=sys.executable, log=str(side / "argv.json"), mode=str(side / "mode")))
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SMM_OFFLINE", "1")                 # the Python jobs of a real tick never touch the network here
    a.side = side
    return a


def _job(jid):
    return next(j for j in runner.jobs() if j["id"] == jid)


def test_restricted_run_gets_the_agent_through_agents_file_and_settings(real):
    now = runner.now_ist("2026-12-28T09:05:00+05:30")
    ok, kind, note, outs = runner.run_ai(_job("first-audit"), real, now, fake=False)
    assert ok, (kind, note)
    argv = json.loads((real.side / "argv.json").read_text())
    assert "--restricted" in argv and argv[argv.index("--agent") + 1] == "auditor"
    assert argv[argv.index("--settings") + 1].endswith(".claude/settings.json")
    af = Path(argv[argv.index("--agents") + 1])
    assert not af.exists() and not str(af).startswith(str(real.root))        # a temp file outside the repo, removed after the run


def test_agent_definition_keeps_the_prompt_and_never_widens_tools(real):
    d = runner.agent_definition(real, "writer")["writer"]
    assert d["description"] and "**Skills:**" in d["prompt"] and not d["prompt"].startswith("---")
    assert set(d.get("tools", [])) <= set(runner.AI_TOOLS.split(","))
    assert d.get("model") == "sonnet"


def test_claude_not_logged_in_is_a_need_not_a_loop_and_keeps_the_budget(real):
    (real.side / "mode").write_text("nologin")
    for h in range(4):
        runner.tick(real, runner.now_ist(f"2026-12-28T{9 + h:02d}:05:00+05:30"), fake=False)
    s = real.state()
    fa = s["jobs"]["first-audit"]
    assert fa["status"] == "need" and "CLAUDE_LOGIN" in fa["need"] and not fa.get("frozen")
    assert s["runs_today"].get("2026-12-28", 0) == 0
    errs = (real.board / "errors.csv").read_text() if (real.board / "errors.csv").exists() else ""
    assert "first-audit" not in errs


def test_cli_error_classifies_login_and_usage_limits():
    assert runner.cli_error(json.dumps({"is_error": True, "result": "Authentication error · not signed in"}))[0] == "need"
    assert runner.cli_error(json.dumps({"is_error": True, "result": "Claude usage limit reached"}))[0] == "need"
    assert runner.cli_error(json.dumps({"is_error": True, "result": "something else broke"}))[0] == "agent_error"
    assert runner.cli_error(json.dumps({"is_error": False, "result": "DONE"})) is None
    assert runner.cli_error("not json") is None


def test_prompt_names_the_installed_third_party_skills_of_the_job(real):
    sk = real.root / ".claude" / "skills" / "humanizer"
    sk.mkdir(parents=True, exist_ok=True)
    (sk / "SKILL.md").write_text("---\nname: humanizer\n---\n")
    job = _job("captions")
    p = runner.prompt_for(job, real, ["pack/x/post_*.md"])
    assert ".claude/skills/humanizer/SKILL.md" in p
    assert ".claude/skills/humanizer/SKILL.md" not in runner.prompt_for(_job("news-round"), real, ["research/x.md"])
    li = real.root / ".claude" / "skills" / "linkedin-thought-leadership"
    li.mkdir(parents=True, exist_ok=True)
    (li / "SKILL.md").write_text("x")
    assert "linkedin-thought-leadership" not in " ".join(runner.third_party_skills(_job("designs"), real))   # another team's skill


def test_pack_check_reads_the_account_profile_and_warns_about_host_names(tmp_path):
    acc = tmp_path / "accounts" / "h"
    acc.mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"hosts": [{"name": "Asha Rao", "keywords": ["Asha Rao"], "hashtags": ["#AshaRao"]}],
                                                 "host_on_screen_default": True}))
    post = acc / "instagram" / "pack" / "2026-W53" / "post_1.md"
    post.parent.mkdir(parents=True)
    post.write_text((TEAM / "tests" / "fixtures" / "good_post.md").read_text())
    env = {k: v for k, v in os.environ.items() if k != "SMM_PROFILE_DEFAULTS"}
    p = subprocess.run([sys.executable, str(TEAM / "tools" / "pack_check.py"), "--file", str(post), "--account", "h", "--root", str(tmp_path)],
                       capture_output=True, text=True, env=dict(env, SMM_ROOT=str(tmp_path)))
    assert p.returncode == 0, p.stdout
    assert "WARN host name hashtags missing: #AshaRao" in p.stdout


def test_checker_warn_lines_reach_the_job_note(real, monkeypatch):
    out = real.ig / "pack" / "w" / "post_1.md"
    out.parent.mkdir(parents=True)
    out.write_text("x")

    class P:
        returncode, stdout, stderr = 0, "WARN host name hashtags missing: #X\nPACK CHECK: PASS\n", ""
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **k: P())
    assert runner.quality_gate({"check": "pack_check"}, real, out) == ""
    assert "host name hashtags missing" in real.cache["gate_warns"][0]


def test_owner_no_sends_the_post_back_to_the_writer_once_with_his_reason(tmp_path, monkeypatch):
    """E2E: a 'no' with a reason ended the post; nobody rewrote it. Now captions is due once ('owner said no') and the
    prompt carries his words; after that run it is not due again for the same no."""
    from test_final_core import post
    from smm import approval
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    (tmp_path / "edited").mkdir()
    (a.ig / "config.json").write_text(json.dumps({"edited_inbox": str(tmp_path / "edited")}))
    job = _job("captions")
    s = a.state()
    for d in ("research-weekly", "weekly-plan"):
        s["jobs"][d] = {"last_ok": "2026-12-21T09:35:00+05:30", "last_run": "2026-12-21T09:35:00+05:30"}
    s["jobs"]["captions"] = {"last_ok": "2026-12-21T09:40:00+05:30", "last_run": "2026-12-21T09:40:00+05:30"}
    a.save(s)
    post(a, 1, day="2026-12-21")
    t = runner.now_ist("2026-12-21T10:00:00+05:30")
    i = approval.pending(a.ig, "igaming", t)[0]
    approval.decide(a.ig, i["id"], "no", "owner-chat", why="hook is weak, open with the number", now=t)
    s = a.state()
    later = runner.now_ist("2026-12-21T11:05:00+05:30")
    due, why = runner.is_due(job, a, s, later)
    assert (due, why) == (True, "owner said no")
    p = runner.prompt_for(job, a, ["pack/x/post_*.md"], why, s)
    assert "hook is weak, open with the number" in p and "NEW file" in p
    s["jobs"]["captions"]["last_ok"] = later.isoformat()
    s["jobs"]["captions"]["last_run"] = later.isoformat()
    a.save(s)
    assert runner.owner_nos(job, a, runner.now_ist("2026-12-21T12:05:00+05:30")) == []
