"""Media facts and the publish spec check (ig-29), shared by the publisher and tools/media_frames.py.

probe(path)     -> {"duration", "width", "height", "ratio", "fps", "size_mb", "has_audio", "codec"} or {"error": ...}  (ffprobe)
loudness(path)  -> integrated LUFS (pyloudnorm when installed, else ffmpeg's loudnorm filter) or None
check(files)    -> (fails, warns): hard limits refuse the post; soft limits are warnings in the publish note

Limits (Instagram Content Publishing, sent through Postiz (D-20); check Meta's page during setup, they change):
  reel video: 3 s to 15 min, at most 300 MB; 9:16 recommended (other ratios are cropped: warning)
  team rule: reels over 90 s are not recommended (compliance_check F14 already fails them)
  image: JPEG/PNG at most 8 MB, aspect 4:5 (0.8) to 1.91:1; carousel 1080x1350 recommended
  cover: 9:16, at least 1080x1920 recommended (warning)
  loudness: about -14 LUFS integrated; outside -18..-10 is a warning
strict=True (the publisher before a real upload): ffprobe missing, or a file it cannot read or with no video/image
stream, is a FAIL (NEED FFMPEG / not a media file). strict=False (dry runs): the same is a warning, never a silent pass.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

_run = subprocess.run          # bound at import: callers that stub subprocess.run (tests of the sender) are not affected

VIDEO = {".mp4", ".mov", ".m4v"}
IMAGE = {".jpg", ".jpeg", ".png"}
REEL_MIN_S, REEL_MAX_S, REEL_MAX_MB = 3.0, 900.0, 300.0
IMG_MAX_MB, IMG_MIN_RATIO, IMG_MAX_RATIO = 8.0, 0.8, 1.91
LUFS_TARGET, LUFS_LOW, LUFS_HIGH = -14.0, -18.0, -10.0


def _ffprobe() -> str | None:
    return shutil.which("ffprobe")


def probe(path: Path) -> dict:
    path = Path(path)
    if not path.is_file():
        return {"error": "file not found"}
    size = round(path.stat().st_size / 1e6, 2)
    fp = _ffprobe()
    if not fp:
        return {"error": "NEED FFMPEG: ffprobe not installed (cd 03_Instagram && python3 -m smm.setup_tools)", "size_mb": size}
    try:
        r = _run([fp, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                           capture_output=True, text=True, timeout=60)
        d = json.loads(r.stdout or "{}")
    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return {"error": "ffprobe could not read the file", "size_mb": size}
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    if not vs:
        return {"error": "no video/image stream (unreadable file)", "size_mb": size}
    v = vs[0]
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    if not rot:
        try:
            rot = int((v.get("tags") or {}).get("rotate", 0) or 0)       # older ffmpeg files: tags.rotate
        except ValueError:
            rot = 0
    if abs(rot) in (90, 270):
        w, h = h, w
    fps = None
    if v.get("avg_frame_rate", "0/0") not in ("0/0", ""):
        a, b = v["avg_frame_rate"].split("/")
        fps = round(float(a) / float(b), 2) if float(b) else None
    dur = d.get("format", {}).get("duration") or v.get("duration")
    return {"duration": round(float(dur), 2) if dur not in (None, "N/A") else None, "width": w, "height": h,
            "ratio": round(w / h, 3) if h else None, "fps": fps, "size_mb": size, "codec": v.get("codec_name"),
            "has_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def loudness(path: Path) -> float | None:
    """Integrated loudness in LUFS, or None when it cannot be measured."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return None
    try:
        import pyloudnorm  # noqa: F401
        import soundfile  # noqa: F401
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d) / "a.wav"
            _run([ff, "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "2", "-ar", "48000", str(wav)], capture_output=True, timeout=300)
            if wav.exists():
                import pyloudnorm as pyln
                import soundfile as sf
                data, rate = sf.read(str(wav))
                v = pyln.Meter(rate).integrated_loudness(data)
                return round(float(v), 1) if v != float("-inf") else None
    except ImportError:
        pass
    except Exception:
        return None
    try:
        r = _run([ff, "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=300)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        if m:
            v = float(json.loads(m.group(0))["input_i"])
            return None if v == float("-inf") or v < -70 else round(v, 1)
    except (subprocess.TimeoutExpired, ValueError, OSError, KeyError):
        pass
    return None


def check_file(path: Path, role: str = "media", strict: bool = False) -> tuple[list[str], list[str], dict]:
    """role: 'media' (the reel or an image of the post) or 'cover'. strict: an unreadable file fails (see module doc)."""
    path = Path(path)
    fails, warns = [], []
    info = probe(path)
    name = path.name
    if "error" in info:
        (fails if strict else warns).append(f"{name}: spec not checked ({info['error']})")
        return fails, warns, info
    ext = path.suffix.lower()
    if role == "cover" and ext in VIDEO:
        fails.append(f"{name}: a cover must be an image (jpg/png), not a video")
        return fails, warns, info
    if ext in IMAGE and role == "reel":
        fails.append(f"{name}: a reel needs a video file, not an image")
        return fails, warns, info
    if ext in VIDEO and role in ("media", "reel"):
        d = info.get("duration")
        if d is not None and d < REEL_MIN_S:
            fails.append(f"{name}: {d:.1f} s is shorter than Instagram's 3 s minimum")
        if d is not None and d > REEL_MAX_S:
            fails.append(f"{name}: {d:.0f} s is over Instagram's 15 min reel limit")
        if info["size_mb"] > REEL_MAX_MB:
            fails.append(f"{name}: {info['size_mb']:.0f} MB is over the 300 MB reel limit")
        r = info.get("ratio")
        if r and abs(r - 9 / 16) > 0.02:
            warns.append(f"{name}: aspect {info['width']}x{info['height']} is not 9:16 (Instagram crops it)")
        if info.get("width") and info["width"] < 720:
            warns.append(f"{name}: {info['width']} px wide; 1080 recommended")
        if not info.get("has_audio"):
            warns.append(f"{name}: no audio track")
        else:
            lufs = loudness(path)
            info["lufs"] = lufs
            if lufs is not None and not LUFS_LOW <= lufs <= LUFS_HIGH:
                warns.append(f"{name}: loudness {lufs} LUFS (target about {LUFS_TARGET:g})")
    elif ext in IMAGE:
        if info["size_mb"] > IMG_MAX_MB:
            fails.append(f"{name}: {info['size_mb']:.1f} MB is over the 8 MB image limit")
        r = info.get("ratio")
        if role == "cover":
            if r and abs(r - 9 / 16) > 0.02:
                warns.append(f"{name}: cover is {info['width']}x{info['height']}, not 9:16")
            elif info.get("width") and info["width"] < 1080:
                warns.append(f"{name}: cover {info['width']} px wide; 1080x1920 recommended")
        elif r and not IMG_MIN_RATIO - 0.01 <= r <= IMG_MAX_RATIO + 0.01:
            fails.append(f"{name}: aspect {info['width']}x{info['height']} is outside Instagram's 4:5 to 1.91:1 for images")
    return fails, warns, info


def check(files: list[tuple[Path, str]], strict: bool = False, ig: Path | None = None) -> tuple[list[str], list[str]]:
    """Check each (file, role). With ig (accounts/<a>/instagram), results are cached per file version (smm.media_cache)."""
    fails, warns = [], []
    for p, role in files:
        if ig is not None and Path(p).is_file():
            from smm import media_cache
            f, w = media_cache.spec(ig, Path(p), role, strict, lambda p=p, role=role: check_file(p, role, strict)[:2])
        else:
            f, w, _ = check_file(p, role, strict)
        fails += f
        warns += w
    return fails, warns
