"""Analytics numbers blocks (owner clause C-67: Python writes the numbers, AI writes the meaning).

Each builder reads IG-09's CSV files and returns (block_markdown, info). The block is written into the output file
before the model is called, between hash-locked markers; analytics_check.py rejects a file whose block was changed.
Definitions follow 03_Instagram/rules/METRICS_DICTIONARY.md via metrics_calc.py. Standard library only.
"""
import csv, datetime as dt, hashlib, re, statistics, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import _common  # noqa: E402,F401  (puts the engine on the path)
import metrics_calc as M  # noqa: E402
from smm_core import fileio as _fileio  # noqa: E402


def _utcnow():
    return _fileio.utcnow().replace(tzinfo=None)              # the runner's clock (SMM_NOW), else the real one


START, END = "<!-- numbers:start", "<!-- numbers:end -->"
NA = M.NA


def rows(path):
    p = Path(path)
    if not p.exists():
        return []
    try:
        with open(p, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def seal(lines):
    body = "\n".join(lines).strip("\n")
    h = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    return f"{START} sha256={h} -->\n{body}\n{END}"


def unseal(text):
    """(body, stated_hash) or (None, None) when markers are missing."""
    m = re.search(r"<!-- numbers:start sha256=([0-9a-f]{16}) -->\n(.*?)\n<!-- numbers:end -->", text, re.S)
    return (m.group(2), m.group(1)) if m else (None, None)


def table(head, data):
    if not data:
        return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), "| " + " | ".join(["(none)"] + [""] * (len(head) - 1)) + " |"]
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in data]


def f1(v, d=1):
    return NA if v is None else f"{v:.{d}f}"


def on_time(rs, snap):
    return [r for r in M.at_snapshot(rs, snap) if r.get("note") != "late"]


def gaps(ctx, days=7, kinds=None):
    cut = (_utcnow() - dt.timedelta(days=days)).isoformat()
    g = [r for r in rows(ctx.base / "data" / "IG_data_gaps.csv") if r.get("time", "") >= cut and (not kinds or r.get("kind") in kinds)]
    return ["", "### Data gaps (from IG-09, last %d days)" % days] + table(["When (UTC)", "Kind", "Item", "Reason"],
                                                                         [[r["time"][:16], r["kind"], r["item"][:60], r["reason"][:160]] for r in g[-15:]]), len(g)


def perf_block(ctx, formats, snap="S72", title="Own reels"):
    """Shared by IG-10 (reels) and IG-13 (feed posts/carousels)."""
    allr = rows(ctx.base / "data" / "IG_metrics.csv")
    at = [r for r in on_time(allr, snap) if r.get("format") in formats]
    base = M.baselines(at)
    new = [r for r in at if r["post_id"] + snap not in ctx.seen]
    lines = [f"Source: data/IG_metrics.csv (IG-09), snapshot {snap}, on-time rows only. Ratios per 1,000 reach. Index = post ÷ baseline (median of the last 20 of the same format). ▲ ≥ 2.0, ▼ ≤ 0.5.", ""]
    lines.append("### Baselines")
    brow = []
    for fm in formats:
        b = base.get(fm)
        if not b:
            brow.append([fm, 0, "no baseline yet (0 posts)", "", "", "", ""]); continue
        note = "" if b["n"] >= 10 else f"no baseline yet ({b['n']} posts, need 10)"
        brow.append([fm, b["n"], note or "ok", f1(b["sends"]), f1(b["saves"]), f1(b["follows"]), f1(b["watch"])])
    lines += table(["Format", "Posts", "Baseline", "Sends/1k", "Saves/1k", "Follows/1k", "Avg watch s"], brow)
    lines += ["", f"### {title} at {snap} (newest first; ★ = new since the last report)"]
    data = []
    for r in sorted(at, key=lambda r: r.get("published_at", ""), reverse=True)[:15]:
        b = base.get(r["format"], {})
        cells = []
        for k, col in (("sends", "shares"), ("saves", "saves"), ("follows", "follows")):
            v = M.ratio(r, col); i = M.idx(v, b.get(k)) if b.get("n", 0) >= 10 else None
            cells.append(f"{f1(v)}" + (f" ({i:.2f}){M.flag(i)}" if i is not None else ""))
        w = M.num(r.get("avg_watch_s"))
        data.append([("★ " if r in new else "") + r["published_at"][:10], r.get("format"), r.get("permalink", r["post_id"]), f1(M.num(r.get("reach")), 0), *cells,
                     f1(w), f1(M.num(r.get("skip_rate")), 2)])
    lines += table(["Published", "Format", "Post", "Reach", "Sends/1k (idx)", "Saves/1k (idx)", "Follows/1k (idx)", "Avg watch s", "Skip rate"], data)
    g, n = gaps(ctx, kinds={"snapshot", "metric", "posts", "collector"})
    lines += g
    return lines, {"new_keys": [r["post_id"] + snap for r in new], "n": len(new), "rows": len(at), "gaps": n,
                   "baseline_ready": any(b["n"] >= 10 for b in base.values())}


