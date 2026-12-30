#!/usr/bin/env python3
"""The LinkedIn team's entry to the ONE Postiz sender (D-20): 02_Common_Teams/engine/smm_core/postiz_publish.py.

    python3 06_LinkedIn/tools/postiz_publish.py --account A send --file <post.md> [--dry-run]
    python3 06_LinkedIn/tools/postiz_publish.py --account A channels [--save linkedin=<id>]
    python3 06_LinkedIn/tools/postiz_publish.py --account A reconcile | cancel | hold | withdraw | health

The runner calls this file for publish-due when SMM_PLATFORM=linkedin. Two channels (D-37, LD-01): `linkedin` (the
host's profile) and `linkedin-page` (the company Page); the engine picks the post's own channel from its 'Author:' line
(postiz_settings.channel_key) and never falls back to the other. Save them with `channels --save linkedin=<id>` and
`channels --save linkedin-page=<id>`. Polls and newsletters never go to Postiz (post_check.route). Every guard of the
engine stays: the owner's yes for this exact version (sha256), the host's own yes for a HOST post when the host is not
the owner, media unchanged since the yes, refused inside an agent run and under PAUSE.
"""
import os
import sys

os.environ["SMM_PLATFORM"] = os.environ.get("SMM_PLATFORM") or "linkedin"
import _common  # noqa: E402,F401

PLATFORM_CMDS = ("send", "reconcile", "cancel", "withdraw", "hold")


def with_platform(argv: list[str], pid: str = "linkedin") -> list[str]:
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
