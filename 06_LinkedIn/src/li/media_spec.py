"""LinkedIn media facts and the publish spec check (platform.json hook "media_spec"; skill li-23-media-format-check).

check(files, strict, ig) -> (fails, warns); files = [(path, role)], role "reel" (the one video of a post), "media" or
"cover". check_post(text, paths, strict) adds the checks that need the post's Kind (the publisher calls it).

Limits (rules/PLATFORM_FACTS.md LF-03, LF-04; Microsoft Learn Videos / Images / Documents APIs, read Dec 2026):
  Video: MP4, 3 s to 30 min, 75 KB to 500 MB (the Videos API; Postiz uses the same upload). Our cut: 45-120 s, 4:5
         (LP-11; a 9:16 file is an Instagram/TikTok cut, never reused here), burned-in captions (the owner's model).
  Image: JPG, PNG or GIF, under 36,152,320 pixels, a GIF at most 250 frames; 1080x1350 (4:5) is our canvas.
  Document: PDF (also PPT/PPTX/DOC/DOCX by API; we send PDF only), at most 100 MB and 300 pages; our carousel is 6-12
         pages at 1080x1350 (LP-09).
strict=True (a real send): no ffprobe or an unreadable file is a FAIL. strict=False (dry runs): a warning.
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

_run = subprocess.run

VIDEO = {".mp4"}
IMAGE = {".jpg", ".jpeg", ".png", ".gif"}
DOC = {".pdf"}
VIDEO_MIN_S, VIDEO_MAX_S = 3.0, 1800.0
VIDEO_MIN_KB, VIDEO_MAX_MB = 75, 500
CLIP_AIM = (45, 120)
IMAGE_MAX_PIXELS = 36_152_320
DOC_MAX_MB, DOC_MAX_PAGES = 100, 300
CAROUSEL_PAGES = (6, 12)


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


def pdf_pages(path: Path) -> int | None:
    """Page count of a PDF from its objects (standard library; enough for the renderer's simple PDFs)."""
    try:
        b = Path(path).read_bytes()
    except OSError:
        return None
    if not b.startswith(b"%PDF"):
        return None
    n = len(re.findall(rb"/Type\s*/Page(?![s\w])", b))
    return n or None


def _image(path: Path, strict: bool, fails: list, warns: list, cover: bool = False) -> None:
    wh = image_size(path)
    if wh is None:
        if path.suffix.lower() == ".gif":
            return
        (fails if strict else warns).append(f"{path.name}: image size unreadable")
        return
    w, h = wh
    if w * h >= IMAGE_MAX_PIXELS:
        fails.append(f"{path.name}: {w}x{h} is {w * h} pixels (LinkedIn images under {IMAGE_MAX_PIXELS}, LF-04)")
    if w < 600 and not cover:
        warns.append(f"{path.name}: {w}px wide (1080 recommended)")
    if h and not any(abs(w / h - r) < 0.03 for r in (0.8, 1.0, 1.91)):
        warns.append(f"{path.name}: {w}x{h} is not 4:5, 1:1 or 1.91:1 (LP-11: 1080x1350 is our canvas)")


def _doc(path: Path, strict: bool, fails: list, warns: list) -> None:
    mb = path.stat().st_size / 1e6 if path.is_file() else 0
    if mb > DOC_MAX_MB:
        fails.append(f"{path.name}: {mb:.0f} MB (documents at most {DOC_MAX_MB} MB, LF-04)")
    n = pdf_pages(path)
    if n is None:
        (fails if strict else warns).append(f"{path.name}: not a readable PDF")
        return
    if n > DOC_MAX_PAGES:
        fails.append(f"{path.name}: {n} pages (at most {DOC_MAX_PAGES}, LF-04)")
    if not CAROUSEL_PAGES[0] <= n <= CAROUSEL_PAGES[1]:
        warns.append(f"{path.name}: {n} pages (our carousel is {CAROUSEL_PAGES[0]}-{CAROUSEL_PAGES[1]}, LP-09)")


def check(files, strict: bool = True, ig: Path | None = None) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    for path, role in files:
        path = Path(path)
        ext = path.suffix.lower()
        if ext in IMAGE:
            _image(path, strict, fails, warns, cover=role == "cover")
            continue
        if ext in DOC:
            _doc(path, strict, fails, warns)
            continue
        if role == "cover":
            fails.append(f"{path.name}: a cover must be jpg or png")
            continue
        if ext not in VIDEO:
            fails.append(f"{path.name}: not a LinkedIn video, image or document (mp4, jpg, png, gif, pdf)")
            continue
        info = probe(path)
        if info.get("error"):
            (fails if strict else warns).append(f"{path.name}: {info['error']}")
            continue
        if info["size_mb"] > VIDEO_MAX_MB:
            fails.append(f"{path.name}: {info['size_mb']:.0f} MB (LinkedIn videos at most {VIDEO_MAX_MB} MB, LF-03)")
        if info["size_mb"] * 1000 < VIDEO_MIN_KB:
            fails.append(f"{path.name}: under {VIDEO_MIN_KB} KB (LF-03)")
        if not VIDEO_MIN_S <= info["duration"] <= VIDEO_MAX_S:
            fails.append(f"{path.name}: {info['duration']:.0f} s (LinkedIn videos 3 s to 30 min, LF-03)")
        if not info["has_audio"]:
            warns.append(f"{path.name}: no audio stream")
    return fails, warns


def check_post(text: str, paths: dict, strict: bool = True) -> tuple[list[str], list[str]]:
    """Kind-specific checks: a video clip 45-120 s in 4:5 (a 9:16 file is another platform's cut, LP-11)."""
    from li import post_check
    f = post_check.fields(text)
    fails, warns = [], []
    for name in post_check.media_list(f):
        path = paths.get(name)
        if not path or Path(path).suffix.lower() not in VIDEO:
            continue
        info = probe(path)
        if info.get("error"):
            (fails if strict else warns).append(f"{name}: {info['error']}")
            continue
        r = info.get("ratio") or 0
        if r and abs(r - 0.5625) < 0.02:
            fails.append(f"{name}: a 9:16 file is another platform's cut; LinkedIn clips are 4:5 (LP-11, D-21: the owner's model makes it)")
        elif r and abs(r - 0.8) > 0.03:
            warns.append(f"{name}: {info['width']}x{info['height']} is not 4:5 (1080x1350 recommended, LP-11)")
        d = info.get("duration") or 0
        if d and not CLIP_AIM[0] <= d <= CLIP_AIM[1] and d < 600:
            warns.append(f"{name}: {d:.0f} s; LinkedIn clips aim for {CLIP_AIM[0]}-{CLIP_AIM[1]} s (LP-11)")
    return fails, warns
