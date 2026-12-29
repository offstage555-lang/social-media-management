"""The team plugs into the engine (platform.json, hooks, jobs, roster, tools) and stays general (D-27)."""
import json
import re
import subprocess
import sys
from pathlib import Path

from smm_core import platforms

TEAM = Path(__file__).resolve().parents[1]
AGENTS = {"fb-manager", "fb-researcher", "fb-clip-finder", "fb-writer", "fb-community", "fb-analyst", "fb-auditor"}


def jobs():
    return json.loads((TEAM / "team" / "jobs.json").read_text())["jobs"]


def test_platform_json_valid_and_discovered():
    raw = json.loads((TEAM / "platform.json").read_text())
    assert platforms.validate(raw) == []
    p = platforms.discover()["facebook"]
    assert p.built and p.prefix == "FB" and p.data_dir == "facebook" and p.postiz_provider == "facebook"
    assert "facebook" not in " ".join(platforms.broken())
    assert raw["manager_agent"] == "fb-manager" and raw["community_agents"] == ["fb-community"] and raw["slot_offset_min"] == 15


def test_hooks_import_and_jobs_hook_names():
    p = platforms.get("facebook")
    for name, dotted in p.hooks.items():
        assert platforms._import(p, dotted), name
    from smm_core.runner import jobs_hook
    assert jobs_hook.PLATFORM_LABEL == "Facebook"
    for name in ("NEEDS", "SECRET_KEYS", "ENV_PREFIXES", "TOKEN_MESSAGE", "PROFILE_FROM_CONFIG", "COMPETITORS_KEY", "owner_todo",
                 "owner_questions", "answer_question", "prompt_extra", "fake_pack_post", "fake_output", "fake_py"):
        assert hasattr(jobs_hook, name), name
    assert {"FB_TOKEN", "API_SENDER", "POSTIZ_SENDER", "PACK_INPUT", "COLLAB_DUE"} <= set(jobs_hook.NEEDS)
    assert "FB_PAGE_ACCESS_TOKEN" in jobs_hook.SECRET_KEYS


def test_32_skills_7_agents_and_docs_up_to_date():
    skills = sorted(f.stem for f in (TEAM / "skills").glob("fb-*.md"))
    assert len(skills) == 32 and skills[0].startswith("fb-00") and skills[-1].startswith("fb-31")
    assert {f.stem for f in (TEAM / "agents").glob("*.md")} == AGENTS
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "build_team_docs.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_every_skill_has_the_full_spec():
    for f in (TEAM / "skills").glob("fb-*.md"):
        text = f.read_text()
        for sec in ("## Owner box", "## 1. Job", "## 3. When", "## 6. Steps", "## 7. Output", "## 8. Quality checks", "## 13. Never"):
            assert sec in text, (f.name, sec)
        assert len(text) > 4000, f.name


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
    assert "WebFetch" not in runner.agent_tools("fb-writer")
    assert "WebFetch" not in runner.agent_tools("fb-community") and "WebSearch" not in runner.agent_tools("fb-community")


def test_the_manager_holds_every_skill():
    js = {j["id"]: j for j in jobs()}
    assert len(js["upskill"]["review_skills"]) == 32
    text = (TEAM / "agents" / "fb-manager.md").read_text()
    assert "all 32" in text and "only to **CUE**" in text


def test_jobs_mirror_the_engine_contract():
    js = {j["id"]: j for j in jobs()}
    from smm_core import runner
    assert set(runner.FIRST_RUN) <= set(js)
    assert js["scripts"]["redo_on"]["job"] == "draft-review"
    for j in js.values():
        if j["kind"] == "ai":
            outs = j["output"] if isinstance(j["output"], list) else [j["output"]]
            for o in outs:
                assert "IG_" not in o and "YT_" not in o
                assert o.split("/")[-1].startswith(("FB_", "{", "WORKFLOW", "post_")) or o.startswith(("board/", "clips/")), o
            assert j["agent"] in AGENTS
            for n in j.get("needs", []):
                assert n in runner.needs_table(), (j["id"], n)
            t = " ".join(j.get("times") or [j.get("time", "")])
            assert all(x.endswith((":15", ":45")) for x in t.split()), (j["id"], t)     # FB :15/:45 (IG :00, YT :30)
        if j.get("check"):
            assert j["check"] in runner.CHECK_TOOLS and (TEAM / "tools" / f"{j['check']}.py").exists()
        if j.get("sending"):
            assert j["kind"] == "py"
    assert js["publish-due"]["cmd"] == ["publish"] and "POSTIZ_SENDER" in js["publish-due"]["needs"]
    assert "API_SENDER" in js["api-publish"]["needs"]
    assert {"publish-due", "api-publish", "community-send", "collab-invite"} <= {k for k, j in js.items() if j.get("sending")}


def test_community_agent_reads_followers_data_and_no_other_agent_does(tmp_path):
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path)
    _, deny = runner.allowed_tools(a, "fb-community")
    assert "facebook/community/**" not in deny
    _, deny_w = runner.allowed_tools(a, "fb-writer")
    assert "Read(accounts/*/facebook/community/**)" in deny_w


def test_no_account_facts_in_the_team_folder():
    bad = re.compile(r"OFFSTAGE|[Oo]ffstage|Harsh|Pandey|iGaming|Kolkata|\bIST\b|MetaBlock")
    for f in TEAM.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".py", ".json", ".txt") and "__pycache__" not in f.parts and f.name != "test_platform.py":
            m = bad.search(f.read_text(encoding="utf-8", errors="ignore"))
            assert not m, f"{f.relative_to(TEAM)}: {m.group(0)}"


def test_tools_json_consistent():
    import build_team_docs
    r, js, tools = build_team_docs.load()
    assert build_team_docs.cross_check(r, js, tools) == []
    ids = {t["id"] for t in tools["tools"]}
    assert {"meta-app-facebook", "postiz-channel-facebook", "fb-page-token", "fb-app-review", "drive-folders-facebook"} <= ids
    assert "Groups automation (no API since v19)" in tools["not_used"]


def test_setup_probes_exist_for_every_facebook_tool(tmp_path):
    from smm_core import setup_tools
    import build_team_docs
    _, _, tools = build_team_docs.load()
    for t in tools["tools"]:
        for cmd in t["check"]:
            for pre in setup_tools.PROBE_PREFIXES:
                if cmd.startswith(pre):
                    assert setup_tools.probe_fn(cmd[len(pre):].split()[0]) is not None, t["id"]
