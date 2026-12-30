#!/usr/bin/env python3
"""Episode transcripts and the shared clip lists for the LinkedIn team (skills li-13, li-16). 0 tokens.

    python3 06_LinkedIn/tools/transcribe.py --account A [--max 1]

For each video in the video inbox (accounts/A/linkedin/config.json "video_inbox" = INPUT/01_VIDEO, the same raw episode
the Instagram, YouTube and Facebook teams read) without accounts/A/linkedin/episodes/<name>/transcript.txt:
  1. the Instagram, YouTube or Facebook team already transcribed it (accounts/A/<team>/episodes/<name>/): copied, never twice;
  2. else faster-whisper (if installed) writes "[hh:mm:ss] text" lines; missing: NEED FASTER_WHISPER.
The other teams' clip lists of the same episode (accounts/A/<instagram, youtube, facebook>/clips/<name>.md)
are copied to accounts/A/linkedin/episodes/<name>/shared_clips_<team>.md: the LI clip finder picks from them (one clip
list per episode, D-21). A file changed in the last 10 minutes is still syncing (skipped). Video is never changed.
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
TEAMS = ("instagram", "youtube", "facebook")


def stamp(s):
    s = int(s)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def whisper(path: Path) -> str:
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("SMM_WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(path), vad_filter=True)
    return "".join(f"[{stamp(s.start)}] {s.text.strip()}\n" for s in segs)


def share_clip_lists(acc: Path, li: Path) -> int:
    """Copy every newer clip list of the other teams into the episode folder (never an agent's job)."""
    n = 0
    for team in TEAMS:
        for f in sorted((acc / team / "clips").glob("*.md")):
            ep = li / "episodes" / f.stem
            if not ep.is_dir():
                continue
            dst = ep / f"shared_clips_{team}.md"
            if not dst.exists() or dst.stat().st_mtime < f.stat().st_mtime:
                shutil.copy(f, dst)
                n += 1
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--max", type=int, default=1)
    a = ap.parse_args(argv)
    from smm_core import fileio
    acc = _common.root() / "accounts" / fileio.check_account(a.account)
    li = acc / "linkedin"
    cfg = fileio.load_config(li) if (li / "config.json").exists() else {}
    inbox = Path(cfg.get("video_inbox") or "")
    if not cfg.get("video_inbox") or not inbox.is_dir():
        print("NEED VIDEO_INBOX: set \"video_inbox\" in accounts/<a>/linkedin/config.json to the synced Drive folder INPUT/01_VIDEO")
        return 3
    done = copied = 0
    for v in sorted(inbox.iterdir()):
        if done >= a.max:
            break
        if v.suffix.lower() not in VIDEO or v.name.startswith(".") or time.time() - v.stat().st_mtime < SETTLE_S:
            continue
        out = li / "episodes" / v.stem / "transcript.txt"
        if out.exists():
            continue
        twin = next((acc / t / "episodes" / v.stem / "transcript.txt" for t in TEAMS if (acc / t / "episodes" / v.stem / "transcript.txt").exists()), None)
        out.parent.mkdir(parents=True, exist_ok=True)
        if twin:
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
    shared = share_clip_lists(acc, li)
    print(f"transcribed {done}, reused {copied} from the other teams, {shared} shared clip list(s) copied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
