#!/usr/bin/env python3
"""Episode transcripts for the YouTube team (moment list, chapters, Shorts; skill yt-22). Free Whisper, 0 tokens.

    python3 04_YouTube/tools/transcribe.py --account A [--max 1]

For each video in the video inbox (accounts/A/youtube/config.json "video_inbox" = INPUT/01_VIDEO, the same raw episode
the Instagram team reads) without accounts/A/youtube/episodes/<name>/transcript.txt:
  1. the Instagram team already transcribed it (accounts/A/instagram/episodes/<name>/): copied, never transcribed twice;
  2. else faster-whisper (if installed) writes "[hh:mm:ss] text" lines; missing: NEED FASTER_WHISPER.
A file changed in the last 10 minutes is still syncing (skipped this run). The video is never copied or changed (D-21).
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

import _common

VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".mp3", ".wav", ".m4a"}
SETTLE_S = int(os.environ.get("SMM_SETTLE_S", "600"))


def stamp(s):
    s = int(s)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def whisper(path: Path) -> str:
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("SMM_WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(path), vad_filter=True)
    return "".join(f"[{stamp(s.start)}] {s.text.strip()}\n" for s in segs)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--max", type=int, default=1)
    a = ap.parse_args(argv)
    from smm_core import fileio
    acc = _common.root() / "accounts" / fileio.check_account(a.account)
    ig = acc / "youtube"
    cfg = fileio.load_config(ig) if (ig / "config.json").exists() else {}
    inbox = Path(cfg.get("video_inbox") or "")
    if not cfg.get("video_inbox") or not inbox.is_dir():
        print("NEED VIDEO_INBOX: set \"video_inbox\" in accounts/<a>/youtube/config.json to the synced Drive folder INPUT/01_VIDEO")
        return 3
    done = copied = 0
    for v in sorted(inbox.iterdir()):
        if done >= a.max:
            break
        if v.suffix.lower() not in VIDEO or v.name.startswith(".") or time.time() - v.stat().st_mtime < SETTLE_S:
            continue
        out = ig / "episodes" / v.stem / "transcript.txt"
        if out.exists():
            continue
        twin = acc / "instagram" / "episodes" / v.stem / "transcript.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        if twin.exists():
            shutil.copy(twin, out)
            copied += 1
            continue
        try:
            text = whisper(v)
        except ImportError:
            print("NEED FASTER_WHISPER: python3 -m smm.setup_tools --account <a> installs it (free)")
            return 3
        fileio.atomic_write_text(out, text)
        done += 1
    print(f"transcribed {done}, reused {copied} from the Instagram team")
    return 0


if __name__ == "__main__":
    sys.exit(main())
