"""Transcribe new episode videos with free Whisper (owner rule C-45). No AI tokens.

    python3 03_Instagram/tools/transcribe.py --account A

Reads the video inbox (accounts/A/instagram/config.json "video_inbox": the local path of the Drive folder INPUT/01_VIDEO,
synced by Google Drive for Desktop). For each video without a transcript, writes
accounts/A/instagram/episodes/<video name>/transcript.txt with one "[hh:mm:ss] text" line per segment.
The video itself is never copied or changed. Uses faster-whisper if installed, else the `whisper` command.
Missing both: exits with NEED TRANSCRIBER and the install line.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".mp3", ".wav", ".m4a"}


def stamp(s):
    s = int(s); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def with_faster_whisper(path, model):
    from faster_whisper import WhisperModel  # noqa
    segs, _ = WhisperModel(model, compute_type="int8").transcribe(str(path))
    return [(s.start, s.text.strip()) for s in segs]


def with_cli(path, model):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["whisper", str(path), "--model", model, "--output_format", "json", "--output_dir", d], check=True, capture_output=True)
        data = json.loads(next(Path(d).glob("*.json")).read_text())
    return [(s["start"], s["text"].strip()) for s in data["segments"]]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--account", required=True); ap.add_argument("--model", default="small"); a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    ig = root / "accounts" / a.account / "instagram"
    cfg = json.loads((ig / "config.json").read_text()) if (ig / "config.json").exists() else {}
    inbox = Path(cfg.get("video_inbox", ""))
    if not cfg.get("video_inbox") or not inbox.is_dir():
        sys.exit("NEED VIDEO_INBOX: set \"video_inbox\" in accounts/<a>/instagram/config.json to the synced Drive folder INPUT/01_VIDEO")
    try:
        import faster_whisper  # noqa
        engine = with_faster_whisper
    except ImportError:
        engine = with_cli if shutil.which("whisper") else None
    todo = [v for v in sorted(inbox.iterdir()) if v.suffix.lower() in VIDEO and not (ig / "episodes" / v.stem / "transcript.txt").exists()]
    if todo and engine is None:
        sys.exit("NEED TRANSCRIBER: install free Whisper once: pip install faster-whisper")
    for v in todo:
        segs = engine(v, a.model)
        out = ig / "episodes" / v.stem; out.mkdir(parents=True, exist_ok=True)
        (out / "transcript.txt").write_text("\n".join(f"[{stamp(t)}] {x}" for t, x in segs) + "\n", encoding="utf-8")
        (out / "source.txt").write_text(str(v) + "\n", encoding="utf-8")
        print(f"transcribed {v.name}: {len(segs)} segments")
    if not todo:
        print("no new videos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
