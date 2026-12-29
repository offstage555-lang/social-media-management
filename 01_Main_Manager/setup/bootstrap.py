#!/usr/bin/env python3
"""Thin wrapper: install, check and log in every tool from 03_Instagram/team/tools.json.

    python3 01_Main_Manager/setup/bootstrap.py --account <a> [--check | --yes | --verify | --list | --launchd]

Same as `python3 -m smm.setup_tools ...` run from 03_Instagram/ (see that module for the details).
The one-command installer on any machine is `python3 install.py <a>` at the repo root (install.sh / install.ps1 wrap it).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "02_Common_Teams" / "engine"))
from smm_core import setup_tools  # noqa: E402  (the common engine; SMM_PLATFORM picks the team, D-27)

if __name__ == "__main__":
    sys.exit(setup_tools.main(sys.argv[1:]))
