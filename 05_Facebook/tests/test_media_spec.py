"""fb.media_spec: Reels 3-90 s and vertical, stories 60 s, images (real files made with ffmpeg)."""
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import png_bytes
from helpers import activate_test_profile, example
from fb import media_spec

FF = shutil.which("ffmpeg")
pytestmark = pytest.mark.skipif(not FF or not shutil.which("ffprobe"), reason="ffmpeg not installed")


def vid(p: Path, secs: int, w: int, h: int) -> Path:
    subprocess.run([FF, "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:d={secs}:r=25", "-f", "lavfi", "-i",
                    "anullsrc=r=44100:cl=mono", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(p)],
                   check=True, capture_output=True)
    return p


def test_reel_length_and_ratio(tmp_path):
    activate_test_profile(tmp_path)
    ok = vid(tmp_path / "ok.mp4", 4, 180, 320)
    short = vid(tmp_path / "short.mp4", 2, 180, 320)
    wide = vid(tmp_path / "wide.mp4", 4, 320, 180)
    t = example("FB-14-reel-captions/good_reel.md", MEDIA="{M}")
    assert media_spec.check_post(t.replace("{M}", "ok.mp4"), {"ok.mp4": ok})[0] == []
    assert "3-90 s" in " ".join(media_spec.check_post(t.replace("{M}", "short.mp4"), {"short.mp4": short})[0])
    assert "vertical" in " ".join(media_spec.check_post(t.replace("{M}", "wide.mp4"), {"wide.mp4": wide})[0])


def test_story_video_60_s(tmp_path):
    activate_test_profile(tmp_path)
    long = vid(tmp_path / "s.mp4", 61, 90, 160)
    t = example("FB-20-stories/good_story.md", MEDIA="s.mp4")
    assert "60 s" in " ".join(media_spec.check_post(t, {"s.mp4": long})[0])


def test_images_and_unknown_files(tmp_path):
    card = tmp_path / "c.png"
    card.write_bytes(png_bytes(1080, 1350))
    assert media_spec.check([(card, "media")]) == ([], [])
    odd = tmp_path / "o.png"
    odd.write_bytes(png_bytes(1000, 300))
    assert media_spec.check([(odd, "media")])[1]
    bad = tmp_path / "x.gif"
    bad.write_bytes(b"GIF89a")
    assert media_spec.check([(bad, "media")])[0]
