#!/usr/bin/env python3
"""Hashtag search through Meta's official API (ig_hashtag_search -> top_media / recent_media). No AI tokens, no scraping.

    python3 03_Instagram/tools/hashtag_search.py --account A [--max 10]

Which hashtags: config.json "hashtags" (the owner's fixed list) plus research/hashtag_requests.txt (one per line, written
by the researcher; only plain words/digits/_ are accepted, everything else is ignored as data, C19).
Budget: Meta allows 30 unique hashtags per rolling 7 days per account. data/hashtag_budget.json remembers every hashtag
searched and when; a tag already searched in the window is free, a new one is taken only while fewer than --limit (28,
2 kept spare) were used. Refused or over-budget tags are listed, never forced.
budget "access": ok | refused is the proof setup_tools shows for App Review.
Writes data/IG_hashtags.csv (tag, kind top|recent, media id, permalink, time, likes, comments, caption start) and
data/IG_hashtag_summary.csv (tag, active = any recent media in the last 24 h, top/recent counts, pulled_at).
Needs the Meta token (NEED META_GRAPH) and App Review "Instagram Public Content Access" (NEED META_APP_REVIEW).
Facebook Login host only (graph.facebook.com). Reads stay within Meta's terms: no stories, no personal data stored.
"""
import argparse, csv, datetime as dt, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "src"))
import ig_collect  # noqa: E402
from smm import toolbox  # noqa: E402

TAG = re.compile(r"^[a-z0-9_]{2,60}$")
FIELDS = "id,media_type,comments_count,like_count,permalink,timestamp,caption"
COLS = ["tag", "kind", "media_id", "permalink", "timestamp", "media_type", "likes", "comments", "caption", "pulled_at"]
SUM_COLS = ["tag", "hashtag_id", "active_24h", "top_count", "recent_count", "recent_24h", "pulled_at"]
PERM = ("permission", "not authorized", "requires", "(#10)", "(#200)", "app review")


