"""Shared bits for the Facebook tools: put src/ (the Facebook package `fb`) and the common engine (smm_core) on the path and
make the facebook platform active, so every tool runs from any folder without an install."""
import os
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]
REPO = TEAM.parent
for _p in (REPO / "02_Common_Teams" / "engine", TEAM / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.environ.setdefault("SMM_PLATFORM", "facebook")


def root(arg: str | None = None) -> Path:
    return Path(arg or os.environ.get("SMM_ROOT") or REPO)


def activate(file: str | Path | None = None, root_: str | Path | None = None, account: str | None = None) -> None:
    """The file's own account profile (host names, niche pack, timezone; D-27)."""
    from smm_core import profile
    if account:
        d = Path(root_ or root()) / "accounts" / account
        if d.is_dir():
            profile.activate(d)
            return
    if file:
        parts = Path(file).resolve().parts
        if "accounts" in parts:
            i = len(parts) - 1 - parts[::-1].index("accounts")
            if i + 1 < len(parts):
                profile.activate(Path(*parts[:i + 2]))


def checker_args(desc: str):
    import argparse
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--file", required=True)
    p.add_argument("--account")
    p.add_argument("--root")
    p.add_argument("--niche", default=None)
    return p


def report(name: str, fails: list[str], warns: list[str] | None = None) -> int:
    for w in warns or []:
        print(f"WARN {w}")
    if fails:
        print(f"{name}: FAIL")
        for f in fails:
            print(f"- {f}")
        return 1
    print(f"{name}: PASS")
    return 0
