"""Install the team into Claude Code.

Copies agents/*.md to .claude/agents/, each skills/<name>.md to .claude/skills/<name>/SKILL.md, and CUE's skills
(01_Main_Manager/skills/mm-*/SKILL.md, when this team sits in the master repo) to .claude/skills/mm-*/SKILL.md.
Run after every `git pull`:

    python -m smm.install            (from the 03_Instagram folder)

Inside the master repo, .claude/ is written at the repo root (next to 01_Main_Manager/), because Claude Code is opened there.

It removes only what it installed before (listed in .claude/.smm_install.json, plus any ig-* / mm-* skill and this
team's agent files), so other teams' agents and skills stay. The copies are generated and ignored by git; edit
agents/ and skills/, never .claude/.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

MANIFEST = ".smm_install.json"


def target_for(team: Path) -> Path:
    """Where .claude/ goes: the repo root if this team sits inside the master repo, else the team folder."""
    team = Path(team).resolve()
    return team.parent if (team.parent / "01_Main_Manager").exists() else team


def install(root: Path, target: Path | None = None) -> dict[str, int]:
    root = Path(root)
    target = Path(target) if target else target_for(root)
    claude = target / ".claude"
    agents_dst, skills_dst = claude / "agents", claude / "skills"
    agents_dst.mkdir(parents=True, exist_ok=True)
    skills_dst.mkdir(parents=True, exist_ok=True)
    man = claude / MANIFEST
    old = json.loads(man.read_text(encoding="utf-8")) if man.exists() else {"agents": [], "skills": []}
    agents = sorted((root / "agents").glob("*.md"))
    for name in set(old.get("agents", [])) | {f.name for f in agents}:
        (agents_dst / name).unlink(missing_ok=True)
    for d in skills_dst.iterdir():
        if d.is_dir() and (d.name in old.get("skills", []) or d.name.startswith(("ig-", "mm-"))):
            shutil.rmtree(d)
    for f in agents:
        shutil.copy2(f, agents_dst / f.name)
    skills = []
    for f in sorted((root / "skills").glob("ig-*.md")) if (root / "skills").exists() else []:
        (skills_dst / f.stem).mkdir()
        shutil.copy2(f, skills_dst / f.stem / "SKILL.md")
        skills.append(f.stem)
    mm = target / "01_Main_Manager" / "skills"
    n_mm = 0
    for d in sorted(mm.glob("mm-*")) if mm.exists() else []:
        if (d / "SKILL.md").exists():
            (skills_dst / d.name).mkdir()
            shutil.copy2(d / "SKILL.md", skills_dst / d.name / "SKILL.md")
            skills.append(d.name)
            n_mm += 1
    man.write_text(json.dumps({"agents": [f.name for f in agents], "skills": skills}, indent=1), encoding="utf-8")
    return {"agents": len(agents), "skills": len(skills) - n_mm, "cue_skills": n_mm}


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if not (root / "agents").exists():
        print("Run from the 03_Instagram folder (agents/ not found).")
        return 2
    r = install(root)
    print(f"Installed {r['agents']} agents, {r['skills']} Instagram skills and {r['cue_skills']} CUE skills into {target_for(root) / '.claude'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
