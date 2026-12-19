"""Install the team into Claude Code.

Copies agents/*.md to .claude/agents/ and each skills/<name>.md to .claude/skills/<name>/SKILL.md,
so Claude Code can load them. Run after every `git pull`:

    python -m smm.install            (from the 03_Instagram folder)

Inside the master repo, .claude/ is written at the repo root (next to 01_Main_Manager/),
because Claude Code is opened there.

The copies are generated and ignored by git; edit agents/ and skills/, never .claude/.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path


def target_for(team: Path) -> Path:
    """Where .claude/ goes: the repo root if this team sits inside the master repo, else the team folder."""
    team = Path(team).resolve()
    return team.parent if (team.parent / "01_Main_Manager").exists() else team


def install(root: Path, target: Path | None = None) -> dict[str, int]:
    root = Path(root)
    target = Path(target) if target else target_for(root)
    agents_src, skills_src = root / "agents", root / "skills"
    agents_dst, skills_dst = target / ".claude" / "agents", target / ".claude" / "skills"
    for d in (agents_dst, skills_dst):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    n_agents = 0
    for f in sorted(agents_src.glob("*.md")):
        shutil.copy2(f, agents_dst / f.name)
        n_agents += 1
    n_skills = 0
    for f in sorted(skills_src.glob("ig-*.md")) if skills_src.exists() else []:
        (skills_dst / f.stem).mkdir()
        shutil.copy2(f, skills_dst / f.stem / "SKILL.md")
        n_skills += 1
    return {"agents": n_agents, "skills": n_skills}


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if not (root / "agents").exists():
        print("Run from the 03_Instagram folder (agents/ not found).")
        return 2
    r = install(root)
    print(f"Installed {r['agents']} agents and {r['skills']} skills into {target_for(root) / '.claude'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
