"""Facebook media facts and the publish spec check (platform.json hook "media_spec"; skill fb-21-media-format-check).

check(files, strict, ig) -> (fails, warns); files = [(path, role)], role "reel" (the one video of a post), "media"
or "cover". check_post(text, paths, strict) adds the checks that need the post's Kind (the publisher calls it).

Limits (rules/PLATFORM_FACTS.md FF-03..FF-06, read Dec 2026):
  Reel (Reels Publishing API): 3-90 s, 9:16 (1080x1920 recommended), 24-60 fps; a horizontal video is never a Reel.
  Story: video 60 s at most; photo jpg/png.
  Video (full episode, 3-5 min cut): Page videos up to 240 min and 10 GB; 16:9 or 4:5 for wide footage.
  Photo/album/card: jpg or png, at most 10 MB each (4 MB recommended for png); 4:5 (1080x1350) is our canvas.
strict=True (a real send): no ffprobe or an unreadable file is a FAIL. strict=False (dry runs): a warning.
"""
from __future__ import annotations

import json
import shutil
import struct
import subprocess
from pathlib import Path

_run = subprocess.run

VIDEO = {".mp4", ".mov", ".m4v"}
IMAGE = {".jpg", ".jpeg", ".png"}
REEL_MIN_S, REEL_MAX_S = 3.0, 90.0
STORY_MAX_S = 60.0
STORY_MIN_S = 3.0              # Page Stories: a video story is 3 s at least (V3 C-13)
VIDEO_MAX_MIN, VIDEO_MAX_GB = 240, 10
IMAGE_MAX_MB = 10.0
CARD_RATIOS = (0.8, 1.0, 0.5625, 1.91)            # 4:5, 1:1, 9:16 (story), 1.91:1


def probe(path: Path) -> dict:
    path = Path(path)
    if not path.is_file():
        return {"error": "file not found"}
    size = round(path.stat().st_size / 1e6, 2)
    fp = shutil.which("ffprobe")
    if not fp:
        return {"error": "NEED FFMPEG: ffprobe not installed (python3 -m smm.setup_tools --account <a>)", "size_mb": size}
    try:
        r = _run([fp, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                 capture_output=True, text=True, timeout=120)
        d = json.loads(r.stdout or "{}")
    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return {"error": "ffprobe could not read the file", "size_mb": size}
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    if not vs:
        return {"error": "no video stream (unreadable file)", "size_mb": size}
    w, h = int(vs[0].get("width") or 0), int(vs[0].get("height") or 0)
    dur = float((d.get("format") or {}).get("duration") or vs[0].get("duration") or 0)
    fps = 0.0
    try:
        a, b = str(vs[0].get("avg_frame_rate") or "0/1").split("/")
        fps = round(float(a) / float(b), 2) if float(b) else 0.0
    except (ValueError, ZeroDivisionError):
        pass
    return {"duration": round(dur, 2), "width": w, "height": h, "ratio": round(w / h, 4) if h else 0, "size_mb": size, "fps": fps,
            "has_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def image_size(path: Path) -> tuple[int, int] | None:
    """Width and height of a PNG or JPEG from its header (standard library)."""
    try:
        b = Path(path).read_bytes()[:65536]
    except OSError:
        return None
    if b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) >= 24:
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            if b[i + 1] in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


def reel_problems(info: dict) -> list[str]:
    out = []
    d = info.get("duration", 0)
    if not REEL_MIN_S <= d <= REEL_MAX_S:
        out.append(f"a Reel is {int(REEL_MIN_S)}-{int(REEL_MAX_S)} s (Reels API, FF-03), this is {d:.0f} s: post it as Kind: video")
    if info.get("ratio", 0) > 1.0:
        out.append("a Reel must be vertical (9:16): a wide clip goes in a 4:5 canvas or as Kind: video")
    return out


def _image(path: Path, strict: bool, fails: list, warns: list, cover: bool = False) -> None:
    mb = path.stat().st_size / 1e6 if path.is_file() else 0
    if mb > IMAGE_MAX_MB:
        fails.append(f"{path.name}: {mb:.1f} MB (Facebook photos at most {IMAGE_MAX_MB:.0f} MB)")
    wh = image_size(path)
    if wh is None:
        (fails if strict else warns).append(f"{path.name}: image size unreadable")
        return
    w, h = wh
    if w < 600 and not cover:
        warns.append(f"{path.name}: {w}px wide (1080 recommended)")
    if h and not any(abs(w / h - r) < 0.03 for r in CARD_RATIOS):
        warns.append(f"{path.name}: {w}x{h} is not 4:5, 1:1, 9:16 or 1.91:1; Facebook crops it in Feed")


def check(files, strict: bool = True, ig: Path | None = None) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    for path, role in files:
        path = Path(path)
        ext = path.suffix.lower()
        if ext in IMAGE:
            _image(path, strict, fails, warns, cover=role == "cover")
            continue
        if role == "cover":
            fails.append(f"{path.name}: a cover must be jpg or png")
            continue
        if ext not in VIDEO:
            fails.append(f"{path.name}: not a Facebook video or image (mp4, mov, m4v, jpg, png)")
            continue
        info = probe(path)
        if info.get("error"):
            (fails if strict else warns).append(f"{path.name}: {info['error']}")
            continue
        if info["size_mb"] > VIDEO_MAX_GB * 1000:
            fails.append(f"{path.name}: {info['size_mb'] / 1000:.1f} GB (Page videos at most {VIDEO_MAX_GB} GB)")
        if info["duration"] > VIDEO_MAX_MIN * 60:
            fails.append(f"{path.name}: longer than {VIDEO_MAX_MIN} min")
        if not info["has_audio"]:
            warns.append(f"{path.name}: no audio stream")
        if info.get("fps") and not 23.9 <= info["fps"] <= 60.5:
            warns.append(f"{path.name}: {info['fps']} fps (Reels 24-60 fps)")
    return fails, warns


def check_post(text: str, paths: dict, strict: bool = True) -> tuple[list[str], list[str]]:
    """Kind-specific checks: a Reel 3-90 s and vertical; a story video 60 s at most; a full video wide or 4:5."""
    from fb import post_check
    f = post_check.fields(text)
    kind = f["Kind"]
    names = post_check.media_list(f)
    fails, warns = [], []
    for name in names:
        path = paths.get(name)
        if not path or Path(path).suffix.lower() not in VIDEO:
            continue
        info = probe(path)
        if info.get("error"):
            (fails if strict else warns).append(f"{name}: {info['error']}")
            continue
        if kind == "reel":
            fails += [f"{name}: {x}" for x in reel_problems(info)]
            if info.get("ratio") and abs(info["ratio"] - 0.5625) > 0.02:
                warns.append(f"{name}: not 9:16 ({info['width']}x{info['height']}); 1080x1920 recommended")
        elif kind == "story":
            if info.get("duration", 0) > STORY_MAX_S:
                fails.append(f"{name}: a video story is at most {int(STORY_MAX_S)} s (FF-05), this is {info['duration']:.0f} s")
            elif info.get("duration") and info["duration"] < STORY_MIN_S:
                fails.append(f"{name}: a video story is at least {int(STORY_MIN_S)} s (FF-05), this is {info['duration']:.1f} s")
            if info.get("ratio") and abs(info["ratio"] - 0.5625) > 0.02:
                warns.append(f"{name}: a story should be 9:16 ({info['width']}x{info['height']}); 1080x1920 recommended")
        elif kind == "video" and info.get("ratio", 0) < 0.79:
            warns.append(f"{name}: a vertical full video shows as a Reel; wide footage reads better as 16:9 or 4:5")
    return fails, warns
