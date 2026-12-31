"""Round 8 (FR8-M1): a time override (`--now`, SMM_NOW) is for fake and test mode only. Outside it, sends and decisions use
the real clock: a `--now` far from it is refused (exit 2) and logged in each team's errors (CUE's report, Problems)."""
from __future__ import annotations

import os
from pathlib import Path

from smm_core import fileio


def refused(value: str | None, what: str, account: str = "") -> str:
    """'' when `value` may be used; else the reason, printed and logged."""
    if not value:
        return ""
    t = fileio.parse_time(value)
    if t is None:
        return ""
    why = fileio.clock_override_problem(t, what)
    if not why:
        return ""
    print(f"REFUSED: {why}")
    if account:
        try:
            from smm_core import registry
            root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[3])
            for b in sorted((root / "accounts" / fileio.check_account(account)).glob("*/board")):
                registry.log(b / "errors.csv", "clock", "clock_override", why[:300], 1)
        except Exception:
            pass
    return why
