#!/usr/bin/env python3
"""Instagram metrics calculator (S2). Used by IG-10 to IG-18 and IG-28.

Follows 03_Instagram/rules/METRICS_DICTIONARY.md exactly:
  - ratios per 1,000 reach, never raw counts
  - compare only rows at the same snapshot (S1, S24, S72, S7, S28)
  - baseline = median of the last 20 posts of the same format at the same snapshot
  - fewer than 10 posts of a format -> "no baseline yet", no winners or losers
  - performance index = value / baseline; >= 2.0 outlier high, <= 0.5 outlier low

Input: accounts/<account>/instagram/data/IG_metrics.csv (written by ig_collect.py) or any CSV with
the same columns. Missing values stay missing ("not available"); they are never treated as 0.

Usage:
  python3 metrics_calc.py posts   --csv <file> --snapshot S72 [--format reel] [--since 2026-11-01] [--out file.md]
  python3 metrics_calc.py timing  --csv <file> --snapshot S72 --tz <account timezone, e.g. Europe/London> [--out file.md]
  python3 metrics_calc.py growth  --csv <file> --metric follows --target 1500 --month 2026-12 [--out file.md]
Read-only. Standard library only.
"""
import argparse, csv, datetime as dt, statistics, sys
from collections import defaultdict
try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

NA = "not available"
RATIOS = {  # name: (numerator column, label)
    "sends": ("shares", "Sends/1k reach"),
    "likes": ("likes", "Likes/1k reach"),
    "saves": ("saves", "Saves/1k reach"),
    "comments": ("comments", "Comments/1k reach"),
    "follows": ("follows", "Follows/1k reach"),
    "visits": ("profile_visits", "Profile visits/1k reach"),
}
SNAP_HOURS = {"S1": (0.5, 3), "S24": (20, 30), "S72": (60, 90), "S7": (150, 200), "S28": (600, 800)}


