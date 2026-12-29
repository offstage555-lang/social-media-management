"""Python numbers blocks for the Facebook analyst (C-67: numbers are written by code, the analyst only explains them).

The runner calls prefill() before an analyst job that has "numbers" in team/jobs.json; analytics_check.py then fails
the report if the block was changed or the analyst used a number that is not in it.

Data (written by tools/fb_collect.py from the Graph API Insights, official only; FF-14: no impressions, views instead):
  data/FB_posts.csv   post_id, created_time, kind, length_s, permalink, snapshot (D1|D7|D28), views, unique_views,
                      engagements, video_view_time_s, comments, shares, reactions, pulled_at
  data/FB_page.csv    date, follows, views, unique_views, engagements
  data/FB_page_status.json   Page fields and status (category, about, link, follower count), written by the collector
  data/FB_competitors.csv    page, post_url, published, views_or_reactions, outlier (by the owner's hand-in or public data)
Blocks: posts, reels, lengths, page, health, competitors. Missing data is 'not available' with the reason, never 0.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import statistics
from pathlib import Path

START, END = "<!-- numbers:start", "<!-- numbers:end -->"
ORDER = {"D1": 1, "D7": 7, "D28": 28}


def rows(path: Path) -> list[dict]:
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def seal(lines: list[str]) -> str:
    body = "\n".join(lines).strip("\n")
    h = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    return f"<!-- numbers:start sha256={h} -->\n{body}\n{END}"


def unseal(text: str):
    m = re.search(r"<!-- numbers:start sha256=([0-9a-f]{16}) -->\n(.*?)\n<!-- numbers:end -->", text, re.S)
    return (m.group(2), m.group(1)) if m else (None, None)


def num(v, d=1):
    try:
        x = float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return round(x, d)


def table(head, data):
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join("not available" if c in (None, "") else str(c) for c in r) + " |" for r in data]
    return out


class Ctx:
    def __init__(self, base: Path, seen=(), profile_text: str = ""):
        self.base = Path(base)
        d = self.base / "data"
        self.posts = rows(d / "FB_posts.csv")
        self.page = rows(d / "FB_page.csv")
        self.comp = rows(d / "FB_competitors.csv")
        try:
            self.status = json.loads((d / "FB_page_status.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.status = {}
        self.seen = set(seen)

    def latest(self) -> list[dict]:
        best: dict[str, dict] = {}
        for r in self.posts:
            o = best.get(r.get("post_id", ""))
            if not o or ORDER.get(r.get("snapshot"), 0) >= ORDER.get(o.get("snapshot"), 0):
                best[r.get("post_id", "")] = r
        return [r for k, r in best.items() if k]


def gaps(ctx: Ctx) -> list[str]:
    g = []
    if not ctx.posts:
        g.append("no posts collected yet (tools/fb_collect.py; the Page token and read_insights, INSTALL_GUIDE Facebook)")
    if ctx.posts and all(r.get("unique_views") in ("", None) for r in ctx.posts):
        g.append("unique views not available for these posts (post_total_media_view_unique not returned)")
    g.append("impressions are not in the API since v25 (FF-14); the follower vs non-follower split exists as the is_from_followers breakdown of post_media_view but is not collected yet: Meta Business Suite for now")
    return g


def _vpp(rs):
    v = [num(r.get("views"), 0) for r in rs if num(r.get("views"), 0) is not None]
    return (round(sum(v) / len(v), 1) if v else None), len(v)


def posts(ctx: Ctx):
    rs = ctx.latest()
    lines = ["### Posts by kind (latest snapshot per post)"]
    data = []
    for kind in ("reel", "video", "text", "photo", "album", "story"):
        k = [r for r in rs if r.get("kind") == kind]
        if not k:
            continue
        vpp, n = _vpp(k)
        eng = [num(r.get("engagements"), 0) for r in k if num(r.get("engagements"), 0) is not None]
        sh = [num(r.get("shares"), 0) for r in k if num(r.get("shares"), 0) is not None]
        data.append([kind, n, vpp, round(sum(eng) / len(eng), 1) if eng else None, round(sum(sh) / len(sh), 1) if sh else None])
    lines += table(["Kind", "Posts", "Views per post", "Engagements per post", "Shares per post"], data)
    base = [num(r.get("views"), 0) for r in rs if num(r.get("views"), 0) is not None]
    med = statistics.median(base) if len(base) >= 3 else None
    lines += ["", "### Latest posts", ""]
    top = sorted(rs, key=lambda r: r.get("created_time", ""), reverse=True)[:12]
    lines += table(["Post", "Kind", "Snapshot", "Views", "Index vs own median", "Engagements", "Shares"],
                   [[r.get("post_id"), r.get("kind"), r.get("snapshot"), num(r.get("views"), 0),
                     round(num(r.get("views"), 0) / med, 2) if med and num(r.get("views"), 0) is not None else None,
                     num(r.get("engagements"), 0), num(r.get("shares"), 0)] for r in top])
    lines.append("Baseline: no baseline yet (fewer than 3 posts)" if med is None else f"Baseline: own median views per post = {round(med, 1)}")
    return lines, {"new_keys": [r["post_id"] for r in rs if r["post_id"] not in ctx.seen]}


def _bucket(s) -> str:
    s = num(s, 0)
    if s is None:
        return "unknown"
    return "under 30 s" if s < 30 else "30-60 s" if s <= 60 else "60-90 s" if s <= 90 else "over 90 s (full video)"


def lengths(ctx: Ctx):
    """FB-28's length test: short vs 60-90 s vs long (plan 3)."""
    rs = [r for r in ctx.latest() if r.get("kind") in ("reel", "video")]
    lines = ["### Length test (reels and videos)"]
    data = []
    for b in ("under 30 s", "30-60 s", "60-90 s", "over 90 s (full video)", "unknown"):
        k = [r for r in rs if _bucket(r.get("length_s")) == b]
        if not k:
            continue
        vpp, n = _vpp(k)
        vt = [num(r.get("video_view_time_s"), 0) for r in k if num(r.get("video_view_time_s"), 0) is not None]
        data.append([b, n, vpp, round(sum(vt) / len(vt), 0) if vt else None])
    lines += table(["Length", "Posts", "Views per post", "View time per post s"], data)
    if sum(d[1] for d in data) < 6:
        lines.append("Baseline: no baseline yet (fewer than 6 reels and videos)")
    return lines, {}


