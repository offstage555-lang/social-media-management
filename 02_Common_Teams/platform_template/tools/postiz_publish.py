#!/usr/bin/env python3
"""The PLATFORM_NAME team's entry to the ONE Postiz sender (D-20): 02_Common_Teams/engine/smm_core/postiz_publish.py.

    python3 <team>/tools/postiz_publish.py --account A send --file <post.md> [--dry-run]
    python3 <team>/tools/postiz_publish.py --account A channels [--save PLATFORM_ID=<id>]
    python3 <team>/tools/postiz_publish.py --account A reconcile | cancel | hold | withdraw | health

Every guard stays in the engine: the owner's yes for this exact version (sha256), media unchanged since the yes, refused
inside an agent run and under PAUSE.
"""
import os
import sys

os.environ["SMM_PLATFORM"] = os.environ.get("SMM_PLATFORM") or "PLATFORM_ID"
import _common  # noqa: E402,F401

PLATFORM_CMDS = ("send", "reconcile", "cancel", "withdraw", "hold")


def with_platform(argv: list[str], pid: str) -> list[str]:
    argv = list(argv)
    cmd = next((i for i, a in enumerate(argv) if a in PLATFORM_CMDS), None)
    if cmd is not None and "--platform" not in argv:
        argv[cmd + 1:cmd + 1] = ["--platform", pid]
    return argv


def main(argv=None) -> int:
    from smm_core import postiz_publish as pp
    return pp.main(with_platform(sys.argv[1:] if argv is None else argv, os.environ["SMM_PLATFORM"]))


if __name__ == "__main__":
    sys.exit(main())
