#!/usr/bin/env python3
"""Cover and card frame candidates from the edited LinkedIn videos (skills li-21, li-22). ffmpeg only, 0 tokens.

    python3 06_LinkedIn/tools/cover_frames.py --account A [--every 20] [--max-videos 3]

For each video in the edited inbox (INPUT/02_EDITED/linkedin) without media/<name>/frames/: one JPEG frame every
--every seconds (default 20 s for a clip, 90 s for a full episode) into accounts/A/linkedin/media/<name>/frames/ and an
INDEX.md. The writer picks REAL frames for covers and quote cards (exact faces, guest and host, shoulders in view, idle
and lightly smiling, never mid-speech); nothing is generated or changed (LC-11). No ffmpeg: NEED FFMPEG.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import _common

VIDEO = {".mp4", ".mov", ".m4v"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--every", type=int, default=20)
    ap.add_argument("--max-videos", type=int, default=3)
    a = ap.parse_args(argv)
    from smm_core import fileio
    from li import media_spec
    li = _common.root() / "accounts" / fileio.check_account(a.account) / "linkedin"
    cfg = fileio.load_config(li) if (li / "config.json").exists() else {}
    inbox = Path(cfg.get("edited_inbox") or "")
    if not cfg.get("edited_inbox") or not inbox.is_dir():
        print("NEED EDITED_INBOX: set \"edited_inbox\" in accounts/<a>/linkedin/config.json (INPUT/02_EDITED/linkedin)")
        return 3
    ff = shutil.which("ffmpeg")
    if not ff:
        print("NEED FFMPEG: python3 -m smm.setup_tools --account <a> installs it (free)")
        return 3
    n = 0
    for v in sorted(inbox.iterdir()):
        if n >= a.max_videos or v.suffix.lower() not in VIDEO or v.name.startswith("."):
            continue
        out = li / "media" / v.stem / "frames"
        if out.is_dir() and any(out.iterdir()):
            continue
        info = media_spec.probe(v)
        if info.get("error"):
            continue
        every = a.every if info.get("duration", 0) <= 300 else 90
        out.mkdir(parents=True, exist_ok=True)
        idx = ["# Frames of " + v.name, "", "| File | Time |", "| --- | --- |"]
        t = 1
        while t < max(2, info["duration"]):
            name = f"f{t:05d}_{t // 60:02d}-{t % 60:02d}.jpg"
            subprocess.run([ff, "-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1", "-q:v", "3", str(out / name)],
                           capture_output=True, timeout=120)
            if (out / name).exists():
                idx.append(f"| frames/{name} | {t // 60}:{t % 60:02d} |")
            t += every
        fileio.atomic_write_text(li / "media" / v.stem / "INDEX.md", "\n".join(idx) + "\n")
        n += 1
    print(f"frames for {n} video(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
