#!/usr/bin/env python3
"""YouTube numbers collector (skill yt-11-metrics-collector). Python only, official APIs only (C-21), 0 tokens.

    python3 04_YouTube/tools/yt_collect.py --account A --due [--now ISO]

With the owner's OAuth (tools/yt_oauth.py): channel stats, the uploads list (data/YT_videos.csv), per-video
snapshots D1/D7/D28/D90 (YouTube Analytics API: views, engagedViews, estimatedMinutesWatched, averageViewDuration,
averageViewPercentage, likes, comments, shares, subscribersGained, videoThumbnailImpressions and their click rate where
the API gives them), the retention curve of each long video (audienceRetention: elapsedVideoTimeRatio,
audienceWatchRatio, relativeRetentionPerformance), traffic sources and devices for the last 28 days, and new
comments of the 10 newest videos (community/yt_comments_new.csv, for the reply drafts yt-30).
With YOUTUBE_API_KEY (public data, optional): the competitor channels of the profile (competitors.youtube, channel ids
UC...) -> data/YT_competitors.csv with an outlier index (views / the channel's median of its last 15 uploads).
Writes hive/facts.json for the runner's quiet NEEDS. Quota: about 5-20 units a run (rules/PLATFORM_FACTS.md YF-02).
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path

import _common

VID_FIELDS = ["video_id", "title", "kind", "published_at", "duration_s", "privacy"]
MET_FIELDS = ["video_id", "snapshot", "age_days", "views", "engaged_views", "impressions", "ctr_pct", "avg_view_s", "avg_view_pct",
              "likes", "comments", "shares", "subs_gained", "watch_min", "pulled_at"]
SNAPS = [("D1", 1), ("D7", 7), ("D28", 28), ("D90", 90)]
METRICS = "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained"
CTR_METRICS = "videoThumbnailImpressions,videoThumbnailImpressionsClickRate"


def iso_dur(s: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def kind_of(v: dict) -> str:
    dur = iso_dur((v.get("contentDetails") or {}).get("duration", ""))
    return "short" if 0 < dur <= 180 and "#shorts" in ((v.get("snippet") or {}).get("description", "") + (v.get("snippet") or {}).get("title", "")).lower() \
        or 0 < dur <= 60 else "long"


def write_csv(p: Path, fields: list[str], rows: list[dict]) -> None:
    import csv
    import io
    from smm_core import fileio
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    p.parent.mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_text(p, buf.getvalue())


def report_rows(rep: dict) -> list[dict]:
    head = [h["name"] for h in rep.get("columnHeaders", [])]
    return [dict(zip(head, r, strict=False)) for r in rep.get("rows", []) or []]


def collect(ig: Path, env: dict, prof: dict, now: datetime, client=None, public_get=None) -> dict:
    from smm_core import fileio
    from yt import api
    data = ig / "data"
    out = {"notes": []}
    cl = client or api.Client(env, ig, now)
    ch = cl.channel()
    stats = ch.get("statistics") or {}
    uploads_pl = ((ch.get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads", "")
    items = cl.uploads(uploads_pl) if uploads_pl else []
    ids = [((i.get("contentDetails") or {}).get("videoId") or "") for i in items]
    vids = cl.videos([i for i in ids if i])
    vrows = [{"video_id": v["id"], "title": (v.get("snippet") or {}).get("title", ""), "kind": kind_of(v),
              "published_at": (v.get("snippet") or {}).get("publishedAt", ""), "duration_s": iso_dur((v.get("contentDetails") or {}).get("duration", "")),
              "privacy": (v.get("status") or {}).get("privacyStatus", "")} for v in vids]
    write_csv(data / "YT_videos.csv", VID_FIELDS, vrows)
    old = fileio.read_rows(data / "YT_metrics.csv")
    have = {(r["video_id"], r["snapshot"]) for r in old}
    new = []
    for v in vrows:
        try:
            pub = datetime.fromisoformat(v["published_at"].replace("Z", "+00:00"))
        except ValueError:
            continue
        age = (now - pub).days
        for snap, d in SNAPS:
            if age < d or (v["video_id"], snap) in have or age > d + 14:
                continue
            start, end = pub.date().isoformat(), (pub + timedelta(days=d)).date().isoformat()
            m = (report_rows(cl.analytics(start, end, METRICS, filters=f"video=={v['video_id']}")) or [{}])[0]
            try:
                c = (report_rows(cl.analytics(start, end, CTR_METRICS, filters=f"video=={v['video_id']}")) or [{}])[0]
            except api.ApiError:
                c = {}
            new.append({"video_id": v["video_id"], "snapshot": snap, "age_days": age, "views": m.get("views", ""),
                        "engaged_views": m.get("engagedViews", ""), "impressions": c.get("videoThumbnailImpressions", "not available"),
                        "ctr_pct": c.get("videoThumbnailImpressionsClickRate", "not available"),
                        "avg_view_s": m.get("averageViewDuration", ""), "avg_view_pct": m.get("averageViewPercentage", ""),
                        "likes": m.get("likes", ""), "comments": m.get("comments", ""), "shares": m.get("shares", ""),
                        "subs_gained": m.get("subscribersGained", ""), "watch_min": m.get("estimatedMinutesWatched", ""),
                        "pulled_at": now.isoformat(timespec="minutes")})
    write_csv(data / "YT_metrics.csv", MET_FIELDS, old + new)
    ret = []
    for v in [v for v in vrows if v["kind"] == "long"][:8]:
        try:
            rep = cl.analytics(v["published_at"][:10], now.date().isoformat(), "audienceWatchRatio,relativeRetentionPerformance",
                               dimensions="elapsedVideoTimeRatio", filters=f"video=={v['video_id']};audienceType==ORGANIC")
        except api.ApiError as e:
            out["notes"].append(f"retention {v['video_id']}: {e}")
            continue
        ret += [{"video_id": v["video_id"], "elapsed_ratio": r.get("elapsedVideoTimeRatio"), "watch_ratio": r.get("audienceWatchRatio"),
                 "relative": r.get("relativeRetentionPerformance")} for r in report_rows(rep)]
    if ret:
        write_csv(data / "YT_retention.csv", ["video_id", "elapsed_ratio", "watch_ratio", "relative"], ret)
    per = f"{(now - timedelta(days=28)).date().isoformat()}..{now.date().isoformat()}"
    for dim, fname, key in (("insightTrafficSourceType", "YT_traffic.csv", "source"), ("deviceType", "YT_devices.csv", "device")):
        try:
            rep = cl.analytics((now - timedelta(days=28)).date().isoformat(), now.date().isoformat(), "views,estimatedMinutesWatched", dimensions=dim)
            rows = [r for r in fileio.read_rows(data / fname) if r.get("period") != per]
            rows += [{"period": per, key: r.get(dim), "views": r.get("views"), "watch_min": r.get("estimatedMinutesWatched")} for r in report_rows(rep)]
            write_csv(data / fname, ["period", key, "views", "watch_min"], rows)
        except api.ApiError as e:
            out["notes"].append(f"{dim}: {e}")
    chrows = [r for r in fileio.read_rows(data / "YT_channel.csv") if r.get("date") != now.date().isoformat()]
    chrows.append({"date": now.date().isoformat(), "subscribers": stats.get("subscriberCount", ""), "views": stats.get("viewCount", ""),
                   "watch_hours": ""})
    write_csv(data / "YT_channel.csv", ["date", "subscribers", "views", "watch_hours"], chrows)
    seen = {r.get("comment_id") for r in fileio.read_rows(ig / "community" / "yt_comments_new.csv")}
    com = fileio.read_rows(ig / "community" / "yt_comments_new.csv")
    for v in vrows[:10]:
        try:
            r = cl.call("commentThreads.list", "GET", "/commentThreads", {"part": "snippet", "videoId": v["video_id"], "maxResults": 20,
                                                                          "order": "time", "textFormat": "plainText"})
        except api.ApiError as e:
            out["notes"].append(f"comments {v['video_id']}: {e}")
            break
        for it in r.get("items", []):
            top = ((it.get("snippet") or {}).get("topLevelComment") or {})
            sn = top.get("snippet") or {}
            if top.get("id") in seen or sn.get("authorChannelId", {}).get("value") == ch.get("id"):
                continue
            com.append({"comment_id": top.get("id"), "video_id": v["video_id"], "author": sn.get("authorDisplayName", ""),
                        "text": (sn.get("textDisplay") or "")[:1000], "published_at": sn.get("publishedAt", ""), "status": "new"})
    write_csv(ig / "community" / "yt_comments_new.csv", ["comment_id", "video_id", "author", "text", "published_at", "status"], com)
    comp = competitors(prof, env, now, public_get)
    if comp is not None:
        write_csv(data / "YT_competitors.csv", ["channel", "video_id", "title", "published_at", "views", "outlier"], comp)
    week = now - timedelta(days=7)

    def recent(k):
        return sum(1 for v in vrows if v["kind"] == k and v["published_at"] and datetime.fromisoformat(v["published_at"].replace("Z", "+00:00")) >= week)
    facts = {"followers": int(stats.get("subscriberCount") or 0), "long_7d": recent("long"), "shorts_7d": recent("short"),
             "posts_7d": recent("long") + recent("short"), "episodes_due": sum(1 for r in new if r["snapshot"] in ("D7", "D28", "D90")),
             "new_comments": sum(1 for c in com if c.get("status") == "new"), "_updated": now.isoformat(timespec="minutes")}
    (ig / "hive").mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_json(ig / "hive" / "facts.json", facts)
    out.update(videos=len(vrows), snapshots=len(new), retention_points=len(ret), facts=facts)
    return out


def competitors(prof: dict, env: dict, now: datetime, public_get=None):
    from smm_core import profile
    from yt import api
    chans = [c for c in (profile.get(prof, "competitors.youtube") or []) if re.match(r"^UC[\w-]{20,}$", str(c))]
    key = env.get("YOUTUBE_API_KEY", "")
    if not chans or not key:
        return None
    get = public_get or (lambda path, q: json.loads(api._urlopen(f"{api.API}{path}?" + urllib.parse.urlencode({**q, "key": key})).read()))
    rows = []
    for c in chans[:10]:
        items = get("/playlistItems", {"part": "contentDetails", "playlistId": "UU" + c[2:], "maxResults": 15}).get("items", [])
        ids = [i["contentDetails"]["videoId"] for i in items]
        vs = get("/videos", {"part": "snippet,statistics", "id": ",".join(ids)}).get("items", []) if ids else []
        views = [int((v.get("statistics") or {}).get("viewCount") or 0) for v in vs]
        med = statistics.median(views) if views else 0
        for v, n in zip(vs, views, strict=True):
            rows.append({"channel": (v.get("snippet") or {}).get("channelTitle", c), "video_id": v["id"], "title": (v.get("snippet") or {}).get("title", ""),
                         "published_at": (v.get("snippet") or {}).get("publishedAt", ""), "views": n, "outlier": round(n / med, 2) if med else ""})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    from smm_core import clockgate
    if clockgate.refused(a.now, "yt_collect --now", a.account):   # round 8/9: first, real clock outside fake/test mode
        return 2
    from smm_core import fileio, profile
    from yt import api
    acc = _common.root() / "accounts" / fileio.check_account(a.account)
    prof = profile.activate(acc)
    env = fileio.read_env(acc / ".env")
    if not api.Client.ready(env):
        print("NEED YT_OAUTH: the owner signs in once: python3 04_YouTube/tools/yt_oauth.py --account " + a.account)
        return 3
    now = fileio.parse_time(a.now) if a.now else fileio.utcnow()
    try:
        res = collect(acc / "youtube", env, prof, now)
    except api.QuotaRefused as e:
        print(f"NEED QUOTA: {e}")
        return 3
    except api.ApiError as e:
        print(("network: " if e.reason == "network" else "") + str(e))
        return 1
    print(json.dumps({k: v for k, v in res.items() if k != "notes"}) + (f"; notes: {'; '.join(res['notes'][:3])}" if res["notes"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
