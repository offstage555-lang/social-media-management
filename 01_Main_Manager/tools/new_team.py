#!/usr/bin/env python3
"""new_team.py — start a new platform team folder in the master repo, laid out like 03_Instagram (the reference team).

Run from the repo root (any OS):

  python3 01_Main_Manager/tools/new_team.py --folder 04_YouTube --platform YouTube --prefix YT --agents 7
  python3 01_Main_Manager/tools/new_team.py --folder 02_Common_Teams/Video_Editing --platform "Video editing" --prefix VE --agents 3 --common

Only with the owner's yes (root CLAUDE.md). It never overwrites an existing file. The team starts as "planned": CUE and
the installer skip it until its platform.json says "built": true (D-27). Layout written (all empty stubs):
  README.md, CLAUDE.md, rules/CONSTITUTION.md, rules/PLATFORM_FACTS.md, team/jobs.json, team/roster.json,
  team/tools.json, agents/, skills/, docs/DECISIONS.md, workflows/, templates/, tests/, accounts/_template/,
  platform.json (from 02_Common_Teams/platform_template/, built: false; D-27)
Every team reads the shared core rules in 02_Common_Teams/core_rules/ and schedules through Postiz (D-20).
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # repo root
FOLDER_RE = re.compile(r"^((0[4-9]|[1-9][0-9])_[A-Za-z][A-Za-z0-9_]{1,30}|02_Common_Teams/[A-Za-z][A-Za-z0-9_]{1,30})$")


def write(p: Path, text: str) -> None:
    if p.exists():
        print(f"keep  {p.relative_to(ROOT).as_posix()}")
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print(f"new   {p.relative_to(ROOT).as_posix()}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--folder", required=True, help="repo folder, e.g. 04_YouTube or 02_Common_Teams/Video_Editing")
    ap.add_argument("--platform", required=True)
    ap.add_argument("--prefix", required=True, help="agent ID prefix, e.g. YT")
    ap.add_argument("--agents", type=int, default=7, help="planned number of agents (at least 1)")
    ap.add_argument("--common", action="store_true", help="a common team serving all platform teams")
    a = ap.parse_args(argv)
    if not FOLDER_RE.match(a.folder):
        ap.error("--folder: 04_<Name> .. 99_<Name>, or 02_Common_Teams/<Name> (letters, digits, _); never a path outside the repo")
    if a.agents < 1:
        ap.error("--agents must be at least 1")
    if not re.fullmatch(r"[A-Z]{2,3}", a.prefix):
        ap.error("--prefix: 2-3 capital letters, e.g. YT")
    t = (ROOT / a.folder).resolve()
    if ROOT.resolve() not in t.parents:
        ap.error("--folder must stay inside the repo")
    lead = f"{a.prefix}-00"
    kind = "common team (serves every platform team)" if a.common else f"{a.platform} platform team"
    last = f"{a.prefix}-{a.agents - 1:02d}" if a.agents > 1 else lead
    write(t / "README.md", f"""# {a.folder} — {a.platform} ({kind})

Status: **planned** (not installable yet). Planned agents: {a.agents} ({lead} to {last}), led by {lead}.
Built like `03_Instagram` (the reference team): agents/, skills/, rules/, team/jobs.json (the one schedule),
team/tools.json (the one tool list), docs/DECISIONS.md, tests/. Scheduling goes through Postiz (D-20); media come from
the owner's model through Drive `INPUT/02_EDITED/<platform>` (D-21); the system runs on any deploy target (D-22).
When it is built: update INSTALL_GUIDE.md sections 3, 4 and the Deploy targets in the same change.
""")
    write(t / "CLAUDE.md", f"""# {a.platform} team ({a.prefix}) — planned

Not active yet. Do not start work here without the owner's yes (root CLAUDE.md). When built, this file tells CUE how
to work with the {a.platform} team, like `03_Instagram/CLAUDE.md`. All teams follow the shared core rules in
`02_Common_Teams/core_rules/`.
""")
    write(t / "rules" / "CONSTITUTION.md", f"""# {a.platform} team constitution (draft)

- T1. The shared core rules in `02_Common_Teams/core_rules/` apply to every {a.prefix} agent; owner clauses win except safety.
- T2. Platform behaviour only from `rules/PLATFORM_FACTS.md` (dated, sourced); refreshed weekly.
- T3. Nothing is posted, sent or spent without the owner's yes for that exact version; the system sends it (D-14, D-18, D-20).
""")
    write(t / "rules" / "PLATFORM_FACTS.md", f"# {a.platform} platform facts\n\nEach fact: statement, source link, date checked. Empty until research.\n")
    write(t / "team" / "jobs.json", json.dumps({"note": "the one schedule of this team (see 03_Instagram/team/jobs.json)",
                                                "timezone": "account", "jobs": []}, indent=1) + "\n")
    write(t / "team" / "roster.json", json.dumps({"version": "0.0.0", "agents": {}, "deliverables": []}, indent=1) + "\n")
    write(t / "team" / "tools.json", json.dumps({"version": 1, "note": "the one tool list of this team", "tools": [], "jobs": []}, indent=1) + "\n")
    write(t / "docs" / "DECISIONS.md", f"# {a.platform} team decisions\n\nThe owner's decisions for this team (D-nn), as in 03_Instagram/docs/DECISIONS.md.\n")
    write(t / "accounts" / "_template" / ".env.example", "# names only; values go through 01_Main_Manager/setup/set_secret.py\n")
    for d in ("agents", "skills", "templates", "workflows", "tests"):
        write(t / d / ".gitkeep", "")
    if not a.common:                                    # D-27: the platform interface the engine discovers
        pid = re.sub(r"[^a-z0-9_]", "_", a.platform.lower()).strip("_") or "platform"
        tpl = (ROOT / "02_Common_Teams" / "platform_template" / "platform.json").read_text(encoding="utf-8")
        write(t / "platform.json", tpl.replace("PLATFORM_ID", pid).replace("PLATFORM_NAME", a.platform).replace('"PX"', f'"{a.prefix}"'))
        mgr = (ROOT / "02_Common_Teams" / "platform_template" / "agents" / "PLATFORM_ID-manager.md").read_text(encoding="utf-8")
        write(t / "agents" / f"{pid}-manager.md", mgr.replace("PLATFORM_ID", pid).replace("PLATFORM_NAME", a.platform))
    return 0


if __name__ == "__main__":
    sys.exit(main())
