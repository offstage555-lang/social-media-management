"""Python numbers blocks for the LinkedIn analyst (C-67: numbers are written by code, the analyst only explains them).
The runner calls prefill() before an analyst job that has "numbers" in team/jobs.json; analytics_check.py then fails
the report if the block was changed or the analyst used a number that is not in it.

Data (written by tools/li_collect.py and tools/li_handin.py; official API or the owner's own export, never scraped):
  data/LI_posts.csv   post_id, author (host|page), kind, created, link (yes|no), source (api|handin|dry-run), impressions,
                      members_reached, reactions, comments, reshares, saves, sends, link_clicks, followers_gained,
                      profile_views, pulled_at
  data/LI_page.csv    date, followers, impressions, unique_impressions, clicks, likes, comments, shares, source
  data/LI_host.csv    date, metric, value, source   (memberCreatorPostAnalytics totals when r_member_postAnalytics is granted)
  data/LI_competitors.csv  voice, post_url, published, reactions_or_comments, outlier (the owner's hand-in or public data)
Blocks: posts, authors, timing, links, page, competitors. Missing data is 'not available' with the reason, never 0.
Saves and sends per 1,000 impressions are the main index (LP-01: saves and sends are the strongest signals, not likes).
"""
from __future__ import annotations

import csv
import hashlib
import re
import statistics
from datetime import datetime
from pathlib import Path

START, END = "<!-- numbers:start", "<!-- numbers:end -->"
POST_FIELDS = ["post_id", "author", "kind", "created", "link", "source", "impressions", "members_reached", "reactions", "comments",
               "reshares", "saves", "sends", "link_clicks", "followers_gained", "profile_views", "pulled_at"]
PAGE_FIELDS = ["date", "followers", "impressions", "unique_impressions", "clicks", "likes", "comments", "shares", "source"]
HOST_FIELDS = ["date", "metric", "value", "source"]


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
        self.posts = rows(d / "LI_posts.csv")
        self.page = rows(d / "LI_page.csv")
        self.host = rows(d / "LI_host.csv")
        self.comp = rows(d / "LI_competitors.csv")
        self.seen = set(seen)

    def latest(self) -> list[dict]:
        best: dict[str, dict] = {}
        for r in self.posts:
            k = r.get("post_id", "")
            if k and (k not in best or (r.get("pulled_at") or "") >= (best[k].get("pulled_at") or "")):
                best[k] = r
        return list(best.values())


def _ss(r: dict):
    imp = num(r.get("impressions"), 0)
    s, se = num(r.get("saves"), 0), num(r.get("sends"), 0)
    if not imp or s is None or se is None:
        return None
    return round((s + se) * 1000 / imp, 1)


def gaps(ctx: Ctx) -> list[str]:
    g = []
    if not ctx.posts:
        g.append("no posts collected yet (the owner's analytics export in the hand-in folder, or the API: tools/li_collect.py)")
    if ctx.posts and all(r.get("saves") in ("", None) for r in ctx.posts):
        g.append("saves and sends not available for these posts (the export or r_member_postAnalytics has no such column)")
    if not ctx.page:
        g.append("Page statistics not available (Community Management API not approved yet, or no Page CSV handed in)")
    g.append("the share of engagers who are the ideal customer (role, company, market) is not in any API: the owner's own view of the engagers")
    return g


def _avg(rs, key, d=1):
    v = [num(r.get(key), d) for r in rs if num(r.get(key), d) is not None]
    return (round(sum(v) / len(v), d) if v else None), len(v)


def posts(ctx: Ctx):
    rs = ctx.latest()
    lines = ["### Posts by author and kind (latest pull per post)"]
    data = []
    for a in ("host", "page"):
        for kind in ("text", "document", "image", "multi_image", "video", "poll", "newsletter"):
            k = [r for r in rs if r.get("author") == a and r.get("kind") == kind]
            if not k:
                continue
            imp, n = _avg(k, "impressions", 0)
            ss = [x for x in (_ss(r) for r in k) if x is not None]
            data.append([a.upper(), kind, n, imp, round(sum(ss) / len(ss), 1) if ss else None, _avg(k, "comments", 0)[0]])
    lines += table(["Author", "Kind", "Posts", "Impressions per post", "Saves+sends per 1k", "Comments per post"], data)
    base = [x for x in (_ss(r) for r in rs) if x is not None]
    med = statistics.median(base) if len(base) >= 3 else None
    lines += ["", "### Latest posts", ""]
    top = sorted(rs, key=lambda r: r.get("created", ""), reverse=True)[:12]
    lines += table(["Post", "Author", "Kind", "Impressions", "Saves+sends per 1k", "Index vs own median", "Followers gained", "Profile views"],
                   [[r.get("post_id"), (r.get("author") or "").upper(), r.get("kind"), num(r.get("impressions"), 0), _ss(r),
                     round(_ss(r) / med, 2) if med and _ss(r) is not None else None, num(r.get("followers_gained"), 0),
                     num(r.get("profile_views"), 0)] for r in top])
    lines.append("Baseline: no baseline yet (fewer than 3 posts with saves and sends)" if med is None
                 else f"Baseline: own median saves+sends per 1k impressions = {round(med, 1)}")
    return lines, {"new_keys": [r["post_id"] for r in rs if r["post_id"] not in ctx.seen]}


