#!/usr/bin/env python3
"""Old setup wizard, kept as a thin alias (D-19): setup is now one list (03_Instagram/team/tools.json)
and one tool (smm.setup_tools). Run from the repo root.

  python3 01_Main_Manager/setup/setup_wizard.py --account A status   ->  smm.setup_tools --check
  python3 01_Main_Manager/setup/setup_wizard.py --account A next     ->  smm.setup_tools (installs free tools, then the next login)
  python3 01_Main_Manager/setup/setup_wizard.py --account A verify   ->  smm.setup_tools --verify
"""
import subprocess
import sys
from pathlib import Path

IG = Path(__file__).resolve().parents[2] / "03_Instagram"
MAP = {"status": ["--check"], "next": [], "verify": ["--verify"], "list": ["--list"]}


def main(argv):
    if "skip" in argv:
        sys.exit("setup_wizard: skip is gone; an optional tool that is not ready only gives a NEED line. See smm.setup_tools --check.")
    if any(a == "--step" or a.startswith("--step=") for a in argv):
        sys.exit("setup_wizard: --step is gone; smm.setup_tools walks every step in order (use --only <tool id> for one).")
    cmd = next((a for a in argv if a in MAP), "status")
    rest = [a for a in argv if a not in MAP]
    sys.exit(subprocess.call([sys.executable, "-m", "smm.setup_tools", *MAP[cmd], *rest], cwd=IG,
                             env={**__import__("os").environ, "PYTHONPATH": str(IG / "src")}))


if __name__ == "__main__":
    main(sys.argv[1:])
