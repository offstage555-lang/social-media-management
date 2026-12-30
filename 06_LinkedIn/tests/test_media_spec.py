"""li.media_spec: LinkedIn's limits (LF-03, LF-04) and our 4:5 clip rule (LP-11)."""
import shutil

import pytest

from conftest import pdf_bytes, png_bytes, tiny_video
from li import media_spec


def test_pdf_pages_and_limits(tmp_path):
    f = tmp_path / "deck.pdf"
    f.write_bytes(pdf_bytes(8))
    assert media_spec.pdf_pages(f) == 8
    assert media_spec.check([(f, "media")]) == ([], [])
    f.write_bytes(pdf_bytes(3))
    fails, warns = media_spec.check([(f, "media")])
    assert not fails and any("6-12" in w for w in warns)
    g = tmp_path / "bad.pdf"
    g.write_bytes(b"not a pdf")
    assert media_spec.check([(g, "media")])[0]


def test_image_pixels_and_ratio(tmp_path):
    f = tmp_path / "card.png"
    f.write_bytes(png_bytes(1080, 1350))
    assert media_spec.check([(f, "media")]) == ([], [])
    f.write_bytes(png_bytes(1600, 900))
    assert any("4:5" in w for w in media_spec.check([(f, "media")])[1])
    big = tmp_path / "big.png"
    big.write_bytes(png_bytes(8, 8)[:16] + (7000).to_bytes(4, "big") + (6000).to_bytes(4, "big") + png_bytes(8, 8)[24:])
    assert any("pixels" in x for x in media_spec.check([(big, "media")])[0])


def test_wrong_types_fail(tmp_path):
    f = tmp_path / "clip.mov"
    f.write_bytes(b"x" * 100)
    assert media_spec.check([(f, "media")])[0]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_video_limits_and_4_5(tmp_path):
    from li import post_check  # noqa: F401
    v = tmp_path / "clip.mp4"
    v.write_bytes(tiny_video("4:5", 4) + b"\x00" * 80_000)
    assert media_spec.check([(v, "reel")])[0] == []
    small = tmp_path / "small.mp4"
    small.write_bytes(tiny_video("4:5", 4)[:70_000])
    v9 = tmp_path / "vertical.mp4"
    v9.write_bytes(tiny_video("9:16", 4) + b"\x00" * 80_000)
    text = "Author: HOST\nKind: video\nMedia: vertical.mp4\n\n## Post\nx\n"
    fails, _ = media_spec.check_post(text, {"vertical.mp4": v9})
    assert any("9:16" in x for x in fails)
    _, warns = media_spec.check_post(text.replace("vertical", "clip"), {"clip.mp4": v})
    assert any("45-120" in w for w in warns)
