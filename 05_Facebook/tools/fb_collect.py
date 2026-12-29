#!/usr/bin/env python3
"""The Facebook numbers collector (job collect-facts, skill fb-27-metrics-collector). Official Graph API Insights only,
0 tokens, never a scraper (FC-04).

    python3 05_Facebook/tools/fb_collect.py --account A [--due] [--days 30]

Writes (accounts/A/facebook/, Python only; agents read them):
  data/FB_page.csv          date, follows, views, unique_views, engagements  (page_follows, page_media_view,
                            page_total_media_view_unique, page_post_engagements; period day; FF-14)
  data/FB_posts.csv         post_id, created_time, kind, length_s, permalink, snapshot (D1|D7|D28), views, unique_views,
                            engagements, video_view_time_s, comments, shares, reactions, pulled_at (post_media_view,
                            post_total_media_view_unique, post_video_view_time in ms, stored as seconds; impressions are not used: v25+)
  data/FB_page_status.json  name, category, followers_count, has_about, has_link, links_this_month, link_allowance
  hive/facts.json           followers, posts_7d, views_per_post_7d, spikes_s24 (a post at 3x the 7-day views per post)
A metric the API refuses is written empty ('not available' in the reports), never 0. A rate limit stops the run and keeps
what was read. --due: skip when the last run is under 5 hours old.
"""
from __future__ import annotations

import argparse
import sys
from datetime import timedelta, timezone
from pathlib import Path

import _common

PAGE_METRICS = {"page_follows": "follows", "page_media_view": "views", "page_total_media_view_unique": "unique_views",
                "page_post_engagements": "engagements"}
def _ms_to_s(v):
    """post_video_view_time is in milliseconds (Meta's Insights reference); we store seconds (VERIFY_FB L2)."""
    try:
        return round(float(v) / 1000, 1) if v not in ("", None) else ""
    except (TypeError, ValueError):
        return ""


POST_METRICS = {"post_media_view": "views", "post_total_media_view_unique": "unique_views", "post_video_view_time": "video_view_time_s"}
PAGE_FIELDS = ["date", "follows", "views", "unique_views", "engagements"]
POST_FIELDS = ["post_id", "created_time", "kind", "length_s", "permalink", "snapshot", "views", "unique_views", "engagements",
               "video_view_time_s", "comments", "shares", "reactions", "pulled_at"]
SNAPS = (("D28", 28), ("D7", 7), ("D1", 1))


def insights(env, obj: str, metrics: dict, period: str | None = "day") -> tuple[dict, list[str], bool]:
    """{our name: value}, notes, rate_limited. All metrics in one call; on an error, one call per metric."""
    from fb import api
    params = {"metric": ",".join(metrics), **({"period": period} if period else {})}
    r = api.get(env, f"{obj}/insights", params)
    out, notes = {}, []
    if "error" in r:
        if r.get("rate_limited"):
            return out, [f"rate limit: {r['error'][:100]}"], True
        for m in metrics:
            one = api.get(env, f"{obj}/insights", {"metric": m, **({"period": period} if period else {})})
            if "error" in one:
                notes.append(f"{m} not available: {one['error'][:80]}")
                if one.get("rate_limited"):
                    return out, notes, True
                continue
            out.update(_values(one, metrics))
        return out, notes, False
    out.update(_values(r, metrics))
    return out, notes, False


def _values(r: dict, metrics: dict) -> dict:
    out = {}
    for d in r.get("data", []):
        vals = d.get("values") or []
        v = vals[-1].get("value") if vals else d.get("value")
        if isinstance(v, dict):
            v = sum(x for x in v.values() if isinstance(x, (int, float)))
        if d.get("name") in metrics and v is not None:
            out[metrics[d["name"]]] = v
    return out


def our_posts(fb: Path) -> dict[str, dict]:
    """Facebook object id -> {kind, path} for the posts we sent (API log object ids; Postiz release links)."""
    import re
    from smm_core import checker, fileio
    out = {}
    for r in fileio.read_rows(fb / "board" / "fb_api_log.csv"):
        if r.get("status") == "sent" and r.get("object_id"):
            out[r["object_id"]] = {"kind": r.get("kind", ""), "path": r.get("path", "")}
    for r in fileio.read_rows(fb / "board" / "published.csv"):
        m = re.search(r"(\d{6,25})/?(?:\?|$)", r.get("note", "") or "")
        if r.get("mode") == "published" and m and (fb / r.get("path", "")).is_file():
            kind = checker.field((fb / r["path"]).read_text(encoding="utf-8", errors="ignore"), "Kind").lower()
            out.setdefault(m.group(1), {"kind": kind, "path": r["path"]})
    return out