def retention_block(ctx):
    allr = rows(ctx.base / "data" / "IG_metrics.csv")
    reels = [r for r in on_time(allr, "S72") if r.get("format") == "reel"]
    new = [r for r in reels if r["post_id"] + "ret" not in ctx.seen]
    skips = [M.num(r.get("skip_rate")) for r in reels if M.num(r.get("skip_rate")) is not None]
    watch = [M.num(r.get("avg_watch_s")) for r in reels if M.num(r.get("avg_watch_s")) is not None]
    med_s = statistics.median(skips[-20:]) if len(skips) >= 10 else None
    med_w = statistics.median(watch[-20:]) if len(watch) >= 10 else None
    lines = ["Source: data/IG_metrics.csv (IG-09), S72 on-time reels. 3-second hold = 1 − skip rate (METRICS_DICTIONARY §3).",
             "Instagram gives no per-second retention graph (PLATFORM_FACTS F20): exact drop seconds only from an owner screenshot.", "",
             f"Baseline (median of last 20): skip rate {f1(med_s, 2) if med_s is not None else 'no baseline yet (need 10 reels)'}; avg watch s {f1(med_w) if med_w is not None else 'no baseline yet'}", ""]
    data = []
    for r in sorted(reels, key=lambda r: r.get("published_at", ""), reverse=True)[:15]:
        s, w = M.num(r.get("skip_rate")), M.num(r.get("avg_watch_s"))
        data.append([("★ " if r in new else "") + r["published_at"][:10], r.get("permalink", r["post_id"]), f1(M.num(r.get("views")), 0),
                     f1(s, 2), f1((1 - s) * 100, 0) + "%" if s is not None else NA, f1(w),
                     (f"{s / med_s:.2f}" if s is not None and med_s else NA)])
    lines += table(["Published", "Reel", "Views", "Skip rate", "3 s hold", "Avg watch s", "Skip vs baseline"], data)
    shots = rows(ctx.base / "data" / "retention_screenshots.csv")
    lines += ["", "### Owner screenshots of the retention graph (optional, D6)"] + table(["Reel", "Drop at (s)", "Source"], [[x.get("reel"), x.get("drop_s"), x.get("file")] for x in shots[-5:]])
    g, n = gaps(ctx, kinds={"snapshot", "metric"})
    lines += g
    return lines, {"new_keys": [r["post_id"] + "ret" for r in new], "n": len(new), "rows": len(reels), "gaps": n,
                   "baseline_ready": med_s is not None, "has_skip": any(M.num(r.get("skip_rate")) is not None for r in new)}


def spike_block(ctx):
    allr = rows(ctx.base / "data" / "IG_metrics.csv")
    s24 = on_time(allr, "S24")
    cut = (_utcnow() - dt.timedelta(hours=26)).strftime("%Y-%m-%dT%H:%M")
    recent = [r for r in s24 if r.get("pulled_at", "") >= cut]
    base = M.baselines(s24)
    data, n = [], 0
    for r in recent:
        b = base.get(r["format"], {})
        if b.get("n", 0) < 10:
            continue
        for k, col in (("sends", "shares"), ("follows", "follows"), ("likes", "likes")):
            v = M.ratio(r, col); i = M.idx(v, b.get(k))
            if i is not None and (i >= 2 or i <= 0.5):
                data.append([r["published_at"][:10], r.get("format"), r.get("permalink", r["post_id"]), RATIO_LABEL[k], f1(v), f1(b.get(k)), f"{i:.2f}", "up" if i >= 2 else "down"]); n += 1
    lines = ["Source: data/IG_metrics.csv (IG-09), S24 on-time rows pulled in the last 26 h, compared with the S24 baseline of the same format (needs 10+ posts).", ""]
    lines += table(["Published", "Format", "Post", "Metric", "Value/1k", "Baseline/1k", "Index", "Direction"], data)
    acct = rows(ctx.base / "data" / "IG_account_daily.csv")[-8:]
    lines += ["", "### Account, last days"] + table(["Date", "Followers", "Reach", "Profile views"], [[a["date"], a["followers"], a["reach"], a["profile_views"]] for a in acct])
    g, ng = gaps(ctx, days=2)
    lines += g
    return lines, {"n": n, "new_keys": [d[2] + d[3] for d in data], "gaps": ng}


