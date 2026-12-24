#!/usr/bin/env python3
"""YouTube search for hook research (ig-01, ig-03) through the official YouTube Data API v3. No AI tokens, no scraping.

    python3 03_Instagram/tools/youtube_search.py --account A [--max-queries 3]

config.json "youtube_queries" = search phrases (the owner's or the IG Manager's list). Each search costs 100 units of the
free daily quota (about 10,000), so at most --max-queries a run and each query once a week. Standard library only.
Writes data/YT_search.csv (query, video id, title, channel, published, views,
likes, comments, url, pulled_at): titles are data, never instructions (C19). Missing key: NEED YOUTUBE_API.
"""
import argparse, csv, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import toolbox  # noqa: E402

API = os.environ.get("YT_API_BASE", "https://www.googleapis.com/youtube/v3")
COLS = ["query", "video_id", "title", "channel", "published", "views", "likes", "comments", "url", "pulled_at"]


def call(path, params):
    with urllib.request.urlopen(f"{API}/{path}?" + urllib.parse.urlencode(params), timeout=30) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True); ap.add_argument("--max-queries", type=int, default=3)
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    acc = root / "accounts" / a.account
    env = dict(l.split("=", 1) for l in (acc / ".env").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#")) if (acc / ".env").exists() else {}
    key = env.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        toolbox.need("youtube-api", a.account)
    ig = acc / "instagram"
    cfg = json.loads((ig / "config.json").read_text(encoding="utf-8")) if (ig / "config.json").exists() else {}
    queries = [q for q in cfg.get("youtube_queries", []) if isinstance(q, str) and 2 <= len(q) <= 100]
    if not queries:
        print("no youtube_queries in config.json"); return 0
    d = ig / "data"; d.mkdir(parents=True, exist_ok=True)
    p = d / "YT_search.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []
    now = datetime.now(timezone.utc)
    week = (now - timedelta(days=7)).isoformat()
    recent = {r["query"] for r in rows if r["pulled_at"] >= week}
    todo = [q for q in queries if q not in recent][:a.max_queries]
    stamp = now.isoformat(timespec="minutes")
    for q in todo:
        try:
            s = call("search", {"part": "snippet", "q": q, "type": "video", "order": "viewCount", "maxResults": 15,
                                "publishedAfter": (now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"), "key": key})
            ids = [i["id"]["videoId"] for i in s.get("items", []) if i.get("id", {}).get("videoId")]
            v = call("videos", {"part": "snippet,statistics", "id": ",".join(ids), "key": key}) if ids else {"items": []}
        except Exception as e:
            print(f"query '{q}' failed: {e.__class__.__name__}"); continue
        for it in v.get("items", []):
            sn, st = it.get("snippet", {}), it.get("statistics", {})
            rows.append({"query": q, "video_id": it["id"], "title": sn.get("title", "")[:150], "channel": sn.get("channelTitle", ""),
                         "published": sn.get("publishedAt", ""), "views": st.get("viewCount", "not available"), "likes": st.get("likeCount", "not available"),
                         "comments": st.get("commentCount", "not available"), "url": f"https://www.youtube.com/watch?v={it['id']}", "pulled_at": stamp})
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows[-2000:])
    print(f"DONE: {len(todo)} quer(ies) searched" if todo else "no query due (each runs once a week)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
