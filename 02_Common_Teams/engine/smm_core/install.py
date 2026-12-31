"""Install the team into Claude Code.

Copies agents/*.md to .claude/agents/, each skills/<name>.md to .claude/skills/<name>/SKILL.md, and CUE's skills
(01_Main_Manager/skills/mm-*/SKILL.md, when this team sits in the master repo) to .claude/skills/mm-*/SKILL.md.
Run after every `git pull`:

    python -m smm.install [<team folder>] [--remove]      (default: the current folder, e.g. 03_Instagram)
    python -m smm.install [<team folder>] --check         read-only: exit 1 when an agent or skill is missing or out of date

Inside the master repo, .claude/ is written at the repo root (next to 01_Main_Manager/), because Claude Code is opened there.

Several platform teams install side by side (D-27). .claude/.smm_install.json records, per team id (platform.json),
which agents and skills that team put there, and CUE's own items apart:
    {"version": 2, "teams": {"instagram": {"agents": [...], "skills": [...]}, ...}, "cue": {"agents": [...], "skills": [...]}}
A team's install or `--remove` touches only the files recorded for that team. A file another team owns, or a file
nobody recorded (the owner's own) with different content, is never overwritten or deleted: it is reported as a
conflict and skipped. The copies are generated and ignored by git; edit agents/ and skills/, never .claude/.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from smm_core import fileio

MANIFEST = ".smm_install.json"


def target_for(team: Path) -> Path:
    """Where .claude/ goes: the repo root if this team sits inside the master repo, else the team folder."""
    team = Path(team).resolve()
    return team.parent if (team.parent / "01_Main_Manager").exists() else team


def _put(src: Path, dst: Path) -> None:
    """Copy one file atomically (temp file next to it, then os.replace): a crash never leaves a half or missing file."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_bytes(dst, src.read_bytes())


def team_id(root: Path) -> str:
    pj = Path(root) / "platform.json"
    raw = fileio.load_json(pj, {}) if pj.exists() else {}
    return str((raw or {}).get("id") or Path(root).name)


def _prefix(root: Path) -> str:
    pj = Path(root) / "platform.json"
    raw = fileio.load_json(pj, {}) if pj.exists() else {}
    return str((raw or {}).get("prefix") or "ig").lower()


def load_manifest(claude: Path) -> dict:
    """The v2 manifest; a v1 file ({"agents", "skills", "cue_agents"}: one team, Instagram) is read as instagram's."""
    m = fileio.load_json(claude / MANIFEST, {}) or {}
    if m.get("version") == 2:
        m.setdefault("teams", {})
        m.setdefault("cue", {"agents": [], "skills": []})
        return m
    skills = list(m.get("skills", []))
    return {"version": 2, "teams": ({"instagram": {"agents": list(m.get("agents", [])), "skills": [s for s in skills if not s.startswith("mm-")]}}
                                    if m else {}),
            "cue": {"agents": list(m.get("cue_agents", [])), "skills": [s for s in skills if s.startswith("mm-")]}}


def _owner_of(man: dict, kind: str, name: str) -> str | None:
    for tid, rec in man["teams"].items():
        if name in rec.get(kind, []):
            return tid
    return "cue" if name in man["cue"].get(kind, []) else None


def _place(src: Path, dst: Path, owner: str, me: str, conflicts: list, label: str) -> bool:
    """Copy unless dst belongs to someone else (another team, or the owner's own different file)."""
    if dst.exists() and owner != me:
        if owner is None and dst.is_file() and dst.read_bytes() == src.read_bytes():
            return True                                # an identical unrecorded copy: adopt it
        conflicts.append(f"{label}: kept ({'team ' + owner if owner else 'not installed by us'})")
        return False
    if dst.exists() and not dst.is_file():
        shutil.rmtree(dst, ignore_errors=True)
    _put(src, dst)
    return True