def reels(ctx: Ctx):
    rs = [r for r in ctx.latest() if r.get("kind") in ("reel", "video")]
    lines = ["### Reels and videos (latest snapshot)"]
    lines += table(["Post", "Kind", "Length s", "Snapshot", "Views", "Unique views", "View time s", "Shares"],
                   [[r.get("post_id"), r.get("kind"), num(r.get("length_s"), 0), r.get("snapshot"), num(r.get("views"), 0),
                     num(r.get("unique_views"), 0), num(r.get("video_view_time_s"), 0), num(r.get("shares"), 0)]
                    for r in sorted(rs, key=lambda r: r.get("created_time", ""), reverse=True)[:12]])
    return lines + [""] + lengths(ctx)[0], {"new_keys": [r["post_id"] for r in rs if r["post_id"] not in ctx.seen]}


def page(ctx: Ctx):
    lines = ["### Page (daily Insights)"]
    rs = sorted(ctx.page, key=lambda r: r.get("date", ""))[-8:]
    lines += table(["Date", "Follows", "Views", "Unique views", "Engagements"],
                   [[r.get("date"), num(r.get("follows"), 0), num(r.get("views"), 0), num(r.get("unique_views"), 0), num(r.get("engagements"), 0)]
                    for r in rs])
    return lines, {}


def health(ctx: Ctx):
    st = ctx.status or {}
    lines = ["### Page health (collector, Page fields; links from our own send logs)"]
    lines += table(["Field", "Value"], [[k, st.get(k)] for k in ("name", "category", "followers_count", "has_about", "has_link",
                                                                  "links_this_month", "link_allowance", "checked_at")])
    if not st:
        lines.append("Page status: not available (no collector run yet)")
    return lines, {}


def competitors(ctx: Ctx):
    lines = ["### Competitor outliers (owner hand-in or public data; never scraped)"]
    data = [[r.get("page"), (r.get("post_url") or "")[:60], (r.get("published") or "")[:10], num(r.get("views_or_reactions"), 0), num(r.get("outlier"))]
            for r in sorted(ctx.comp, key=lambda r: -(num(r.get("outlier")) or 0))[:10]]
    lines += table(["Page", "Post", "Published", "Views or reactions", "Outlier x"], data)
    if not ctx.comp:
        lines.append("Competitors: not available (data/FB_competitors.csv empty: the owner's hand-in, FB-05)")
    return lines, {}


BLOCKS = {"posts": posts, "reels": reels, "lengths": lengths, "page": page, "health": health, "competitors": competitors}
BLOCK_TITLE = {"posts": "posts", "reels": "reels and videos", "lengths": "length test", "page": "Page growth", "health": "Page health",
               "competitors": "competitors"}


def prefill(base, spec, date, seen=(), profile_text=""):
    ctx = Ctx(base, seen, profile_text)
    lines, keys = [], []
    for b in spec["blocks"]:
        bl, info = BLOCKS[b](ctx)
        lines += ["", f"## Numbers: {BLOCK_TITLE[b]}", ""] + bl
        keys += info.get("new_keys", [])
    g = gaps(ctx)
    lines += ["", "### Data gaps"] + ([f"- {x}" for x in g] or ["- (none)"])
    if spec.get("receivers"):
        lines = [f"<!-- receivers: {', '.join(spec['receivers'])} -->"] + lines
    return f"# {spec['title']} — {spec['id']} — {date}\n\n" + seal(lines) + "\n", keys


def chart_followers(base, out_png):
    return "no chart: not drawn for Facebook (the table in the block has the numbers)"


def fake_sections(ctx, block, receivers):
    """Test-only analyst text: quotes only the block."""
    s = ["", "## Findings", "- The tables above are the current picture; see their rows.", "", "## Why (evidence)",
         "- Each point quotes a row of the numbers block above.", "", "## Data gaps", "- See 'Data gaps' in the numbers block.",
         "", "## Feedback into captions", "- The kind and length with the higher index in the block above get more slots next week."]
    for r in receivers:
        s += ["", f"## For {r}", "- Use the rows above for your next piece of work."]
    s += ["", "## Counter-point / risk", "- Few posts so far: a signal, not a pattern.", "", "## Next step", "- Re-check at the next snapshot."]
    return "\n".join(s) + "\n"
