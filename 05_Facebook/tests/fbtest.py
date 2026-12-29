"""Shared test steps: write a reviewed post into the day pack and record the owner's yes the way CUE does."""
from pathlib import Path

from conftest import media
from helpers import example
from smm_core import approval, runner

NOW = "2026-12-29T10:00:00+00:00"
EXAMPLE = {"reel": "FB-14-reel-captions/good_reel.md", "video": "FB-16-long-video/good_video.md", "text": "FB-15-text-posts/good_text.md",
           "photo": "FB-18-image-cards/good_photo.md", "story": "FB-20-stories/good_story.md"}


def pack_post(a, kind: str = "reel", n: int = 1, name: str = "", day: str = "2026-12-29", publish_at: str = "", **extra) -> Path:
    name = name or {"reel": f"ep1_reel{n}.mp4", "video": "ep1_full.mp4", "photo": f"card{n}.png", "story": f"ep1_story{n}.mp4", "text": ""}[kind]
    if name:
        media(a.root, name)
    text = example(EXAMPLE[kind], MEDIA=name or "none", N=str(n), WEEK="2026-W53", **extra)
    if publish_at:
        text = text.replace("Episode: ", f"Publish at: {publish_at}\nEpisode: ", 1)
    d = a.ig / "pack" / "2026-W53" / day
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"post_{n}.md"
    f.write_text(text, encoding="utf-8")
    review(a, day)
    return f


def review(a, day: str = "2026-12-29") -> None:
    posts = sorted((a.ig / "pack" / "2026-W53" / day).glob("post_*.md"))
    (a.ig / "checks").mkdir(parents=True, exist_ok=True)
    (a.ig / "checks" / f"FB_pack_{day}.md").write_text(f"# Pack review — FB-00 — {day}\n" + "\n".join(
        f"2026-W53/{day}/{p.name}: PASS score 8 (FP-04)" for p in posts) + "\n", encoding="utf-8")


def approve_all(a, now: str = NOW) -> list[str]:
    t = runner.now_ist(now)
    ids = []
    for i in approval.pending(a.ig, None, t):
        if i["kind"] == "post" and i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
            ids.append(i["id"])
    return ids
