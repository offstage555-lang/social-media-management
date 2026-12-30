"""The team plugs into the engine (platform.json, hooks, jobs, roster, tools) and stays general (D-27)."""
import json
import re
import subprocess
import sys
from pathlib import Path

from smm_core import platforms

TEAM = Path(__file__).resolve().parents[1]
AGENTS = {"li-manager", "li-researcher", "li-clip-finder", "li-writer", "li-community", "li-analyst", "li-auditor"}


def jobs():
    return json.loads((TEAM / "team" / "jobs.json").read_text())["jobs"]


def test_platform_json_valid_and_discovered():
    raw = json.loads((TEAM / "platform.json").read_text())
    assert platforms.validate(raw) == []
    p = platforms.discover()["linkedin"]
    assert p.built and p.prefix == "LI" and p.data_dir == "linkedin" and p.postiz_provider == "linkedin"
    assert "linkedin" not in " ".join(platforms.broken())
    assert raw["manager_agent"] == "li-manager" and raw["community_agents"] == ["li-community"] and raw["slot_offset_min"] == 45
    assert raw["postiz"]["providers"] == {"host": "linkedin", "page": "linkedin-page"}
    assert {"linkedin.com", "*.linkedin.com", "lnkd.in", "r.jina.ai", "web.archive.org"} <= set(raw["no_fetch_domains"])
    assert [q.id for q in platforms.built()][:4] == ["instagram", "youtube", "facebook", "linkedin"]


def test_hooks_import_and_jobs_hook_names():
    p = platforms.get("linkedin")
    for name, dotted in p.hooks.items():
        assert platforms._import(p, dotted), name
    from smm_core.runner import jobs_hook
    assert jobs_hook.PLATFORM_LABEL == "LinkedIn"
    for name in ("NEEDS", "SECRET_KEYS", "ENV_PREFIXES", "TOKEN_MESSAGE", "PROFILE_FROM_CONFIG", "COMPETITORS_KEY", "owner_todo",
                 "owner_questions", "answer_question", "prompt_extra", "fake_pack_post", "fake_output", "fake_py"):
        assert hasattr(jobs_hook, name), name
    assert {"LI_MEMBER", "LI_ORG", "API_SENDER", "POSTIZ_SENDER", "HAND_ROUTE", "PACK_INPUT", "HANDIN", "NEWSLETTER_WEEK"} <= set(jobs_hook.NEEDS)
    assert {"LI_MEMBER_TOKEN", "LI_ORG_TOKEN"} <= set(jobs_hook.SECRET_KEYS)


def test_32_skills_7_agents_and_docs_up_to_date():
    skills = sorted(f.stem for f in (TEAM / "skills").glob("li-*.md"))
    assert len(skills) == 32 and skills[0].startswith("li-00") and skills[-1].startswith("li-31")
    assert {f.stem for f in (TEAM / "agents").glob("*.md")} == AGENTS
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "build_team_docs.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_every_skill_has_the_full_spec():
    for f in (TEAM / "skills").glob("li-*.md"):
        text = f.read_text()
        for sec in ("## Owner box", "## 1. Job", "## 3. When", "## 6. Steps", "## 7. Output", "## 8. Quality checks", "## 13. Never"):
            assert sec in text, (f.name, sec)
        assert len(text) > 3500, f.name


def test_agent_frontmatter_and_tools_within_engine_limits():
    from smm_core import runner
    allowed = set(runner.AI_TOOLS.split(","))
    for f in (TEAM / "agents").glob("*.md"):
        text = f.read_text()
        head = text.split("---", 2)[1]
        assert re.search(r"^name: " + f.stem + "$", head, re.M)
        assert re.search(r"^description: .{40,}", head, re.M)
        tools = {t.strip() for t in re.search(r"^tools: (.*)$", head, re.M).group(1).split(",")}
        assert tools <= allowed, f.name
        assert "Agent" not in tools
        assert "Untrusted text (C19)" in text and "linkedin.com" in text
    assert "WebFetch" not in runner.agent_tools("li-writer")
    assert "WebFetch" not in runner.agent_tools("li-community") and "WebSearch" not in runner.agent_tools("li-community")


