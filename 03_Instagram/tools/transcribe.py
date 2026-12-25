"""Transcribe new episode videos with free Whisper (owner rule C-45). No AI tokens.

    python3 03_Instagram/tools/transcribe.py --account A [--max N]
    python3 03_Instagram/tools/transcribe.py --warm [--model small]     download the model once (setup does this)

Reads the video inbox (accounts/A/instagram/config.json "video_inbox": the local path of the Drive folder INPUT/01_VIDEO,
synced by Google Drive for Desktop, or the drive_fetch cache in the cloud). For each video without a transcript, writes
accounts/A/instagram/episodes/<video name>/transcript.txt with one "[hh:mm:ss] text" line per segment, and words.txt with
"start end word" lines (word end times, so clip-finder can cut on a word end, G7).
- At most --max videos per run (the runner passes 1: a long podcast never blocks the tick).
- A file changed in the last 10 minutes is still syncing from Drive: skipped this run, never half-transcribed.
- One bad or unreadable file fails only itself: episodes/<name>/failed.txt counts the tries; after 3 it is skipped
  (delete failed.txt to try again). The model is loaded once per run. The video itself is never copied or changed.
Uses faster-whisper if installed, else the `whisper` command (with a time limit). Missing both: NEED FASTER_WHISPER.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import fileio  # noqa: E402

VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".mp3", ".wav", ".m4a"}
SETTLE_S = int(os.environ.get("SMM_SETTLE_S", "600"))       # tests set 0
MAX_TRIES = 3
_MODEL = {}


def stamp(s):
    s = int(s)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def model(name):
    if name not in _MODEL:                                   # about 500 MB: loaded once per run, not per video
        from faster_whisper import WhisperModel
        _MODEL[name] = WhisperModel(name, compute_type="int8")
    return _MODEL[name]


def with_faster_whisper(path, name):
    segs, _ = model(name).transcribe(str(path), word_timestamps=True)
    return [(s.start, s.text.strip(), [(w.start, w.end, w.word.strip()) for w in (s.words or [])]) for s in segs]


def with_cli(path, name):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["whisper", str(path), "--model", name, "--output_format", "json", "--output_dir", d],
                       check=True, capture_output=True, timeout=3 * 3600)
        data = json.loads(next(Path(d).glob("*.json")).read_text(encoding="utf-8"))
    return [(s["start"], s["text"].strip(), []) for s in data["segments"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account")
    ap.add_argument("--model", default="small")
    ap.add_argument("--warm", action="store_true")
    ap.add_argument("--max", type=int, default=0, help="at most this many videos this run (0 = all)")
    a = ap.parse_args()
    if a.warm:
        try:
            model(a.model)
        except ImportError:
            sys.exit("NEED FASTER_WHISPER: cd 03_Instagram && python3 -m smm.setup_tools (or: python3 -m pip install faster-whisper)")
        print(f"model {a.model} ready")
        return 0
    if not a.account:
        ap.error("--account is required")
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    ig = root / "accounts" / fileio.check_account(a.account) / "instagram"
    cfg = fileio.load_json(ig / "config.json", {})
    inbox = Path(cfg.get("video_inbox", "") or "")
    if not cfg.get("video_inbox") or not inbox.is_dir():
        sys.exit("NEED VIDEO_INBOX: set \"video_inbox\" in accounts/<a>/instagram/config.json to the synced Drive folder INPUT/01_VIDEO")
    if os.environ.get("SMM_HIDE_MODULES") and "faster_whisper" in os.environ["SMM_HIDE_MODULES"].split(","):
        engine = with_cli if shutil.which("whisper") else None
    else:
        try:
            import faster_whisper  # noqa: F401
            engine = with_faster_whisper
        except ImportError:
            engine = with_cli if shutil.which("whisper") else None
    now = time.time()
    todo, settling, given_up = [], 0, 0
    for v in sorted(inbox.iterdir()):
        if v.suffix.lower() not in VIDEO or v.name.startswith(".") or (ig / "episodes" / v.stem / "transcript.txt").exists():
            continue
        if now - v.stat().st_mtime < SETTLE_S:
            settling += 1
            continue
        fail = ig / "episodes" / v.stem / "failed.txt"
        tries = int((fail.read_text(encoding="utf-8").split()[:1] or ["0"])[0]) if fail.exists() else 0
        if tries >= MAX_TRIES:
            given_up += 1
            continue
        todo.append(v)
    if todo and engine is None:
        sys.exit("NEED FASTER_WHISPER: free Whisper is not installed. Fix: cd 03_Instagram && python3 -m smm.setup_tools --account " + a.account + " (or: python3 -m pip install faster-whisper)")
    if a.max:
        todo = todo[: a.max]
    done = 0
    for v in todo:
        out = ig / "episodes" / v.stem
        out.mkdir(parents=True, exist_ok=True)
        try:
            segs = engine(v, a.model)
        except Exception as e:                                   # one bad file never stops the others or the job
            fail = out / "failed.txt"
            tries = int((fail.read_text(encoding="utf-8").split()[:1] or ["0"])[0]) + 1 if fail.exists() else 1
            fileio.atomic_write_text(fail, f"{tries} {type(e).__name__}: {str(e)[:200]}\n")
            print(f"skipped {v.name}: {type(e).__name__} (try {tries} of {MAX_TRIES})")
            continue
        words = [f"{w0:.2f} {w1:.2f} {w}" for _, _, ws in segs for w0, w1, w in ws]
        if words:
            fileio.atomic_write_text(out / "words.txt", "\n".join(words) + "\n")
        fileio.atomic_write_text(out / "source.txt", str(v) + "\n")
        fileio.atomic_write_text(out / "transcript.txt", "\n".join(f"[{stamp(t)}] {x}" for t, x, _ in segs) + "\n")   # last: the trigger
        (out / "failed.txt").unlink(missing_ok=True)
        print(f"transcribed {v.name}: {len(segs)} segments")
        done += 1
    notes = []
    if settling:
        notes.append(f"{settling} still syncing (changed in the last 10 min)")
    if given_up:
        notes.append(f"{given_up} skipped after {MAX_TRIES} failed tries (delete episodes/<name>/failed.txt to retry)")
    print(("no new videos" if not done else f"DONE: {done} transcribed") + (f"; {'; '.join(notes)}" if notes else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
