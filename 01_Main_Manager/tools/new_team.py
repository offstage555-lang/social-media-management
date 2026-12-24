#!/usr/bin/env python3
"""new_team.py — create a new platform team folder in the master repo, on the TEAM FOLDER STANDARD.

Every team (Instagram, YouTube, Facebook, LinkedIn, X, Others, common teams) has the same layout so the
Main Manager can install and manage all of them the same way. Run from the repo root:

  python3 tools/new_team.py --folder 04_YouTube --team youtube --platform YouTube --prefix YT --agents 33
  python3 tools/new_team.py --folder 02_Common_Teams/Video_Editing_VE --team video_editing --platform "Video editing" --prefix VE --agents 3 --common

It never overwrites an existing file. The new team starts with status "planned": the master installer skips it
until its TEAM_MANIFEST.json says "status": "active" and its install/install.py exists.
Standard library only.
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # repo root


def write(p: Path, text: str):
    if p.exists():
        print(f"keep  {p.relative_to(ROOT)}")
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print(f"new   {p.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--folder", required=True, help="repo folder, e.g. 04_YouTube")
    ap.add_argument("--team", required=True, help="team id used in the project: teams/<team>")
    ap.add_argument("--platform", required=True)
    ap.add_argument("--prefix", required=True, help="agent ID prefix, e.g. YT")
    ap.add_argument("--agents", type=int, default=33, help="planned number of agents")
    ap.add_argument("--common", action="store_true", help="a common team serving all platform teams")
    a = ap.parse_args()

    t = ROOT / a.folder
    lead = f"{a.prefix}-00"
    kind = "common team (serves every platform team)" if a.common else f"{a.platform} platform team"

    manifest = {
        "manifest_version": 1,
        "team_id": a.team,
        "platform": a.platform,
        "kind": "common" if a.common else "platform",
        "agent_prefix": a.prefix,
        "team_version": "0.0.0",
        "status": "planned",
        "repo_folder": a.folder,
        "drive_folder": f"calude code agent/{a.folder}",
        "project_path": f"teams/{a.team}",
        "agent_count_planned": a.agents,
        "agent_count": 0,
        "team_lead_agent": lead,
        "reports_to": "MM-00 (Main Manager): reads board/hive_status.md + board/OWNER_DIGEST.md only",
        "shared_core": "teams/_core (owner rulebook, cognition, deadlocks, token economy, learning)",
        "agents": [],
        "install": {"entrypoint": f"teams/{a.team}/install/install.py", "verify": f"teams/{a.team}/install/verify.py"},
        "secrets": {"required": [], "optional": []},
        "mcp_servers": [],
        "runtime": {"router": "hive.py (shared design)", "routes": f"teams/{a.team}/hive/routes.json", "jobs": [], "locked_routes": []},
        "cross_team_dependencies": [] if a.common else ["VE (video editing)", "SD (support desk checker)"],
    }
    write(t / "TEAM_MANIFEST.json", json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")

    write(t / "README.md", f"""# {a.folder} — {a.platform} ({kind})

Status: **planned** (not installable yet). Planned agents: {a.agents} ({a.prefix}-00 to {a.prefix}-{a.agents - 1:02d}), led by {lead}.
Built on the TEAM FOLDER STANDARD, the same way as `03_Instagram` (the reference team).

## How this team will be built
1. Copy the shared core: nothing to copy — every team reads `02_Common_Teams/core_rules/` (owner rulebook C-clauses,
   AGENT_COGNITION, DEADLOCKS_AND_ESCALATION, TOKEN_ECONOMY, LEARNING_AND_REFRESH) and `03_Instagram/templates/knowledge/`.
2. Write the {a.platform}-specific parts: `rules/PLATFORM_FACTS.md` (dated, sourced), `rules/GROWTH_STAGES.md`
   (this platform's thresholds and what each unlocks), `rules/CONSTITUTION.md`, a craft skill like `ig-expert-playbook`.
3. Agents in `agents/{a.prefix}-NN-<name>/AGENT.md` (+ playbook skill), routes in `hive/routes.json`.
4. Installer `install/install.py` + `install/verify.py`, tests in `install/tests/`.
5. Set `"status": "active"` in TEAM_MANIFEST.json and add the team to `01_Main_Manager/TEAMS_REGISTRY.json`.

## Folder map (Drive ↔ repo)
| Drive folder | Repo folder |
|---|---|
| 00_START_HERE | `README.md`, `TEAM_MANIFEST.json`, `AGENT_INDEX.md` |
| 01_INSTALL | `install/`, `CLAUDE.md` |
| 02_MANUALS_AND_DIAGRAMS | `docs/` |
| 03_RULES_WORKFLOWS_HIVE | `rules/`, `workflows/`, `hive/` |
| 04_AGENTS | `agents/` |
| 05_SKILLS_AND_TEMPLATES | `skills/`, `templates/` |
| 06_OUTPUT | Drive only (outputs never go to git) |
| 99_ARCHIVE | git history and tags (nothing is deleted) |
""")

    write(t / "CLAUDE.md", f"""# {a.platform} team ({a.prefix}) — planned

Not active yet. When built, this file tells the main session (MM-00) how to work with the {a.platform} team,
like `teams/instagram/CLAUDE.md`. All teams follow the shared core: `02_Common_Teams/core_rules/OWNER_RULEBOOK.md`,
`AGENT_COGNITION.md`, `DEADLOCKS_AND_ESCALATION.md`, `TOKEN_ECONOMY.md`, `LEARNING_AND_REFRESH.md`.
""")
    write(t / "rules" / "CONSTITUTION.md", f"""# {a.platform} team constitution (draft)

- T1. The shared core rules in `02_Common_Teams/core_rules/` apply to every {a.prefix} agent; owner C-clauses win except safety.
- T2. Platform behaviour only from `rules/PLATFORM_FACTS.md` (dated, sourced); refreshed weekly.
- T3. Nothing is posted, sent or spent without the owner's yes; DMs, comments and leads stay locked.
""")
    write(t / "rules" / "PLATFORM_FACTS.md", f"# {a.platform} platform facts\n\nEach fact: statement, source link, date checked. Empty until research.\n")
    write(t / "hive" / "routes.json", json.dumps({"team": a.team, "names": {}, "routes": [], "jobs": []}, indent=1) + "\n")
    write(t / "AGENT_INDEX.md", f"# Agent index — {a.platform}\n\n| ID | Name | Job |\n|---|---|---|\n| {lead} | {a.platform} Manager | team lead (planned) |\n")
    for d in ("agents", "skills", "templates", "workflows", "docs", "install"):
        write(t / d / ".gitkeep", "")


if __name__ == "__main__":
    sys.exit(main())