def authors(ctx: Ctx):
    rs = ctx.latest()
    lines = ["### HOST vs PAGE (LD-01: about 4 host posts to 1 Page post)"]
    data = []
    for a in ("host", "page"):
        k = [r for r in rs if r.get("author") == a]
        imp, n = _avg(k, "impressions", 0)
        data.append([a.upper(), n, imp, _avg(k, "followers_gained", 0)[0], _avg(k, "profile_views", 0)[0]])
    lines += table(["Author", "Posts", "Impressions per post", "Followers gained per post", "Profile views per post"], data)
    return lines, {}


def timing(ctx: Ctx):
    """LI-11's 6-week slot test: by weekday and hour of the post (account time as written by the collector)."""
    rs = ctx.latest()
    lines = ["### Timing test (by author, weekday and hour)"]
    buckets: dict[tuple, list] = {}
    for r in rs:
        try:
            t = datetime.fromisoformat(str(r.get("created", "")).replace("Z", "+00:00"))
        except ValueError:
            continue
        buckets.setdefault(((r.get("author") or "").upper(), t.strftime("%a"), f"{t.hour:02d}:00"), []).append(r)
    data = []
    for (a, d, h), k in sorted(buckets.items()):
        imp, n = _avg(k, "impressions", 0)
        ss = [x for x in (_ss(r) for r in k) if x is not None]
        data.append([a, d, h, n, imp, round(sum(ss) / len(ss), 1) if ss else None])
    lines += table(["Author", "Day", "Hour", "Posts", "Impressions per post", "Saves+sends per 1k"], data)
    if len(rs) < 12:
        lines.append("Baseline: no baseline yet (fewer than 12 posts: the test needs 6 weeks)")
    return lines, {}


def links(ctx: Ctx):
    """LD-06: log link vs no-link posts for 20 posts before any change of the no-link rule."""
    rs = ctx.latest()
    lines = ["### Link vs no link (LD-06 log)"]
    data = []
    for flag in ("yes", "no"):
        k = [r for r in rs if (r.get("link") or "no") == flag]
        imp, n = _avg(k, "impressions", 0)
        data.append([flag, n, imp])
    lines += table(["Link in post", "Posts", "Impressions per post"], data)
    if len(rs) < 20:
        lines.append("Baseline: no baseline yet (fewer than 20 posts)")
    return lines, {}


def page(ctx: Ctx):
    lines = ["### Page (share and follower statistics, organic)"]
    rs = sorted(ctx.page, key=lambda r: r.get("date", ""))[-8:]
    lines += table(["Date", "Followers", "Impressions", "Unique impressions", "Clicks", "Comments", "Shares"],
                   [[r.get("date"), num(r.get("followers"), 0), num(r.get("impressions"), 0), num(r.get("unique_impressions"), 0),
                     num(r.get("clicks"), 0), num(r.get("comments"), 0), num(r.get("shares"), 0)] for r in rs])
    hs = sorted(ctx.host, key=lambda r: (r.get("date", ""), r.get("metric", "")))[-10:]
    if hs:
        lines += ["", "### Host totals (memberCreatorPostAnalytics)", ""]
        lines += table(["Date", "Metric", "Value"], [[r.get("date"), r.get("metric"), num(r.get("value"), 0)] for r in hs])
    return lines, {}


def competitors(ctx: Ctx):
    lines = ["### Peer voices and Pages (owner hand-in or public data; never scraped)"]
    data = [[r.get("voice"), (r.get("post_url") or "")[:60], (r.get("published") or "")[:10], num(r.get("reactions_or_comments"), 0), num(r.get("outlier"))]
            for r in sorted(ctx.comp, key=lambda r: -(num(r.get("outlier")) or 0))[:10]]
    lines += table(["Voice", "Post", "Published", "Reactions or comments", "Outlier x"], data)
    if not ctx.comp:
        lines.append("Peers: not available (data/LI_competitors.csv empty: the owner's hand-in, LI-05)")
    return lines, {}


BLOCKS = {"posts": posts, "authors": authors, "timing": timing, "links": links, "page": page, "competitors": competitors}
BLOCK_TITLE = {"posts": "posts", "authors": "host vs Page", "timing": "timing test", "links": "link vs no link", "page": "Page growth",
               "competitors": "peers"}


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
    return "no chart: not drawn for LinkedIn (the table in the block has the numbers)"


def fake_sections(ctx, block, receivers):
    """Test-only analyst text: quotes only the block."""
    s = ["", "## Findings", "- The tables above are the current picture; see their rows.", "", "## Why (evidence)",
         "- Each point quotes a row of the numbers block above.", "", "## Data gaps", "- See 'Data gaps' in the numbers block.",
         "", "## Feedback into captions", "- The author and kind with the higher saves and sends index get the next slots."]
    for r in receivers:
        s += ["", f"## For {r}", "- Use the rows above for your next piece of work."]
    s += ["", "## Counter-point / risk", "- Few posts so far: a signal, not a pattern.", "", "## Next step", "- Re-check at the next pull."]
    return "\n".join(s) + "\n"