def test_the_manager_holds_every_skill_and_two_authors_everywhere():
    text = (TEAM / "agents" / "li-manager.md").read_text()
    assert "all 32" in text and "only to **CUE**" in text and "HOST" in text and "PAGE" in text
    r = json.loads((TEAM / "team" / "roster.json").read_text())
    assert len(r["agents"]) == 32 and {a["agent"] for a in r["agents"].values()} == AGENTS


def test_jobs_mirror_the_engine_contract():
    js = {j["id"]: j for j in jobs()}
    from smm_core import runner
    assert set(runner.FIRST_RUN) <= set(js)
    assert js["scripts"]["redo_on"]["job"] == "draft-review"
    for j in js.values():
        if j["kind"] == "ai":
            outs = j["output"] if isinstance(j["output"], list) else [j["output"]]
            for o in outs:
                assert "IG_" not in o and "YT_" not in o and "FB_" not in o
                assert o.split("/")[-1].startswith(("LI_", "{", "WORKFLOW", "post_")) or o.startswith(("board/", "clips/")), o
            assert j["agent"] in AGENTS
            for n in j.get("needs", []):
                assert n in runner.needs_table(), (j["id"], n)
            t = " ".join(j.get("times") or [j.get("time", "")])
            assert all(x.endswith((":05", ":35", ":50")) for x in t.split()), (j["id"], t)     # LI :05/:35 (+ the 20:50 update)
        if j.get("check"):
            assert j["check"] in runner.CHECK_TOOLS and (TEAM / "tools" / f"{j['check']}.py").exists()
        if j.get("sending"):
            assert j["kind"] == "py"
    assert js["publish-due"]["cmd"] == ["publish"] and "POSTIZ_SENDER" in js["publish-due"]["needs"]
    assert "API_SENDER" in js["api-publish"]["needs"] and "HAND_ROUTE" in js["hand-due"]["needs"]
    assert {"publish-due", "api-publish", "hand-due", "community-send"} <= {k for k, j in js.items() if j.get("sending")}
    assert js["daily-update"]["times"] == ["20:50"] and js["engagement-plan"]["times"] == ["09:35"]
    assert js["newsletter"]["needs"] == ["NEWSLETTER_WEEK"]


def test_community_agent_reads_followers_data_and_no_other_agent_does(tmp_path):
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path)
    _, deny = runner.allowed_tools(a, "li-community")
    assert "linkedin/community/**" not in deny
    _, deny_w = runner.allowed_tools(a, "li-writer")
    assert "Read(accounts/*/linkedin/community/**)" in deny_w
    for d in ("WebFetch(domain:linkedin.com)", "WebFetch(domain:*.linkedin.com)", "WebFetch(domain:lnkd.in)"):
        assert d in deny_w
    for pr in ("board/li_api_log.csv", "board/li_hand_log.csv", "board/li_host_yes.csv", "board/li_guest_permissions.csv"):
        assert f"Write(accounts/{a.name}/linkedin/{pr})" in deny_w or any(pr in x for x in deny_w), pr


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
    assert {"li-developer-app", "li-org-token", "li-member-token", "postiz-channel-linkedin", "postiz-channel-linkedin-page",
            "drive-folders-linkedin"} <= ids
    assert any("automation" in x for x in tools["not_used"])


def test_setup_probes_exist_for_every_linkedin_tool():
    from smm_core import setup_tools
    import build_team_docs
    _, _, tools = build_team_docs.load()
    for t in tools["tools"]:
        for cmd in t["check"]:
            for pre in setup_tools.PROBE_PREFIXES:
                if cmd.startswith(pre):
                    assert setup_tools.probe_fn(cmd[len(pre):].split()[0]) is not None, t["id"]
