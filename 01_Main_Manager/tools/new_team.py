#!/usr/bin/env python3
"""new_team.py — start a new platform team folder in the master repo, laid out like 04_YouTube (the newest reference team).

Run from the repo root (any OS):

  python3 01_Main_Manager/tools/new_team.py --folder 04_YouTube --platform YouTube --prefix YT --agents 7
  python3 01_Main_Manager/tools/new_team.py --folder 02_Common_Teams/Video_Editing --platform "Video editing" --prefix VE --agents 3 --common

Only with the owner's yes (root CLAUDE.md). It never overwrites an existing file. The team starts as "planned": CUE and
the installer skip it until its platform.json says "built": true (D-27). Layout written: README.md, then every file of
02_Common_Teams/platform_template/ with the names filled in (CLAUDE.md, CHANGELOG.md, pyproject.toml, platform.json
built: false, team/ with src/roster_src.py, rules/, agents/<id>-manager.md, src/<prefix>/<prefix>_jobs.py (the jobs
hook), tools/_common.py + postiz_publish.py, tests/, accounts/_template/, docs/, workflows/, templates/; a --common team
gets no platform.json, src/ or Postiz tool).
Every team reads the shared core rules in 02_Common_Teams/core_rules/ and schedules through Postiz (D-20).
Standard library only.
"""
import argparse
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
Built like `04_YouTube` (the newest reference team): agents/, skills/, rules/, team/jobs.json (the one schedule),
team/tools.json (the one tool list), docs/DECISIONS.md, tests/. Scheduling goes through Postiz (D-20); media come from
the owner's model through Drive `INPUT/02_EDITED/<platform>` (D-21); the system runs on any deploy target (D-22).
The layout is the YouTube team's (`04_YouTube/`), copied from `02_Common_Teams/platform_template/`.
When it is built: update INSTALL_GUIDE.md sections 3, 4 and the Deploy targets in the same change.
""")
    pid = re.sub(r"[^a-z0-9_]", "_", a.platform.lower()).strip("_") or "platform"
    pkg = a.prefix.lower()
    tpl = ROOT / "02_Common_Teams" / "platform_template"
    common_skip = ("platform.json", "src/", "tools/postiz_publish.py", "tests/test_platform.py", "accounts/")

    def fill(s: str) -> str:
        s = s.replace("PLATFORM_ID", pid).replace("PLATFORM_NAME", a.platform).replace("PKG", pkg).replace("px-", f"{pkg}-")
        return re.sub(r"\bPX(?=\b|[-_])", a.prefix, s)

    for f in sorted(tpl.rglob("*")):                   # D-27: the template has the YouTube team's layout
        rel = f.relative_to(tpl).as_posix()
        caches = ("__pycache__", ".ruff_cache", ".pytest_cache")
        if not f.is_file() or any(c in rel.split("/") for c in caches) or rel == "README.md" or (a.common and rel.startswith(common_skip)):
            continue
        write(t / fill(rel), fill(f.read_text(encoding="utf-8")))
    for d in ("agents", "skills", "templates", "workflows", "tests"):
        if not (t / d).exists():
            write(t / d / ".gitkeep", "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
