"""Tiny real media for tests (the publisher's strict spec check refuses files ffprobe cannot read). Made once per n
with ffmpeg and cached for the test session: a 4 s 360x640 H.264 + AAC reel and a 360x640 JPEG cover."""
import functools
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

_DIR = Path(tempfile.mkdtemp(prefix="smm_media_"))


def _ffmpeg() -> str:
    f = shutil.which("ffmpeg")
    if not f:
        pytest.skip("ffmpeg not installed (setup_tools installs it)")
    return f


@functools.lru_cache(maxsize=None)
def video_bytes(n: int = 1) -> bytes:
    out = _DIR / f"v{n}.mp4"
    subprocess.run([_ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{(n * 40) % 256:02x}3366:s=360x640:d=4:r=15",
                    "-f", "lavfi", "-i", f"sine=frequency={300 + n * 10}:duration=4", "-shortest", "-c:v", "libx264",
                    "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "48k", "-metadata", f"title=t{n}", str(out)],
                   check=True)
    return out.read_bytes()


@functools.lru_cache(maxsize=None)
def image_bytes(n: int = 1) -> bytes:
    out = _DIR / f"c{n}.jpg"
    subprocess.run([_ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x33{(n * 40) % 256:02x}66:s=360x640:d=1",
                    "-frames:v", "1", str(out)], check=True)
    return out.read_bytes()
