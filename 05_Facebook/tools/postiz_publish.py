#!/usr/bin/env python3
"""The Facebook team's entry to the ONE Postiz sender (D-20): 02_Common_Teams/engine/smm_core/postiz_publish.py.

    python3 05_Facebook/tools/postiz_publish.py --account A send --file <post.md> [--dry-run]
    python3 05_Facebook/tools/postiz_publish.py --account A channels [--save facebook=<id>]
    python3 05_Facebook/tools/postiz_publish.py --account A reconcile | cancel | hold | withdraw | health

The runner calls this file for publish-due when SMM_PLATFORM=facebook. The engine builds the Facebook settings
(post_type, title, url, text_format_preset_id, made_with_ai) through the postiz_settings hook. Every guard of the engine
stays: the owner's yes for this exact version (sha256), media unchanged since the yes, refused inside an agent run and
under PAUSE. Page only: Postiz has no Groups (FF-07).
"""
import os
import sys

os.environ["SMM_PLATFORM"] = os.environ.get("SMM_PLATFORM") or "facebook"
import _common  # noqa: E402,F401

PLATFORM_CMDS = ("send", "reconcile", "cancel", "withdraw", "hold")


def with_platform(argv: list[str], pid: str = "facebook") -> list[str]:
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
