"""Python numbers blocks for the YouTube analyst (C-67: the numbers are written by code, the analyst only explains them).

The runner calls prefill() before an analyst job that has "numbers" in team/jobs.json; analytics_check.py then fails
the report if the block was changed or the analyst used a number that is not in it.

Data (written by tools/yt_collect.py from the YouTube Data and Analytics APIs, official only):
  data/YT_videos.csv     video_id, title, kind (long|short), published_at, duration_s, privacy
  data/YT_metrics.csv    video_id, snapshot (D1|D7|D28|D90), age_days, views, engaged_views, impressions, ctr_pct,
                         avg_view_s, avg_view_pct, likes, comments, shares, subs_gained, watch_min, pulled_at
  data/YT_retention.csv  video_id, elapsed_ratio, watch_ratio, relative (audienceRetention report)
  data/YT_traffic.csv    period, source, views, watch_min ;  data/YT_devices.csv period, device, views, watch_min
  data/YT_channel.csv    date, subscribers, views, watch_hours
  data/YT_competitors.csv channel, video_id, title, published_at, views, outlier (views / the channel's median)
Blocks: long, shorts, retention, episodes, traffic, channel, competitors. Missing data is shown as 'not available'
with the reason, never 0.
"""
from __future__ import annotations

import csv
import hashlib
import re
import statistics
from datetime import datetime
from pathlib import Path

import _common  # noqa: E402,F401  (puts the engine on the path when run on its own)
from smm_core import fileio  # noqa: E402

START, END = "<!-- numbers:start", "<!-- numbers:end -->"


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


def mmss(s) -> str:
    s = int(s or 0)
    return f"{s // 60}:{s % 60:02d}"


class Ctx:
    def __init__(self, base: Path, seen=(), profile_text: str = ""):
        self.base = Path(base)
        d = self.base / "data"
        self.videos = {r["video_id"]: r for r in rows(d / "YT_videos.csv") if r.get("video_id")}
        self.metrics = rows(d / "YT_metrics.csv")
        self.retention = rows(d / "YT_retention.csv")
        self.traffic = rows(d / "YT_traffic.csv")
        self.devices = rows(d / "YT_devices.csv")
        self.channel = rows(d / "YT_channel.csv")
        self.comp = rows(d / "YT_competitors.csv")
        self.seen = set(seen)

    def latest(self, kind: str) -> list[dict]:
        best: dict[str, dict] = {}
        order = {"D1": 1, "D7": 7, "D28": 28, "D90": 90}
        for r in self.metrics:
            v = self.videos.get(r.get("video_id", ""), {})
            if v.get("kind") != kind:
                continue
            o = best.get(r["video_id"])
            if not o or order.get(r.get("snapshot"), 0) >= order.get(o.get("snapshot"), 0):
                best[r["video_id"]] = r
        return list(best.values())


def gaps(ctx: Ctx) -> list[str]:
    g = []
    if not ctx.videos:
        g.append("no videos collected yet (tools/yt_collect.py; owner OAuth: tools/yt_oauth.py)")
    if ctx.metrics and all(r.get("impressions") in ("", None, "not available") for r in ctx.metrics):
        g.append("impressions and CTR not available from the API for this channel: the owner's Studio screenshot (Friday)")
    if ctx.videos and not ctx.retention:
        g.append("no retention curve yet (audienceRetention needs about 2 days of data)")
    return g


def perf(ctx: Ctx, kind: str, title: str):
    rs = ctx.latest(kind)
    lines = [f"### {title}"]
    base = [num(r.get("avg_view_pct")) for r in rs if num(r.get("avg_view_pct")) is not None]
    med = statistics.median(base) if len(base) >= 3 else None
    data = []
    for r in sorted(rs, key=lambda r: ctx.videos.get(r["video_id"], {}).get("published_at", ""), reverse=True)[:12]:
        v = ctx.videos.get(r["video_id"], {})
        pct = num(r.get("avg_view_pct"))
        idx = round(pct / med, 2) if med and pct is not None else None
        data.append([r["video_id"], (v.get("title") or "")[:50], r.get("snapshot"), num(r.get("views"), 0), num(r.get("ctr_pct")),
                     num(r.get("avg_view_s"), 0), pct, idx, num(r.get("subs_gained"), 0)])
    lines += table(["Video", "Title", "Snapshot", "Views", "CTR %", "Avg view s", "Avg view %", "Index vs own median", "Subs"], data)
    if len(base) < 3:
        lines.append("Baseline: no baseline yet (fewer than 3 videos of this kind)")
    else:
        lines.append(f"Baseline: own median average view % = {round(med, 1)}")
    return lines, {"new_keys": [r["video_id"] for r in rs if r["video_id"] not in ctx.seen]}


