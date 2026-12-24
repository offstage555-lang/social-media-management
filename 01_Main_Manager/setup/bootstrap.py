#!/usr/bin/env python3
"""Thin wrapper: install, check and log in every tool from 03_Instagram/team/tools.json.

    python3 01_Main_Manager/setup/bootstrap.py --account <a> [--check | --yes | --verify | --list | --launchd]

Same as `python3 -m smm.setup_tools ...` run from 03_Instagram/ (see that module for the details).
The one-command installer for a new Mac is ./install.sh at the repo root.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_Instagram" / "src"))
from smm import setup_tools  # noqa: E402

if __name__ == "__main__":
    sys.exit(setup_tools.main(sys.argv[1:]))