def _kind(p: dict) -> str:
    att = ((p.get("attachments") or {}).get("data") or [{}])[0]
    t = (att.get("media_type") or att.get("type") or "").lower()
    if "video" in t or "reel" in t:
        return "reel" if "reel" in (p.get("permalink_url") or "") else "video"
    if t == "album":
        return "album"
    if "photo" in t:
        return "photo"
    return "text"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args(argv)
    from smm_core import fileio, profile
    from fb import api, post_check
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    fb = root / "accounts" / acc / "facebook"
    env = api.load_env(root, acc)
    if not api.ready(env):
        print("NEED FB_TOKEN: FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in .env (INSTALL_GUIDE, Facebook)")
        return 3
    now = fileio.utcnow().astimezone(timezone.utc)
    facts_p = fb / "hive" / "facts.json"
    facts = fileio.load_json(facts_p, {}) or {}
    last = fileio.parse_time(str(facts.get("_updated", "")).split(" ")[0])
    if a.due and last and now - last < timedelta(hours=5):
        print("SKIP: collected under 5 hours ago")
        return 0
    page = env[api.PAGE_KEY]
    notes = []
    st = api.get(env, page, {"fields": "id,name,category,about,link,followers_count,fan_count"})
    if "error" in st:
        if api.token_dead(st["error"]):
            print(f"BLOCKED token_expired: {st['error'][:150]}")
            return 1
        notes.append(f"Page fields not read: {st['error'][:100]}")
        st = {}
    status = {"name": st.get("name", ""), "category": st.get("category", ""), "followers_count": st.get("followers_count", st.get("fan_count", "")),
              "has_about": bool(st.get("about")), "has_link": bool(st.get("link")), "links_this_month": len(post_check.links_used(fb)),
              "link_allowance": post_check.links_per_month(), "checked_at": now.isoformat(timespec="seconds")}
    (fb / "data").mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_json(fb / "data" / "FB_page_status.json", status)
    vals, n, rate = insights(env, page, PAGE_METRICS)
    notes += n
    day = now.astimezone(profile.TZ).date().isoformat()
    prow = [r for r in fileio.read_rows(fb / "data" / "FB_page.csv") if r.get("date") != day]
    prow.append({"date": day, **{k: vals.get(k, "") for k in PAGE_FIELDS[1:]}})
    fileio.write_rows(fb / "data" / "FB_page.csv", PAGE_FIELDS, prow[-400:])
    known = {(r["post_id"], r["snapshot"]): r for r in fileio.read_rows(fb / "data" / "FB_posts.csv")}
    ours = our_posts(fb)
    since = now - timedelta(days=a.days)
    new = 0
    if not rate:
        for pg in api.pages(env, f"{page}/published_posts", {"fields": "id,created_time,permalink_url,attachments{media_type,type}", "limit": 50}, 6):
            if "error" in pg:
                notes.append(f"posts not read: {pg['error'][:100]}")
                break
            stop = False
            for p in pg.get("data", []):
                ct = fileio.parse_time(p.get("created_time", ""))
                if not ct or ct < since:
                    stop = True
                    break
                age = (now - ct).days
                snap = next((s for s, d in SNAPS if age >= d), None)
                if snap is None or (p["id"], snap) in known:
                    continue
                pv, n2, rate = insights(env, p["id"], POST_METRICS, period=None)
                notes += n2[:2]
                if rate:
                    stop = True
                    break
                eng = api.get(env, p["id"], {"fields": "shares,comments.summary(true).limit(0),reactions.summary(true).limit(0)"})
                tail = p["id"].split("_")[-1]
                mine = ours.get(p["id"]) or ours.get(tail) or {}
                kind = mine.get("kind") or _kind(p)
                length = ""
                if mine.get("path") and kind in ("reel", "video"):
                    length = _length(fb, mine["path"])
                c = ((eng.get("comments") or {}).get("summary") or {}).get("total_count", "")
                rc = ((eng.get("reactions") or {}).get("summary") or {}).get("total_count", "")
                sh = (eng.get("shares") or {}).get("count", "")
                known[(p["id"], snap)] = {"post_id": p["id"], "created_time": p.get("created_time", ""), "kind": kind, "length_s": length,
                                          "permalink": p.get("permalink_url", ""), "snapshot": snap, **{k: pv.get(k, "") for k in POST_METRICS.values()},
                                          "video_view_time_s": _ms_to_s(pv.get("video_view_time_s", "")),
                                          "engagements": (c or 0) + (rc or 0) + (sh or 0) if any(x != "" for x in (c, rc, sh)) else "",
                                          "comments": c, "shares": sh, "reactions": rc, "pulled_at": now.isoformat(timespec="seconds")}
                new += 1
            if stop:
                break
    rows = sorted(known.values(), key=lambda r: (r.get("created_time", ""), r.get("snapshot", "")))
    fileio.write_rows(fb / "data" / "FB_posts.csv", POST_FIELDS, rows[-5000:])
    week = [r for r in rows if (fileio.parse_time(r.get("created_time", "")) or since) > now - timedelta(days=7)]
    views = {}
    for r in week:
        try:
            views[r["post_id"]] = float(r.get("views") or 0)
        except ValueError:
            continue
    vpp = round(sum(views.values()) / len(views), 1) if views else 0
    facts.update(followers=status["followers_count"] or facts.get("followers", 0), posts_7d=len(views), views_per_post_7d=vpp,
                 spikes_s24=sum(1 for v in views.values() if vpp and v >= 3 * vpp and len(views) >= 3), _updated=now.isoformat(timespec="seconds"))
    (fb / "hive").mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_json(facts_p, facts)
    for n in notes[:6]:
        print("NOTE", n)
    print(f"DONE: Page status, page insights {day}, {new} post snapshot(s)")
    return 0


def _length(fb: Path, rel: str) -> str:
    from smm_core import approval, checker
    from fb import media_spec
    try:
        text = (fb / rel).read_text(encoding="utf-8", errors="ignore")
        name = checker.field(text, "Media").split(",")[0].strip()
        f, _ = approval.media_file(approval._cfg(fb).get("edited_inbox", ""), name, fb)
        info = media_spec.probe(f) if f else {}
        return str(int(info["duration"])) if info.get("duration") else ""
    except (OSError, KeyError, ValueError):
        return ""



if __name__ == "__main__":
    sys.exit(main())