def retention(ctx: Ctx):
    lines = ["### Retention (audienceRetention: watch ratio by elapsed share of the video)"]
    by: dict[str, list[tuple[float, float]]] = {}
    for r in ctx.retention:
        e, w = num(r.get("elapsed_ratio"), 3), num(r.get("watch_ratio"), 3)
        if e is not None and w is not None:
            by.setdefault(r["video_id"], []).append((e, w))
    data = []
    for vid, pts in by.items():
        pts.sort()
        dur = num(ctx.videos.get(vid, {}).get("duration_s"), 0) or 0
        at30 = next((w for e, w in pts if dur and e * dur >= 30), None)
        drops = sorted(((pts[i][1] - pts[i + 1][1], pts[i + 1][0]) for i in range(len(pts) - 1)), reverse=True)[:3]
        drop_s = "; ".join(f"{mmss(e * dur)} (-{round(d * 100, 1)} pts)" for d, e in drops if d > 0.005 and dur) or "none over 0.5 pts"
        end = pts[-1][1] if pts else None
        data.append([vid, (ctx.videos.get(vid, {}).get("title") or "")[:40], round(at30 * 100, 1) if at30 is not None else None,
                     round(end * 100, 1) if end is not None else None, drop_s])
    lines += table(["Video", "Title", "Retention at 0:30 %", "At the end %", "Biggest drops (time, points)"], data)
    lines.append("Feed back: every drop time is matched to the interview script's segment at that time (YT-09 lessons).")
    return lines, {}


def episodes(ctx: Ctx):
    lines = ["### Episodes due for review (7, 28, 90 days)"]
    now = fileio.utcnow()
    data = []
    for vid, v in ctx.videos.items():
        if v.get("kind") != "long":
            continue
        try:
            age = (now - datetime.fromisoformat(v["published_at"].replace("Z", "+00:00"))).days
        except (ValueError, KeyError):
            continue
        snap = next((s for s in (90, 28, 7) if age >= s), None)
        if snap is None:
            continue
        m = next((r for r in ctx.metrics if r.get("video_id") == vid and r.get("snapshot") == f"D{snap}"), {})
        data.append([vid, (v.get("title") or "")[:50], age, f"D{snap}", num(m.get("views"), 0), num(m.get("avg_view_pct")),
                     num(m.get("ctr_pct")), num(m.get("watch_min"), 0)])
    lines += table(["Video", "Title", "Age days", "Snapshot", "Views", "Avg view %", "CTR %", "Watch min"], data)
    return lines, {}


def traffic(ctx: Ctx):
    lines = ["### Traffic sources (latest period)"]
    per = max((r.get("period", "") for r in ctx.traffic), default="")
    data = [[r.get("source"), num(r.get("views"), 0), num(r.get("watch_min"), 0)] for r in ctx.traffic if r.get("period") == per]
    lines += table(["Source", "Views", "Watch min"], sorted(data, key=lambda x: -(x[1] or 0)))
    per_d = max((r.get("period", "") for r in ctx.devices), default="")
    dd = [[r.get("device"), num(r.get("views"), 0), num(r.get("watch_min"), 0)] for r in ctx.devices if r.get("period") == per_d]
    lines += ["", "### Devices (TV share matters for podcasts)"] + table(["Device", "Views", "Watch min"], dd)
    return lines, {}


def channel(ctx: Ctx):
    lines = ["### Channel"]
    rs = sorted(ctx.channel, key=lambda r: r.get("date", ""))[-8:]
    lines += table(["Date", "Subscribers", "Views", "Watch hours"], [[r.get("date"), num(r.get("subscribers"), 0), num(r.get("views"), 0),
                                                                     num(r.get("watch_hours"))] for r in rs])
    return lines, {}


def competitors(ctx: Ctx):
    lines = ["### Competitor outliers (views / the channel's own median; public Data API)"]
    data = [[r.get("channel"), (r.get("title") or "")[:50], r.get("published_at", "")[:10], num(r.get("views"), 0), num(r.get("outlier"))]
            for r in sorted(ctx.comp, key=lambda r: -(num(r.get("outlier")) or 0))[:10]]
    lines += table(["Channel", "Title", "Published", "Views", "Outlier x"], data)
    return lines, {"new_keys": [r.get("video_id", "") for r in ctx.comp if r.get("video_id") not in ctx.seen]}


BLOCKS = {"long": lambda c: perf(c, "long", "Long videos"), "shorts": lambda c: perf(c, "short", "Shorts"), "retention": retention,
          "episodes": episodes, "traffic": traffic, "channel": channel, "competitors": competitors}
BLOCK_TITLE = {"long": "long videos", "shorts": "Shorts", "retention": "retention", "episodes": "episode reviews",
               "traffic": "traffic and devices", "channel": "channel growth", "competitors": "competitors"}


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
    """A subscriber chart needs matplotlib (optional): without it, a reason string."""
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        return "no chart: matplotlib not installed (optional tool)"
    return "no chart: not drawn for YouTube yet (the table in the block has the numbers)"


def fake_sections(ctx, block, receivers):
    """Test-only analyst text: quotes only the block."""
    s = ["", "## Findings", "- The table above is the current picture; see its rows.", "", "## Why (evidence)",
         "- Each point quotes a row of the numbers block above.", "", "## Data gaps", "- See 'Data gaps' in the numbers block.",
         "", "## Feedback into scripts", "- Drop times above go to the interview script's segment at that time."]
    for r in receivers:
        s += ["", f"## For {r}", "- Use the rows above for your next piece of work."]
    s += ["", "## Counter-point / risk", "- Few videos so far: a signal, not a pattern.", "", "## Next step", "- Re-check at the next snapshot."]
    return "\n".join(s) + "\n"