def num(v):
    if v is None:
        return None
    v = str(v).strip()
    if v == "" or v.lower() in (NA, "na", "n/a", "none", "null", "check"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit(f"BLOCKED: {path} has no rows")
    return rows


def at_snapshot(rows, snap):
    """Keep rows labelled with the snapshot; if 'age_hours' exists, also require the age window.
    When a post was pulled several times for the same snapshot, keep the latest pull."""
    lo, hi = SNAP_HOURS[snap]
    best = {}
    for r in rows:
        if r.get("snapshot") != snap:
            continue
        age = num(r.get("age_hours"))
        if age is not None and not (lo <= age <= hi):
            continue
        key = r.get("post_id")
        if key not in best or (r.get("pulled_at", "") > best[key].get("pulled_at", "")):
            best[key] = r
    return list(best.values())


def ratio(r, col):
    reach, x = num(r.get("reach")), num(r.get(col))
    if reach is None or reach <= 0 or x is None:
        return None
    return x / reach * 1000


def published(r):
    try:
        return dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00").replace("+0000", "+00:00"))
    except Exception:
        return None


def baselines(rows):
    """Median of the last 20 posts per format for every ratio and avg watch."""
    by_fmt = defaultdict(list)
    for r in rows:
        by_fmt[r.get("format", NA)].append(r)
    out = {}
    for fmt, rs in by_fmt.items():
        rs = sorted(rs, key=lambda r: published(r) or dt.datetime.min.replace(tzinfo=dt.timezone.utc))[-20:]
        b = {"n": len(rs)}
        for k, (col, _) in RATIOS.items():
            vals = [v for v in (ratio(r, col) for r in rs) if v is not None]
            b[k] = statistics.median(vals) if len(vals) >= 10 else None
        w = [v for v in (num(r.get("avg_watch_s")) for r in rs) if v is not None]
        b["watch"] = statistics.median(w) if len(w) >= 10 else None
        s = [v for v in (num(r.get("skip_rate")) for r in rs) if v is not None]
        b["skip"] = statistics.median(s) if len(s) >= 10 else None
        out[fmt] = b
    return out


def idx(v, base):
    if v is None or base in (None, 0):
        return None
    return v / base


def fmt(v, d=1):
    return NA if v is None else f"{v:.{d}f}"


def flag(i):
    if i is None:
        return ""
    return " ▲" if i >= 2.0 else (" ▼" if i <= 0.5 else "")


def cmd_posts(a):
    snap_rows = at_snapshot(load(a.csv), a.snapshot)          # the CSV is read and parsed once
    rows = snap_rows
    if a.since:
        rows = [r for r in rows if (published(r) and published(r).date().isoformat() >= a.since)]
    base = baselines(snap_rows)
    if a.format:
        rows = [r for r in rows if r.get("format") == a.format]
    lines = [f"# Post performance at {a.snapshot} — metrics_calc.py — {dt.date.today()}", "",
             "Ratios per 1,000 reach. Index = post ÷ format baseline (median of last 20 at same snapshot). ▲ ≥ 2.0, ▼ ≤ 0.5.", ""]
    lines.append("## Baselines")
    lines.append("| Format | Posts in baseline | Sends | Likes | Saves | Follows | Avg watch s | Skip rate |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for f_, b in sorted(base.items()):
        note = "" if b["n"] >= 10 else " (no baseline yet: < 10 posts)"
        lines.append(f"| {f_}{note} | {b['n']} | {fmt(b['sends'])} | {fmt(b['likes'])} | {fmt(b['saves'])} | {fmt(b['follows'])} | {fmt(b['watch'])} | {fmt(b['skip'],2)} |")
    lines += ["", "## Posts", "| Published | Format | Post | Reach | Sends (idx) | Likes (idx) | Saves (idx) | Follows (idx) | Avg watch s (idx) | Skip rate | Boosted |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: published(r) or dt.datetime.min.replace(tzinfo=dt.timezone.utc), reverse=True):
        b = base.get(r.get("format"), {})
        cells = []
        for k in ("sends", "likes", "saves", "follows"):
            v = ratio(r, RATIOS[k][0]); i = idx(v, b.get(k))
            cells.append(f"{fmt(v)} ({fmt(i,2)}){flag(i)}")
        w = num(r.get("avg_watch_s")); wi = idx(w, b.get("watch"))
        cells.append(f"{fmt(w)} ({fmt(wi,2)}){flag(wi)}")
        p = published(r)
        lines.append(f"| {p.date() if p else NA} | {r.get('format')} | {r.get('permalink', r.get('post_id'))} | {fmt(num(r.get('reach')),0)} | "
                     + " | ".join(cells) + f" | {fmt(num(r.get('skip_rate')),2)} | {r.get('boosted', NA)} |")
    lines += ["", "Rules: a winner needs index ≥ 1.5 on sends or watch time; a pattern needs 3+ posts; boosted posts are not compared with organic ones."]
    out(a, "\n".join(lines))


def cmd_timing(a):
    rows = at_snapshot(load(a.csv), a.snapshot)
    base = baselines(rows)
    tz = ZoneInfo(a.tz) if (ZoneInfo and a.tz) else dt.timezone.utc
    cells = defaultdict(list)
    for r in rows:
        p = published(r); b = base.get(r.get("format"), {})
        i = idx(ratio(r, "shares"), b.get("sends"))
        if p is None or i is None:
            continue
        lp = p.astimezone(tz)
        cells[(lp.strftime("%a"), lp.hour // 3 * 3)].append(i)
    lines = [f"# Posting time vs performance — {a.snapshot} — tz {a.tz}", "",
             "Median sends index of posts published in each slot (n = posts). Slots with n < 3 are not evidence.", "",
             "| Day | 3-hour window | Posts | Median sends index |", "|---|---|---|---|"]
    for (d, h), v in sorted(cells.items(), key=lambda kv: -statistics.median(kv[1])):
        lines.append(f"| {d} | {h:02d}:00–{h+3:02d}:00 | {len(v)} | {statistics.median(v):.2f}{'' if len(v) >= 3 else ' (weak)'} |")
    if not cells:
        lines.append("| not available | | 0 | |")
    out(a, "\n".join(lines))


def cmd_growth(a):
    rows = load(a.csv)
    y, m = map(int, a.month.split("-"))
    start = dt.date(y, m, 1)
    end = (dt.date(y + (m == 12), m % 12 + 1, 1))
    today = min(dt.date.today(), end - dt.timedelta(days=1))
    days_total = (end - start).days
    days_gone = max((today - start).days + 1, 1)
    latest = {}
    for r in rows:  # latest pull per post
        p = published(r)
        if p is None or not (start <= p.date() < end):
            continue
        if r["post_id"] not in latest or r.get("pulled_at", "") > latest[r["post_id"]].get("pulled_at", ""):
            latest[r["post_id"]] = r
    vals = [num(r.get(a.metric)) for r in latest.values()]
    actual = sum(v for v in vals if v is not None)
    missing = sum(1 for v in vals if v is None)
    pace = actual / days_gone
    projected = pace * days_total
    need = (a.target - actual) / max(days_total - days_gone, 1)
    lines = [f"# Growth tracker — {a.metric} — {a.month}", "",
             "| Target | Actual so far | % of month gone | Projected | On track? | Needed per remaining day |", "|---|---|---|---|---|---|",
             f"| {a.target:,.0f} | {actual:,.0f} | {days_gone / days_total:.0%} | {projected:,.0f} | {'yes' if projected >= a.target else 'no'} | {max(need,0):,.1f} |",
             "", f"Posts counted: {len(latest)} (missing {a.metric}: {missing}). Post-level sums only; account-level follows from Insights can differ."]
    out(a, "\n".join(lines))


def out(a, text):
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"DONE: {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    for name in ("posts", "timing", "growth"):
        s = sp.add_parser(name)
        s.add_argument("--csv", required=True)
        s.add_argument("--out")
        if name in ("posts", "timing"):
            s.add_argument("--snapshot", default="S72", choices=list(SNAP_HOURS))
        if name == "posts":
            s.add_argument("--format"); s.add_argument("--since")
        if name == "timing":
            s.add_argument("--tz", default="UTC")
        if name == "growth":
            s.add_argument("--metric", required=True); s.add_argument("--target", type=float, required=True)
            s.add_argument("--month", required=True)
    a = p.parse_args()
    {"posts": cmd_posts, "timing": cmd_timing, "growth": cmd_growth}[a.cmd](a)
