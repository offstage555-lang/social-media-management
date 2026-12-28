#!/usr/bin/env python3
"""Thumbnail and Shorts-cover frame candidates from the edited long video (skill yt-24). ffmpeg only, 0 tokens.

    python3 04_YouTube/tools/thumb_frames.py --account A [--every 90] [--max-videos 2]

For each video in the edited inbox (INPUT/02_EDITED/youtube) without media/<name>/frames/: one JPEG frame every
--every seconds (default 90 s; a 1-hour episode gives about 40) into accounts/A/youtube/media/<name>/frames/fNNNN_<mm-ss>.jpg
and an INDEX.md. The thumbnail agent picks real frames (both people, idle and lightly smiling, shoulders in view);
nothing is generated or changed (PLAYBOOK §5). No ffmpeg: NEED FFMPEG.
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
    ap.add_argument("--every", type=int, default=90)
    ap.add_argument("--max-videos", type=int, default=2)
    a = ap.parse_args(argv)
    from smm_core import fileio
    from yt import media_spec
    ig = _common.root() / "accounts" / fileio.check_account(a.account) / "youtube"
    cfg = fileio.load_config(ig) if (ig / "config.json").exists() else {}
    inbox = Path(cfg.get("edited_inbox") or "")
    if not cfg.get("edited_inbox") or not inbox.is_dir():
        print("NEED EDITED_INBOX: set \"edited_inbox\" in accounts/<a>/youtube/config.json (INPUT/02_EDITED/youtube)")
        return 3
    ff = shutil.which("ffmpeg")
    if not ff:
        print("NEED FFMPEG: python3 -m smm.setup_tools --account <a> installs it (free)")
        return 3
    n = 0
    for v in sorted(inbox.iterdir()):
        if n >= a.max_videos or v.suffix.lower() not in VIDEO or v.name.startswith("."):
            continue
        out = ig / "media" / v.stem / "frames"
        if out.is_dir() and any(out.iterdir()):
            continue
        info = media_spec.probe(v)
        if info.get("error") or info.get("duration", 0) <= 180:
            continue                                     # Shorts: the owner picks the cover frame in the app
        out.mkdir(parents=True, exist_ok=True)
        idx = ["# Frames of " + v.name, "", "| File | Time |", "| --- | --- |"]
        t = 5
        while t < info["duration"]:
            name = f"f{t:05d}_{t // 60:02d}-{t % 60:02d}.jpg"
            subprocess.run([ff, "-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1", "-q:v", "3", str(out / name)],
                           capture_output=True, timeout=120)
            if (out / name).exists():
                idx.append(f"| frames/{name} | {t // 60}:{t % 60:02d} |")
            t += a.every
        fileio.atomic_write_text(ig / "media" / v.stem / "INDEX.md", "\n".join(idx) + "\n")
        n += 1
    print(f"frames for {n} video(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
