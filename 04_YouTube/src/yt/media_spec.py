"""YouTube media facts and the publish spec check (platform.json hook "media_spec"; skill yt-29-publishing).

check(files, strict, ig) -> (fails, warns); files = [(path, role)], role "reel" (the one video of an upload), "media"
or "cover" (the thumbnail). probe(path) via ffprobe; short_ok(info) says whether a video can be a Short.

Limits (YouTube Help, read Dec 2026; rules/PLATFORM_FACTS.md YF-10..YF-14):
  video: up to 256 GB or 12 hours (verified channel; an unverified channel: 15 minutes), mp4/mov recommended;
  Short: up to 3 minutes, square or vertical (ratio <= 1);
  thumbnail: JPG/PNG (GIF/BMP also allowed by YouTube, not by us), at most 2 MB, 1280x720 recommended (min width 640), 16:9.
strict=True (a real upload): no ffprobe or an unreadable file is a FAIL. strict=False (dry runs): a warning.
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
MAX_GB, MAX_HOURS, UNVERIFIED_MAX_MIN = 256, 12, 15
SHORT_MAX_S = 180.0
THUMB_MAX_MB, THUMB_MIN_W, THUMB_REC = 2.0, 640, (1280, 720)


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
        return {"error": "no video/image stream (unreadable file)", "size_mb": size}
    w, h = int(vs[0].get("width") or 0), int(vs[0].get("height") or 0)
    dur = float((d.get("format") or {}).get("duration") or vs[0].get("duration") or 0)
    return {"duration": round(dur, 2), "width": w, "height": h, "ratio": round(w / h, 4) if h else 0, "size_mb": size,
            "has_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", [])), "codec": vs[0].get("codec_name", "")}


def image_size(path: Path) -> tuple[int, int] | None:
    """Width and height of a PNG or JPEG from its header (standard library; no Pillow needed)."""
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
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            seg = struct.unpack(">H", b[i + 2:i + 4])[0]
            i += 2 + seg
    return None


def short_ok(info: dict) -> list[str]:
    """Why a probed video cannot be a Short (empty = it can)."""
    out = []
    if info.get("duration", 0) > SHORT_MAX_S:
        out.append(f"a Short is at most {int(SHORT_MAX_S)} s, this is {info['duration']:.0f} s")
    if info.get("ratio", 0) > 1.0:
        out.append("a Short must be vertical or square (ratio <= 1)")
    return out


def check(files, strict: bool = True, ig: Path | None = None) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    for path, role in files:
        path = Path(path)
        ext = path.suffix.lower()
        if role == "cover":
            if ext not in IMAGE:
                fails.append(f"{path.name}: thumbnail must be jpg or png")
                continue
            mb = path.stat().st_size / 1e6 if path.is_file() else 0
            if mb > THUMB_MAX_MB:
                fails.append(f"{path.name}: thumbnail is {mb:.1f} MB (YouTube max {THUMB_MAX_MB:.0f} MB)")
            wh = image_size(path)
            if wh is None:
                (fails if strict else warns).append(f"{path.name}: thumbnail size unreadable")
            else:
                w, h = wh
                if w < THUMB_MIN_W:
                    fails.append(f"{path.name}: thumbnail is {w}px wide (min {THUMB_MIN_W}, 1280x720 recommended)")
                if h and abs(w / h - 16 / 9) > 0.02:
                    warns.append(f"{path.name}: thumbnail is not 16:9 ({w}x{h}); YouTube letterboxes it")
            continue
        if ext not in VIDEO:
            fails.append(f"{path.name}: not a video for YouTube (mp4, mov, m4v)")
            continue
        info = probe(path)
        if info.get("error"):
            (fails if strict else warns).append(f"{path.name}: {info['error']}")
            continue
        if info["size_mb"] > MAX_GB * 1000:
            fails.append(f"{path.name}: {info['size_mb'] / 1000:.0f} GB (YouTube max {MAX_GB} GB)")
        if info["duration"] > MAX_HOURS * 3600:
            fails.append(f"{path.name}: longer than {MAX_HOURS} h")
        elif info["duration"] > UNVERIFIED_MAX_MIN * 60:
            warns.append(f"{path.name}: over {UNVERIFIED_MAX_MIN} min: the channel must be phone-verified (owner step)")
        if not info["has_audio"]:
            warns.append(f"{path.name}: no audio stream")
    return fails, warns


def check_post(text: str, paths: dict, strict: bool = True) -> tuple[list[str], list[str]]:
    """Checks that need the upload file's own header (the engine's publisher calls it after check()): a 'Kind: short'
    video must be a Short (3 min at most, vertical or square)."""
    from yt import post_check
    f = post_check.fields(text)
    if f["Kind"] != "short":
        return [], []
    fails, warns = [], []
    name = f["Media"].split(",")[0].strip()
    path = paths.get(name)
    if not path:
        return [], []
    info = probe(path)
    if info.get("error"):
        (fails if strict else warns).append(f"{name}: {info['error']}")
        return fails, warns
    fails += [f"{name}: {w}" for w in short_ok(info)]
    return fails, warns
