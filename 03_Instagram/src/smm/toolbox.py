"""Read team/tools.json (the one list of tools) and give Python jobs a clear NEED line when a dependency is missing.

    from smm import toolbox
    toolbox.need_bin("ffmpeg")          # exits with "NEED FFMPEG: ... Fix: python3 -m smm.setup_tools --account <a>"
    if toolbox.have_module("cv2"): ...  # optional extras: use when present, skip quietly when not

Standard library only.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[2]          # 03_Instagram
TOOLS_JSON = TEAM / "team" / "tools.json"
SETUP = "cd 03_Instagram && python3 -m smm.setup_tools --account {account}   (or from the repo root: ./install.sh {account})"


def load() -> dict:
    return json.loads(TOOLS_JSON.read_text(encoding="utf-8"))


def by_id() -> dict[str, dict]:
    d = load()
    return {t["id"]: t for t in d["tools"] + d.get("jobs", [])}


def have_bin(name: str) -> bool:
    return shutil.which(name) is not None


def have_module(name: str) -> bool:
    if os.environ.get("SMM_HIDE_MODULES") and name in os.environ["SMM_HIDE_MODULES"].split(","):
        return False                                 # tests simulate a missing library
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def need_line(tool_id: str, account: str = "<a>") -> str:
    t = by_id().get(tool_id, {})
    inst = (t.get("install") or {}).get("macos", "").replace("{python}", "python3").replace("{team}", ".")
    alt = f"; just this tool: {inst}" if inst and not t.get("install", {}).get("shell") else ""
    return (f"NEED {tool_id.upper().replace('-', '_')}: {t.get('name', tool_id)} is not ready ({t.get('purpose', '')[:90]}). "
            f"Fix: {SETUP.format(account=account)}{alt}")


def need(tool_id: str, account: str = "<a>") -> None:
    print(need_line(tool_id, account))
    sys.exit(3)


def need_bin(name: str, tool_id: str | None = None, account: str = "<a>") -> str:
    p = shutil.which(name)
    if not p:
        need(tool_id or name, account)
    return p


def need_module(module: str, tool_id: str, account: str = "<a>") -> None:
    if not have_module(module):
        need(tool_id, account)


def for_agent(agent: str) -> list[dict]:
    """Tools and jobs whose used_by.agents names this agent (tools.json order)."""
    d = load()
    return [t for t in d["tools"] + d.get("jobs", []) if agent in t.get("used_by", {}).get("agents", [])]


def for_skill(skill: str) -> list[dict]:
    d = load()
    pre = skill[:5]
    return [t for t in d["tools"] + d.get("jobs", []) if any(s == skill or s[:5] == pre for s in t.get("used_by", {}).get("skills", []))]