def install(root: Path, target: Path | None = None) -> dict:
    root = Path(root)
    target = Path(target) if target else target_for(root)
    claude = target / ".claude"
    agents_dst, skills_dst = claude / "agents", claude / "skills"
    agents_dst.mkdir(parents=True, exist_ok=True)
    skills_dst.mkdir(parents=True, exist_ok=True)
    man = load_manifest(claude)
    me = team_id(root)
    old = man["teams"].get(me, {"agents": [], "skills": []})
    conflicts: list[str] = []
    agents, skills = [], []
    for f in sorted((root / "agents").glob("*.md")):   # new copies first (atomic per file), stale ones removed after
        if _place(f, agents_dst / f.name, _owner_of(man, "agents", f.name), me, conflicts, f"agents/{f.name}"):
            agents.append(f.name)
    pre = _prefix(root)
    for f in sorted((root / "skills").glob(f"{pre}-*.md")) if (root / "skills").exists() else []:
        if _place(f, skills_dst / f.stem / "SKILL.md", _owner_of(man, "skills", f.stem), me, conflicts, f"skills/{f.stem}"):
            skills.append(f.stem)
    cue_agents, cue_skills = [], []                   # CUE itself (01_Main_Manager), recorded apart from every team
    for f in sorted((target / "01_Main_Manager" / "agents").glob("*.md")) if (target / "01_Main_Manager" / "agents").exists() else []:
        if _place(f, agents_dst / f.name, _owner_of(man, "agents", f.name), "cue", conflicts, f"agents/{f.name}"):
            cue_agents.append(f.name)
    mm = target / "01_Main_Manager" / "skills"
    for d in sorted(mm.glob("mm-*")) if mm.exists() else []:
        if (d / "SKILL.md").exists() and _place(d / "SKILL.md", skills_dst / d.name / "SKILL.md", _owner_of(man, "skills", d.name), "cue",
                                                conflicts, f"skills/{d.name}"):
            cue_skills.append(d.name)
    for name in set(old.get("agents", [])) - set(agents):          # only what THIS team installed before
        (agents_dst / name).unlink(missing_ok=True)
    for name in set(old.get("skills", [])) - set(skills):
        shutil.rmtree(skills_dst / name, ignore_errors=True)
    if mm.exists():
        for name in set(man["cue"].get("skills", [])) - set(cue_skills):
            shutil.rmtree(skills_dst / name, ignore_errors=True)
        for name in set(man["cue"].get("agents", [])) - set(cue_agents):
            (agents_dst / name).unlink(missing_ok=True)
        man["cue"] = {"agents": cue_agents, "skills": cue_skills}
    man["teams"][me] = {"agents": agents, "skills": skills}
    fileio.atomic_write_json(claude / MANIFEST, man)
    return {"team": me, "agents": len(agents), "skills": len(skills), "cue_skills": len(cue_skills), "conflicts": conflicts}


def remove(root: Path, target: Path | None = None) -> dict:
    """Take one team out of .claude/: only the files its manifest record lists. Other teams, CUE and the owner's files stay."""
    root = Path(root)
    claude = (Path(target) if target else target_for(root)) / ".claude"
    man = load_manifest(claude)
    me = team_id(root)
    rec = man["teams"].pop(me, {"agents": [], "skills": []})
    for name in rec.get("agents", []):
        (claude / "agents" / name).unlink(missing_ok=True)
    for name in rec.get("skills", []):
        shutil.rmtree(claude / "skills" / name, ignore_errors=True)
    fileio.atomic_write_json(claude / MANIFEST, man)
    return {"team": me, "removed_agents": len(rec.get("agents", [])), "removed_skills": len(rec.get("skills", []))}


def check(root: Path, target: Path | None = None) -> list[str]:
    """Read-only: what is missing or out of date in .claude/ for this team (its agents and skills, recorded for it and
    identical to the repo's). [] = installed. Writes nothing (the tools.json check; an install is never a check)."""
    root = Path(root)
    claude = (Path(target) if target else target_for(root)) / ".claude"
    man = load_manifest(claude)
    rec = man["teams"].get(team_id(root), {"agents": [], "skills": []})
    bad = []
    for f in sorted((root / "agents").glob("*.md")):
        d = claude / "agents" / f.name
        if f.name not in rec.get("agents", []) or not d.is_file() or d.read_bytes() != f.read_bytes():
            bad.append(f"agents/{f.name}")
    for f in sorted((root / "skills").glob(f"{_prefix(root)}-*.md")) if (root / "skills").exists() else []:
        d = claude / "skills" / f.stem / "SKILL.md"
        if f.stem not in rec.get("skills", []) or not d.is_file() or d.read_bytes() != f.read_bytes():
            bad.append(f"skills/{f.stem}")
    return bad


def main(argv: list[str]) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    args = [a for a in argv[1:] if not a.startswith("--")]
    root = Path(args[0]) if args else Path.cwd()
    if not (root / "agents").exists():
        print("Run from a team folder such as 03_Instagram (agents/ not found).")
        return 2
    if "--check" in argv:
        from smm_core import setup_tools
        why = setup_tools.runner_user_problems()    # round 7: cleared only when the check PROVES the separate user
        if why:
            print("WARNING SHARED_OS_USER: the runner and CUE/agents share one OS user (not proven otherwise: "
                  f"{'; '.join(why[:3])}): a session running as you can roll back the ledger, its tip and its seal "
                  f"together and undo a 'no' without detection. Set up the separate runner user ({setup_tools.SEP_USER_REF}) "
                  "before unattended production use.")
        bad = check(root)
        print(f"team {team_id(root)}: " + ("installed" if not bad else f"NOT installed or out of date: {', '.join(bad[:8])}"
                                          + (f" (+{len(bad) - 8})" if len(bad) > 8 else "") + " (run python -m smm_core.install <team>)"))
        return 1 if bad else 0
    if "--remove" in argv:
        r = remove(root)
        print(f"Removed team {r['team']}: {r['removed_agents']} agents, {r['removed_skills']} skills (others untouched)")
        return 0
    r = install(root)
    print(f"Installed team {r['team']}: {r['agents']} agents, {r['skills']} skills; {r['cue_skills']} CUE skills into {target_for(root) / '.claude'}")
    for c in r["conflicts"]:
        print(f"CONFLICT {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
