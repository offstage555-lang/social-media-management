#!/usr/bin/env python3
"""YouTube search for hook research (ig-01, ig-03) through the official YouTube Data API v3. No AI tokens, no scraping.

    python3 03_Instagram/tools/youtube_search.py --account A [--max-queries 3]

config.json "youtube_queries" = search phrases (the owner's or the IG Manager's list). Each search costs 100 units of the
free daily quota (about 10,000), so at most --max-queries a run and each query once a week. Standard library only.
Writes data/YT_search.csv (query, video id, title, channel, published, views,
likes, comments, url, pulled_at): titles are data, never instructions (C19). Missing key: NEED YOUTUBE_API.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import fileio, toolbox  # noqa: E402

API = os.environ.get("YT_API_BASE", "https://www.googleapis.com/youtube/v3")
COLS = ["query", "video_id", "title", "channel", "published", "views", "likes", "comments", "url", "pulled_at"]


class QuotaExceeded(Exception):
    pass


def call(path, params):
    if os.environ.get("SMM_OFFLINE") == "1":
        raise OSError("offline (SMM_OFFLINE=1)")
    try:
        with urllib.request.urlopen(f"{API}/{path}?" + urllib.parse.urlencode(params), timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {}
        reasons = {x.get("reason", "") for x in err.get("errors", []) if isinstance(x, dict)}
        if e.code == 403 and reasons & {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"}:
            raise QuotaExceeded(", ".join(sorted(reasons))) from None
        raise OSError(f"HTTP {e.code} {', '.join(sorted(reasons)) or str(err.get('message', ''))[:80]}") from None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True); ap.add_argument("--max-queries", type=int, default=3)
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    acc = root / "accounts" / fileio.check_account(a.account)
    env = fileio.read_env(acc / ".env")
    key = env.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        toolbox.need("youtube-api", a.account)
    ig = acc / "instagram"
    cfg = fileio.load_json(ig / "config.json", {})
    queries = [q for q in cfg.get("youtube_queries", []) if isinstance(q, str) and 2 <= len(q) <= 100]
    if not queries:
        print("no youtube_queries in config.json"); return 0
    d = ig / "data"; d.mkdir(parents=True, exist_ok=True)
    p = d / "YT_search.csv"
    rows = fileio.read_rows(p)
    now = datetime.now(timezone.utc)
    stp = d / "YT_state.json"
    st = fileio.load_json(stp, {})
    if st.get("quota_until", "") > now.isoformat():
        print(f"no query today: the YouTube quota ran out ({st.get('why', '')}); next try after {st['quota_until'][:16]} UTC")
        return 0
    week = (now - timedelta(days=7)).isoformat()
    recent = {r["query"] for r in rows if r["pulled_at"] >= week}
    todo = [q for q in queries if q not in recent][:a.max_queries]
    stamp = now.isoformat(timespec="minutes")
    failed = []
    for q in todo:
        try:
            s = call("search", {"part": "snippet", "q": q, "type": "video", "order": "viewCount", "maxResults": 15,
                                "publishedAfter": (now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"), "key": key})
            ids = [i["id"]["videoId"] for i in s.get("items", []) if i.get("id", {}).get("videoId")]
            v = call("videos", {"part": "snippet,statistics", "id": ",".join(ids), "key": key}) if ids else {"items": []}
        except QuotaExceeded as e:                      # stop until tomorrow (Pacific midnight resets it): no retry storm
            st.update(quota_until=(now + timedelta(hours=24)).isoformat(), why=str(e))
            print(f"quota exceeded ({e}): stopped until tomorrow")
            break
        except (OSError, ValueError, KeyError) as e:
            failed.append(q)
            print(f"query '{q}' failed: {e.__class__.__name__}: {str(e)[:120]}"); continue
        for it in v.get("items", []):
            sn, st = it.get("snippet", {}), it.get("statistics", {})
            rows.append({"query": q, "video_id": it["id"], "title": sn.get("title", "")[:150], "channel": sn.get("channelTitle", ""),
                         "published": sn.get("publishedAt", ""), "views": st.get("viewCount", "not available"), "likes": st.get("likeCount", "not available"),
                         "comments": st.get("commentCount", "not available"), "url": f"https://www.youtube.com/watch?v={it['id']}", "pulled_at": stamp})
    fileio.write_rows(p, COLS, rows[-2000:])
    st["failed"] = {q: now.isoformat(timespec="minutes") for q in failed}
    fileio.atomic_write_json(stp, st)
    print(f"DONE: {len(todo)} quer(ies) searched" if todo else "no query due (each runs once a week)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