def wanted(ig, cfg):
    tags = list(cfg.get("hashtags", []))
    req = ig / "research" / "hashtag_requests.txt"
    if req.exists():
        tags += req.read_text(encoding="utf-8", errors="ignore").splitlines()
    out = []
    for t in tags:
        t = t.strip().lstrip("#").lower()
        if TAG.match(t) and t not in out:
            out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True); ap.add_argument("--max", type=int, default=10); ap.add_argument("--limit", type=int, default=28)
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or HERE.parents[1])
    ig = root / "accounts" / a.account / "instagram"
    envp = root / "accounts" / a.account / ".env"
    if not envp.exists() or not ig_collect_env_ok(envp):
        toolbox.need("meta-graph", a.account)
    os.chdir(root)
    env = ig_collect.load_env(a.account)
    if "instagram.com" in env.get("IG_GRAPH_HOST", ""):
        print("NEED META_APP_REVIEW: hashtag search works only with 'Instagram API with Facebook Login' (IG_GRAPH_HOST=graph.facebook.com)")
        return 3
    cfg = json.loads((ig / "config.json").read_text(encoding="utf-8")) if (ig / "config.json").exists() else {}
    tags = wanted(ig, cfg)
    if not tags:
        print("no hashtags requested (config.json 'hashtags' or research/hashtag_requests.txt)")
        return 0
    d = ig / "data"; d.mkdir(parents=True, exist_ok=True)
    bp = d / "hashtag_budget.json"
    budget = json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else {"searched": {}, "ids": {}}
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    cut = (now - dt.timedelta(days=7)).isoformat()
    window = {t: at for t, at in budget["searched"].items() if at >= cut}
    rows = {(r["tag"], r["kind"], r["media_id"]): r for r in (csv.DictReader((d / "IG_hashtags.csv").open(encoding="utf-8")) if (d / "IG_hashtags.csv").exists() else [])}
    summ = {r["tag"]: r for r in (csv.DictReader((d / "IG_hashtag_summary.csv").open(encoding="utf-8")) if (d / "IG_hashtag_summary.csv").exists() else [])}
    pulled, skipped = 0, []

    def save_budget():                                     # after every search: Meta counts it even if the run stops later
        budget["searched"] = window
        bp.write_text(json.dumps(budget, indent=1), encoding="utf-8")
    stamp = now.isoformat(timespec="minutes") + "Z"
    for t in tags:
        if pulled >= a.max:
            skipped.append(f"{t} (max {a.max} a run)"); continue
        if t in summ and summ[t]["pulled_at"][:10] == stamp[:10]:
            continue                                               # once a day per tag is enough
        if t not in window and len(window) >= a.limit:
            skipped.append(f"{t} (7-day budget {len(window)}/30 used)"); continue
        hid = budget["ids"].get(t)
        if not hid:
            r = ig_collect.get(env, "ig_hashtag_search", {"user_id": env["IG_USER_ID"], "q": t})
            if "error" in r:
                if any(p in r["error"].lower() for p in PERM):
                    budget["access"] = "refused"; save_budget()
                    print(f"NEED META_APP_REVIEW: Meta refused hashtag search ({r['error'][:120]}). Fix: cd 03_Instagram && python3 -m smm.setup_tools --account {a.account}")
                    return 3
                skipped.append(f"{t} ({r['error'][:80]})"); continue
            if not r.get("data"):
                skipped.append(f"{t} (no such hashtag)"); window[t] = now.isoformat(); budget["access"] = "ok"; save_budget(); continue
            hid = r["data"][0]["id"]; budget["ids"][t] = hid; budget["access"] = "ok"
        window[t] = now.isoformat()
        save_budget()
        counts = {}
        for kind in ("top", "recent"):
            r = ig_collect.get(env, f"{hid}/{kind}_media", {"user_id": env["IG_USER_ID"], "fields": FIELDS, "limit": 50})
            data = [] if "error" in r else r.get("data", [])
            if "error" in r:
                skipped.append(f"{t} {kind} ({r['error'][:80]})")
            counts[kind] = data
            for m in data:
                rows[(t, kind, m["id"])] = {"tag": t, "kind": kind, "media_id": m["id"], "permalink": m.get("permalink", ""), "timestamp": m.get("timestamp", ""),
                                            "media_type": m.get("media_type", ""), "likes": m.get("like_count", "not available"),
                                            "comments": m.get("comments_count", "not available"), "caption": " ".join((m.get("caption") or "").split())[:120], "pulled_at": stamp}
        day = (now - dt.timedelta(hours=24)).isoformat()
        r24 = sum(1 for m in counts["recent"] if ig_collect.ts(m.get("timestamp", "1970-01-01T00:00:00")).isoformat() >= day)
        summ[t] = {"tag": t, "hashtag_id": hid, "active_24h": "yes" if r24 else "no", "top_count": len(counts["top"]),
                   "recent_count": len(counts["recent"]), "recent_24h": r24, "pulled_at": stamp}
        pulled += 1
    save_budget()
    for path, cols, data in ((d / "IG_hashtags.csv", COLS, sorted(rows.values(), key=lambda r: (r["tag"], r["kind"], r["timestamp"]))),
                             (d / "IG_hashtag_summary.csv", SUM_COLS, sorted(summ.values(), key=lambda r: r["tag"]))):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(data)
    print(f"DONE: {pulled} hashtag(s) pulled; 7-day budget {len(window)}/30" + (f"; skipped: {'; '.join(skipped[:5])}" if skipped else ""))
    return 0


def ig_collect_env_ok(p):
    vals = dict(l.split("=", 1) for l in p.read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
    return bool(vals.get("IG_ACCESS_TOKEN", "").strip() and vals.get("IG_USER_ID", "").strip())


if __name__ == "__main__":
    sys.exit(main())
