"""The team plugs into the engine (platform.json, hooks, jobs, roster, tools) and stays general (D-27)."""
import json
import re
import subprocess
import sys
from pathlib import Path

from smm_core import platforms

TEAM = Path(__file__).resolve().parents[1]
AGENTS = {"yt-manager", "yt-researcher", "yt-producer", "yt-writer", "yt-seo", "yt-analyst", "yt-auditor"}


def jobs():
    return json.loads((TEAM / "team" / "jobs.json").read_text())["jobs"]


def test_platform_json_valid_and_discovered():
    raw = json.loads((TEAM / "platform.json").read_text())
    assert platforms.validate(raw) == []
    p = platforms.discover()["youtube"]
    assert p.built and p.prefix == "YT" and p.data_dir == "youtube" and p.postiz_provider == "youtube"
    assert "youtube" not in platforms.broken()
    assert raw["manager_agent"] == "yt-manager"


def test_hooks_import():
    p = platforms.get("youtube")
    for name, dotted in p.hooks.items():
        m = platforms._import(p, dotted)
        assert m, name
    from smm_core.runner import jobs_hook
    assert jobs_hook.PLATFORM_LABEL == "YouTube"
    assert {"YT_OAUTH", "NEW_GUEST", "INTERVIEW_TODO", "API_SENDER", "POSTIZ_SENDER"} <= set(jobs_hook.NEEDS)


def test_34_skills_7_agents_and_docs_up_to_date():
    skills = sorted(f.stem for f in (TEAM / "skills").glob("yt-*.md"))
    assert len(skills) == 34 and skills[0].startswith("yt-00") and skills[-1].startswith("yt-33")
    assert {f.stem for f in (TEAM / "agents").glob("*.md")} == AGENTS
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "build_team_docs.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_agent_frontmatter_and_tools_within_engine_limits():
    from smm_core import runner
    allowed = set(runner.AI_TOOLS.split(","))
    for f in (TEAM / "agents").glob("*.md"):
        head = f.read_text().split("---", 2)[1]
        assert re.search(r"^name: " + f.stem + "$", head, re.M)
        assert re.search(r"^description: .{40,}", head, re.M)
        tools = {t.strip() for t in re.search(r"^tools: (.*)$", head, re.M).group(1).split(",")}
        assert tools <= allowed, f.name
        assert "Agent" not in tools
    assert "WebFetch" not in runner.agent_tools("yt-writer")      # only research agents browse


def test_jobs_mirror_the_engine_contract():
    js = {j["id"]: j for j in jobs()}
    from smm_core import runner
    assert set(runner.FIRST_RUN) <= set(js)                           # the engine's first-run chain exists
    assert js["scripts"]["redo_on"]["job"] == "draft-review"           # the engine reads by_id["scripts"]
    for j in js.values():
        if j["kind"] == "ai":
            outs = j["output"] if isinstance(j["output"], list) else [j["output"]]
            for o in outs:
                assert "IG_" not in o
                assert o.split("/")[-1].startswith(("YT_", "{", "WORKFLOW", "MILESTONES")) or o.startswith(("board/", "pack/", "clips/")), o
            assert j["agent"] in AGENTS
            for n in j.get("needs", []):
                assert n in runner.needs_table(), (j["id"], n)
        if j.get("check"):
            assert j["check"] in runner.CHECK_TOOLS and (TEAM / "tools" / f"{j['check']}.py").exists()
        if j.get("sending"):
            assert j["kind"] == "py"
    assert js["publish-due"]["cmd"] == ["publish"] and "POSTIZ_SENDER" in js["publish-due"]["needs"]
    assert "API_SENDER" in js["api-upload"]["needs"]                   # never both senders


def test_guest_pipeline_and_feedback_loop_are_scheduled():
    js = {j["id"]: j for j in jobs()}
    assert "yt-08-guest-research" in js["guest-research"]["skills"] and js["guest-research"]["needs"] == ["NEW_GUEST"]
    assert {"yt-09-interview-script", "yt-10-host-prep"} <= set(js["interview-script"]["skills"])
    assert js["interview-review"]["agent"] == "yt-auditor"
    assert "yt-33-upskill-feedback" in js["upskill"]["skills"]
    assert len(js["upskill"]["review_skills"]) == 34                   # the manager reviews with every skill


def test_no_account_facts_in_the_team_folder():
    bad = re.compile(r"OFFSTAGE|[Oo]ffstage|Harsh|Pandey|iGaming|Kolkata|\bIST\b|MetaBlock")     # niche pack ids (igaming) are repo data, fine
    for f in TEAM.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".py", ".json", ".txt") and "__pycache__" not in f.parts and f.name != "test_platform.py":
            text = f.read_text(encoding="utf-8", errors="ignore")
            m = bad.search(text)
            assert not m, f"{f.relative_to(TEAM)}: {m.group(0)}"


def test_tools_json_consistent():
    sys.path.insert(0, str(TEAM / "tools"))
    import build_team_docs
    r, js, tools = build_team_docs.load()
    assert build_team_docs.cross_check(r, js, tools) == []
    assert {"yt-oauth", "postiz-channel-youtube", "google-cloud-project", "youtube-verified"} <= {t["id"] for t in tools["tools"]}
