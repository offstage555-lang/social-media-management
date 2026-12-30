"""Shared test steps: write a reviewed post into the day pack and record the owner's yes the way CUE does."""
from pathlib import Path

from conftest import media
from helpers import example
from smm_core import approval, runner

NOW = "2026-12-29T10:00:00+00:00"
EXAMPLE = {"text": "LI-14-host-text-posts/good_text.md", "document": "LI-15-document-carousels/good_doc.md", "video": "LI-16-video-posts/good_video.md",
           "page": "LI-17-page-posts/good_page.md", "poll": "LI-19-polls/good_poll.md", "newsletter": "LI-18-newsletter/good_newsletter.md"}


def pack_post(a, kind: str = "text", n: int = 1, name: str = "", day: str = "2026-12-29", publish_at: str = "", **extra) -> Path:
    name = name or {"video": f"ep1_clip{n}.mp4", "document": f"ep1_deck{n}.pdf"}.get(kind, "")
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
    (a.ig / "checks" / f"LI_pack_{day}.md").write_text(f"# Pack review — LI-00 — {day}\n" + "\n".join(
        f"2026-W53/{day}/{p.name}: PASS score 8 (LP-03)" for p in posts) + "\n", encoding="utf-8")


def approve_all(a, now: str = NOW) -> list[str]:
    t = runner.now_ist(now)
    ids = []
    for i in approval.pending(a.ig, None, t):
        if i["kind"] == "post" and i.get("ready"):
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
            ids.append(i["id"])
    return ids


HOST_PIN = "host-test-pin"


def host_answers(a, qid: str, word: str, now=None) -> str:
    """The host's own answer through his PIN path (tools/li_host_yes.py; V3 LI-L2)."""
    from li import li_jobs, permissions
    if not permissions.pin_set(a.ig):
        permissions.set_pin(a.ig, HOST_PIN)
    return li_jobs.host_answer(a, qid, word, HOST_PIN, now)