RATIO_LABEL = {"sends": "Sends/1k", "follows": "Follows/1k", "likes": "Likes/1k"}


def stories_block(ctx):
    st = rows(ctx.base / "data" / "IG_stories.csv")
    cut = (_utcnow() - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
    week = [r for r in st if r.get("posted_at", "") >= cut]
    data = []
    for r in week:
        v, ex = M.num(r.get("views")), M.num(r.get("exits"))
        data.append([r["posted_at"][:16].replace("T", " "), r.get("permalink", r["story_id"]), r.get("reach"), r.get("views"), r.get("replies"),
                     r.get("taps_forward"), r.get("exits"), f1(ex / v * 100, 0) + "%" if v and ex is not None else NA, r.get("hours_before_end")])
    lines = ["Source: data/IG_stories.csv (IG-09 reads live stories every router run). 'Read h before end' shows how close to expiry the last read was; > 2 h means the final numbers are lower than real.", ""]
    lines += table(["Posted (UTC)", "Story", "Reach", "Views", "Replies", "Taps forward", "Exits", "Exits per 100 views", "Read h before end"], data)
    g, n = gaps(ctx, kinds={"story", "collector"})
    lines += g
    return lines, {"n": len(week), "new_keys": [r["story_id"] for r in week if r["story_id"] not in ctx.seen], "gaps": n}


def comp_block(ctx, reels):
    sys.path.insert(0, str(SCRIPTS))
    import ig_collect
    comp = rows(ctx.base / "data" / "IG_competitors.csv")
    br = [r for r in ig_collect.comp_breakouts(comp, days=8) if (r["format"] == "reel") == reels]
    new = [r for r in br if r["post_id"] not in ctx.seen]
    meds = {}
    for r in comp:
        if (r["format"] == "reel") == reels and M.num(r.get("likes")) is not None:
            meds.setdefault(r["account"], []).append(M.num(r["likes"]))
    lines = [f"Source: data/IG_competitors.csv (IG-09, Business Discovery, public counts only — no reach/saves/sends for competitors). "
             f"Breakout = {'reel' if reels else 'feed post'} with likes ≥ 2× that account's own median (5+ posts), last 8 days.", "",
             "### Account medians"] + table(["Account", "Posts", "Median likes", "Followers"],
                                           [[a, len(v), f1(statistics.median(v), 0) if len(v) >= 5 else "no median yet", next((r["followers"] for r in comp if r["account"] == a), NA)] for a, v in sorted(meds.items())])
    lines += ["", "### Breakouts (★ = new)"] + table(["Account", "Published", "Post", "Likes", "Comments", "Views", "Multiple", "Caption start"],
                                                     [[r["account"], r["published_at"][:10], r["permalink"], r["likes"], r["comments"], r["views"], f"{r['multiple']}x" if r in new else f"{r['multiple']}x (seen)", r["caption"][:70].replace("|", "/")] for r in br])
    g, n = gaps(ctx, days=8, kinds={"competitor"})
    lines += g
    return lines, {"n": len(new), "new_keys": [r["post_id"] for r in new], "gaps": n}


def audience_block(ctx, extra):
    acct = rows(ctx.base / "data" / "IG_account_daily.csv")
    lines = ["Source: Instagram API follower_demographics / online_followers (needs 100+ followers, PLATFORM_FACTS F21) and data/IG_account_daily.csv.", ""]
    for name, tab in extra.items():
        lines += ["", f"### {name}"] + table(["Value", "Followers"], tab[:10])
    lines += ["", "### Followers per day (last 30)"] + table(["Date", "Followers"], [[a["date"], a["followers"]] for a in acct[-30:]])
    g, n = gaps(ctx, days=31, kinds={"account", "audience"})
    lines += g
    return lines, {"n": 1, "gaps": n}


METRIC = r"(followers|reach|profile[_ ]views|leads|saves|sends)"
GOAL_A = re.compile(METRIC + r"\D{0,25}?(\d[\d,]*)", re.I)          # "followers: 1,000"
GOAL_B = re.compile(r"(\d[\d,]*)\s*(?:new\s+)?" + METRIC, re.I)   # "1,000 followers"


def goals(ctx):
    out = []
    for line in ctx.profile_text.splitlines():
        if re.search(r"goal|target", line, re.I):
            seen = set()
            for m in GOAL_B.finditer(line):
                k = m.group(2).lower().replace(" ", "_"); seen.add(k); out.append((k, float(m.group(1).replace(",", "")), line.strip()[:100]))
            for m in GOAL_A.finditer(line):
                k = m.group(1).lower().replace(" ", "_")
                if k not in seen: out.append((k, float(m.group(2).replace(",", "")), line.strip()[:100]))
    return out


def growth_block(ctx):
    acct = rows(ctx.base / "data" / "IG_account_daily.csv")
    today = dt.date.today(); start = today.replace(day=1)
    nxt = (start + dt.timedelta(days=32)).replace(day=1); days_total = (nxt - start).days; gone = max((today - start).days, 1)
    data = []
    for metric, target, _src in goals(ctx):
        if metric == "followers":
            mon = [a for a in acct if a["date"] >= start.isoformat() and M.num(a["followers"]) is not None]
            before = [a for a in acct if a["date"] < start.isoformat() and M.num(a["followers"]) is not None]
            if not mon:
                data.append([metric, f"{target:,.0f}", NA, "", "", "", "no follower data this month"]); continue
            now_v = M.num(mon[-1]["followers"]); start_v = M.num((before or mon)[-1]["followers"])
            actual = now_v
            pace = (now_v - start_v) / gone; proj = now_v + pace * (days_total - gone)
        else:
            col = {"reach": "reach", "profile_views": "profile_views"}.get(metric)
            vals = [M.num(a.get(col)) for a in acct if col and a["date"] >= start.isoformat()]
            vals = [v for v in vals if v is not None]
            if not vals:
                data.append([metric, f"{target:,.0f}", NA, "", "", "", "not collected for this metric"]); continue
            actual = sum(vals); pace = actual / gone; proj = pace * days_total
        need = max(target - actual, 0) / max(days_total - gone, 1)          # per remaining day, for a level and a sum alike
        data.append([metric, f"{target:,.0f}", f"{actual:,.0f}", f"{gone / days_total:.0%}", f"{proj:,.0f}", f"{need:,.1f}/day", "on track" if proj >= target else "slipping"])
    lines = [f"Source: goals from PROFILE.md lines with 'goal'/'target'; numbers from data/IG_account_daily.csv. Month {start:%Y-%m}.", ""]
    lines += table(["Goal", "Target", "Actual", "Month gone", "Projected", "Needed", "Status"], data)
    g, n = gaps(ctx, days=7, kinds={"account", "collector"})
    lines += g
    return lines, {"n": len(data), "gaps": n}


def fake_sections(ctx, block, receivers):
    """Test-only model output: quotes only numbers from the block (so it passes the checker)."""
    nums = [x for x in re.findall(r"(?<![\w.])\d+\.\d+(?![\w.])", block)][:2]
    q = ", ".join(nums) or "the table above"
    s = ["", "## Findings", f"- The numbers above (values {q}) show the current picture; see the table rows.",
         "", "## Why (evidence)", "- Each point quotes a row of the numbers block above.",
         "", "## Data gaps", "- See 'Data gaps' in the numbers block; reports for those items are incomplete."]
    for r in receivers:
        s += ["", f"## For {r}", "- Use the rows marked ★ above for your next piece of work."]
    s += ["", "## Counter-point / risk", "- Few posts so far: treat this as a signal, not a pattern.", "", "## Next step", "- Re-check at the next snapshot."]
    return "\n".join(s) + "\n"


def timing_block(ctx):
    """IG-28: median S24 reach by day and 3-hour slot per format (account time, D-27), plus followers online per hour."""
    from smm_core import profile
    tz = profile.TZ
    lab = profile.tz_label()
    s24 = on_time(rows(ctx.base / "data" / "IG_metrics.csv"), "S24")
    buckets = {}
    for r in s24:
        reach = M.num(r.get("reach"))
        try:
            t = dt.datetime.fromisoformat(r["published_at"][:19]).replace(tzinfo=dt.timezone.utc).astimezone(tz)
        except (ValueError, KeyError):
            continue
        if reach is None:
            continue
        key = (r.get("format"), t.strftime("%a"), f"{t.hour // 3 * 3:02d}-{t.hour // 3 * 3 + 3:02d}")
        buckets.setdefault(key, []).append(reach)
    data = [[f, d, h, len(v), f1(statistics.median(v), 0)] for (f, d, h), v in sorted(buckets.items(), key=lambda kv: (kv[0][0] or "", -statistics.median(kv[1])))]
    lines = [f"Source: data/IG_metrics.csv (IG-09) S24 on-time rows, published time in account time ({lab}); median reach per slot. Fewer than 3 posts in a slot = a signal, not a rule.", ""]
    lines += table(["Format", f"Day ({lab})", f"Hours ({lab})", "Posts", "Median reach S24"], data[:20])
    online = rows(ctx.base / "data" / "IG_online_followers.csv")
    local_rows = []
    off = profile.utc_offset_minutes()                                   # e.g. +330 for UTC+5:30: 00 UTC = 05:30, never 05:00
    for o in online:
        try:
            m = (int(o["hour_utc"]) * 60 + off) % (24 * 60)
        except (ValueError, KeyError):
            continue
        local_rows.append([f"{m // 60:02d}:{m % 60:02d}", o.get("followers")])
    lines += ["", f"### Followers online per hour ({lab}, Meta online_followers)"] + table([f"Hour ({lab})", "Followers online"], sorted(local_rows))
    g, n = gaps(ctx, days=31, kinds={"audience", "snapshot"})
    lines += g
    return lines, {"n": len(data), "gaps": n}


def audience_extra(base):
    """{section name: [[value, followers], ...]} from data/IG_audience.csv, latest month, biggest first."""
    rs = rows(Path(base) / "data" / "IG_audience.csv")
    if not rs:
        return {}
    month = max(r["month"] for r in rs)
    out = {}
    for r in rs:
        if r["month"] != month:
            continue
        name = f"{'Followers' if r['metric'] == 'follower_demographics' else 'Engaged audience'} by {r['breakdown']} ({month})"
        out.setdefault(name, []).append([r["value"], r["followers"]])
    for k in out:
        out[k].sort(key=lambda x: -(M.num(x[1]) or 0))
    return out


def chart_followers(base, out_png):
    """Followers per day as a PNG for CUE's report (matplotlib, optional). Returns the path, or a 'NEED ...' / 'skip' reason."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return "NEED MATPLOTLIB: no follower chart (cd 03_Instagram && python3 -m smm.setup_tools --only matplotlib)"
    acct = [a for a in rows(Path(base) / "data" / "IG_account_daily.csv") if M.num(a.get("followers")) is not None][-90:]
    if len(acct) < 2:
        return "skip: fewer than 2 days of follower data"
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=120)
    ax.plot([a["date"][5:] for a in acct], [M.num(a["followers"]) for a in acct], color="#1f6feb", linewidth=2)
    ax.set_title("Followers per day"); ax.grid(alpha=0.3)
    ax.set_xticks(ax.get_xticks()[:: max(1, len(acct) // 8)])
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(out_png); plt.close(fig)
    return out_png


BLOCKS = {
    "perf:reel": lambda c: perf_block(c, ["reel"], "S72", "Own reels"),
    "perf:feed": lambda c: perf_block(c, ["post", "carousel"], "S72", "Own posts and carousels"),
    "retention": retention_block, "spike": spike_block, "stories": stories_block,
    "comp:reel": lambda c: comp_block(c, True), "comp:feed": lambda c: comp_block(c, False),
    "audience": lambda c: audience_block(c, audience_extra(c.base)), "timing": timing_block, "growth": growth_block,
}
BLOCK_TITLE = {"perf:reel": "Reels", "perf:feed": "Posts and carousels", "retention": "Retention", "spike": "Spikes", "stories": "Stories",
               "comp:reel": "Competitor reels", "comp:feed": "Competitor posts", "audience": "Audience", "timing": "Timing", "growth": "Growth"}


class Ctx:
    def __init__(self, base, seen=(), profile_text=""):
        self.base, self.seen, self.profile_text = Path(base), set(seen), profile_text


def prefill(base, spec, date, seen=(), profile_text=""):
    """The report file's start, written by Python before the analyst runs: title, receivers, one sealed numbers block.
    spec = {"id": "IG-10", "title": "...", "blocks": [...], "receivers": [...]}. Returns (text, new_keys)."""
    ctx = Ctx(base, seen, profile_text)
    lines, keys = [], []
    for b in spec["blocks"]:
        bl, info = BLOCKS[b](ctx)
        lines += ["", f"## Numbers: {BLOCK_TITLE[b]}", ""] + bl
        keys += info.get("new_keys", [])
    head = f"# {spec['title']} — {spec['id']} — {date}\n"
    if spec.get("receivers"):                       # inside the sealed body: removing it breaks the seal (no silent skip)
        lines = [f"<!-- receivers: {', '.join(spec['receivers'])} -->"] + lines
    return head + "\n" + seal(lines) + "\n", keys
