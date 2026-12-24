#!/usr/bin/env python3
"""IG-09 Metrics Collector v2 — pure Python, read-only, no AI (owner clause C-67, analytics blueprint §5).

  python3 ig_collect.py --account A --due          what the router runs every tick: due post snapshots, live stories,
                                                   account daily (once a day), competitors (weekly), facts, data gaps
  python3 ig_collect.py --account A --facts        facts only (followers, posts, stories, comments)
  python3 ig_collect.py --account A --competitor <username>   one competitor now (JSON, for a person to look at)
  python3 ig_collect.py --account A --publish-limit

Writes (accounts/<A>/instagram/data/):
  IG_metrics.csv          one row per post per snapshot (S1, S24, S72, S7, S28), real age, 'late' note when read late
  IG_stories.csv          latest numbers of every story we saw while it was live
  IG_account_daily.csv    followers, reach, profile views per day
  IG_competitors.csv      competitors' public posts (Business Discovery), latest pull per post — shared by IG-06/15/16
  IG_audience.csv         follower_demographics + engaged_audience_demographics (monthly, 100+ followers, top 45 rows)
  IG_online_followers.csv followers online per hour (UTC hour, latest read; "try, gap if refused")
  IG_profile.json         profile fields for the auditor (username, name, biography, website, counts)
  IG_media_urls.json      own media_url / thumbnail_url of the last 35 days (URLs expire; media_frames.py reads it)
  IG_data_gaps.csv        every number we could not read, with the reason in plain words (§5.1)
  gap_alerts.json         repeated gaps / corrupt files for the router to alert once (E-16, E-20)
Reads IG_USER_ID, IG_ACCESS_TOKEN, IG_GRAPH_HOST, IG_API_VERSION from accounts/<A>/.env. Never prints the token (C3).
Missing numbers stay "not available" with a reason; nothing is guessed (skill section 11).
"""
import argparse, csv, datetime as dt, json, os, shutil, statistics, sys, urllib.parse, urllib.request, urllib.error
from pathlib import Path

NA = "not available"
SNAPS = [("S1", 0.5, 3), ("S24", 20, 30), ("S72", 60, 90), ("S7", 150, 200), ("S28", 600, 800)]
METRICS = {   # per media kind; a metric Instagram refuses is remembered as unsupported for that kind (E-18)
    "reel": ["reach", "views", "likes", "comments", "shares", "saved", "reposts", "profile_visits", "follows",
             "ig_reels_avg_watch_time", "reels_skip_rate", "crossposted_views", "facebook_views"],
    "post": ["reach", "views", "likes", "comments", "shares", "saved", "profile_visits", "follows"],
    "carousel": ["reach", "views", "likes", "comments", "shares", "saved", "profile_visits", "follows"],
    "video": ["reach", "views", "likes", "comments", "shares", "saved", "profile_visits", "follows"],
}
STORY_METRICS = ["reach", "views", "replies", "shares", "follows", "profile_visits", "total_interactions"]
COLS = ["post_id", "permalink", "published_at", "format", "snapshot", "age_hours", "reach", "views",
        "likes", "comments", "shares", "saves", "reposts", "profile_visits", "follows", "avg_watch_s",
        "skip_rate", "crossposted_views", "facebook_views", "boosted", "source", "note"]
STORY_COLS = ["story_id", "permalink", "posted_at", "expires_at", "last_read_at", "hours_before_end", "reach", "views",
              "replies", "shares", "follows", "profile_visits", "total_interactions", "exits", "taps_forward", "taps_back", "swipe_forward"]
ACCOUNT_COLS = ["date", "followers", "reach", "profile_views", "accounts_engaged", "note"]
COMP_COLS = ["account", "followers", "post_id", "permalink", "published_at", "format", "likes", "comments", "views", "caption", "pulled_at"]
GAP_COLS = ["time", "kind", "item", "reason"]


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def load_env(account):
    path = os.path.join("accounts", account, ".env")
    env = {}
    if not os.path.exists(path):
        sys.exit(f"BLOCKED: {path} not found. Copy 03_Instagram/accounts/_template/.env.example and let the owner fill it.")
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"')
    for k in ["IG_USER_ID", "IG_ACCESS_TOKEN"]:
        if not env.get(k):
            sys.exit(f"BLOCKED: {k} is empty in {path}")
    env.setdefault("IG_GRAPH_HOST", "graph.facebook.com")
    env.setdefault("IG_API_VERSION", "v26.0")
    return env


def get(env, path, params):
    params = dict(params, access_token=env["IG_ACCESS_TOKEN"])
    scheme = os.environ.get("IG_GRAPH_SCHEME", "https")            # tests point this at a local fake server
    url = f"{scheme}://{env['IG_GRAPH_HOST']}/{env['IG_API_VERSION']}/{path}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        return {"error": f"HTTP {e.code} {msg}".replace(env["IG_ACCESS_TOKEN"], "***").strip()}
    except Exception as e:
        return {"error": f"network: {e.__class__.__name__}"}


def ts(s):
    s = (s or "").rstrip("Z")
    for f, n in (("%Y-%m-%dT%H:%M:%S", 19), ("%Y-%m-%dT%H:%M", 16)):
        try: return dt.datetime.strptime(s[:n], f)
        except ValueError: pass
    raise ValueError(f"bad time {s!r}")


def kind_of(m):
    if m.get("media_product_type") == "REELS": return "reel"
    if m.get("media_product_type") == "STORY": return "story"
    return {"CAROUSEL_ALBUM": "carousel", "IMAGE": "post", "VIDEO": "video"}.get(m.get("media_type"), "post")


fmt = kind_of            # old name (hashtag_lookup and older callers)


def media_list(env, days):
    since = utcnow() - dt.timedelta(days=days)
    out, params = [], {"fields": "id,permalink,timestamp,media_type,media_product_type,media_url,thumbnail_url", "limit": 50}
    page = get(env, f"{env['IG_USER_ID']}/media", params)
    while True:
        if "error" in page:
            raise RuntimeError(page["error"])
        for m in page.get("data", []):
            if ts(m["timestamp"]) < since:
                return out
            out.append(m)
        nxt = page.get("paging", {}).get("cursors", {}).get("after")
        if not nxt or not page.get("paging", {}).get("next"):
            return out
        page = get(env, f"{env['IG_USER_ID']}/media", dict(params, after=nxt))


def value_of(item):
    if "values" in item:
        return item["values"][0].get("value")
    if "total_value" in item:
        tv = item["total_value"]
        if tv.get("breakdowns"):                       # story navigation: {action type: count}
            out = {}
            for b in tv["breakdowns"]:
                for r in b.get("results", []):
                    out[r["dimension_values"][0]] = r["value"]
            return out
        return tv.get("value")
    return None


class Collector:
    def __init__(self, account, env):
        self.acct, self.env = account, env
        self.d = Path("accounts") / account / "instagram" / "data"; self.d.mkdir(parents=True, exist_ok=True)
        self.sp = self.d / "collect_state.json"
        try: self.st = json.loads(self.sp.read_text(encoding="utf-8"))
        except Exception: self.st = {}
        for k, v in (("posts", {}), ("unsupported", {}), ("stories", {}), ("gap_counts", {})): self.st.setdefault(k, v)
        self.now = utcnow(); self.gaps = []; self.calls = 0

    # ---------- helpers ----------
    def call(self, path, params):
        self.calls += 1
        return get(self.env, path, params)

    def gap(self, kind, item, reason):
        self.gaps.append([self.now.isoformat(timespec="minutes") + "Z", kind, item, reason])

    def save(self):
        tmp = self.sp.with_suffix(".tmp"); tmp.write_text(json.dumps(self.st, indent=1), encoding="utf-8"); os.replace(tmp, self.sp)

    def safe_rows(self, path, cols):
        """Read a CSV; a corrupt one goes to _corrupt/ and is rebuilt from the daily backup (E-20)."""
        if not path.exists(): return []
        try:
            with open(path, newline="", encoding="utf-8") as f:
                r = csv.DictReader(f); rows = list(r)
            if not r.fieldnames or cols[0] not in r.fieldnames: raise ValueError(f"column {cols[0]} missing")
            return rows
        except Exception as e:
            bad = self.d / "_corrupt"; bad.mkdir(exist_ok=True)
            shutil.move(str(path), bad / f"{path.stem}_{self.now:%Y%m%d%H%M}{path.suffix}")
            bak = path.with_suffix(".bak.csv")
            self.alert("E-20", f"{path.name} was unreadable ({e.__class__.__name__}); moved to data/_corrupt/ and " +
                       ("restored from the last daily backup." if bak.exists() else "started fresh (no backup yet)."))
            if bak.exists():
                shutil.copy(bak, path); return self.safe_rows(path, cols)
            return []

    def write_rows(self, path, cols, rows):
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
        os.replace(tmp, path)

    def alert(self, code, msg):
        p = self.d / "gap_alerts.json"
        try: a = json.loads(p.read_text(encoding="utf-8"))
        except Exception: a = []
        a.append({"code": code, "msg": msg, "time": self.now.isoformat(timespec="minutes")})
        p.write_text(json.dumps(a[-50:], indent=1), encoding="utf-8")

    def insights(self, mid, kind, metrics, extra=None):
        """All metrics in one call; if Instagram refuses the list, one by one, remembering unsupported ones (E-18)."""
        uns = set(self.st["unsupported"].get(kind, []))
        want = [m for m in metrics if m not in uns]
        out = {m: NA for m in metrics}
        if not want: return out
        r = self.call(f"{mid}/insights", dict({"metric": ",".join(want)}, **(extra or {})))
        if "error" not in r:
            for it in r.get("data", []):
                out[it["name"]] = value_of(it)
            return out
        for m in want:
            r = self.call(f"{mid}/insights", dict({"metric": m}, **(extra or {})))
            if "error" in r:
                msg = r["error"]
                if any(x in msg.lower() for x in ("not supported", "invalid metric", "must be one of", "does not support")):
                    self.st["unsupported"].setdefault(kind, []).append(m)
                    self.gap("metric", f"{kind} {mid}", f"not available: Instagram does not support {m} for {kind}s now ({msg[:120]}); skipped from now on")
                    self.alert("E-18", f"Instagram stopped giving '{m}' for {kind}s ({msg[:100]}). Other numbers continue; the weekly upskill scan will propose a replacement.")
                else:
                    self.gap("metric", f"{kind} {mid}", f"not read: {m} — {msg[:150]}")
                continue
            try: out[m] = value_of(r["data"][0])
            except Exception: self.gap("metric", f"{kind} {mid}", f"not available: empty answer for {m}")
        return out

    # ---------- AW-01 post snapshots ----------
    def posts(self):
        try:
            media = media_list(self.env, 35)
        except RuntimeError as e:
            self.gap("posts", "media list", f"not read: {e}"); return
        mp = self.d / "IG_metrics.csv"
        rows = self.safe_rows(mp, COLS)
        first = not self.st.get("init")                         # first run: history, not "missed" (no gap flood)
        if mp.exists() and "note" not in mp.read_text(encoding="utf-8").split("\n", 1)[0].split(","):
            self.write_rows(mp, COLS + ["pulled_at"], rows)            # v1 file: add the 'note' column once
        new = []
        for m in media:
            k = kind_of(m)
            if k == "story": continue
            age = (self.now - ts(m["timestamp"])).total_seconds() / 3600
            taken = set(self.st["posts"].get(m["id"], []))
            cands = [(s, lo, hi) for s, lo, hi in SNAPS if s not in taken and age >= lo]
            if not cands: continue
            snap, lo, hi = cands[-1]
            for s, _, _ in ([] if first else cands[:-1]):
                self.gap("snapshot", m.get("permalink", m["id"]), f"{s} missed: post was {age:.0f} h old at the first run after {s} was due (computer off/asleep or no run)")
            v = self.insights(m["id"], k, METRICS.get(k, METRICS["post"]))
            late = age > hi
            if late and not first:
                self.gap("snapshot", m.get("permalink", m["id"]), f"late: {snap} read at {age:.0f} h (window {lo:g}-{hi:g} h); not compared with on-time {snap} rows")
            avg = v.get("ig_reels_avg_watch_time", NA)
            new.append({"post_id": m["id"], "permalink": m.get("permalink", NA), "published_at": m["timestamp"], "format": k,
                        "snapshot": snap, "age_hours": round(age, 1), "reach": v.get("reach", NA), "views": v.get("views", NA),
                        "likes": v.get("likes", NA), "comments": v.get("comments", NA), "shares": v.get("shares", NA),
                        "saves": v.get("saved", NA), "reposts": v.get("reposts", NA), "profile_visits": v.get("profile_visits", NA),
                        "follows": v.get("follows", NA), "avg_watch_s": round(avg / 1000, 2) if isinstance(avg, (int, float)) else NA,
                        "skip_rate": v.get("reels_skip_rate", NA), "crossposted_views": v.get("crossposted_views", NA),
                        "facebook_views": v.get("facebook_views", NA), "boosted": "check", "source": "api",
                        "note": "late" if late else "", "pulled_at": self.now.isoformat(timespec="minutes") + "Z"})
            self.st["posts"][m["id"]] = sorted(taken | {s for s, _, _ in cands})
        self.st["init"] = True
        if new:
            exists = mp.exists()
            with open(mp, "a", newline="", encoding="utf-8") as f:       # append-only master
                w = csv.DictWriter(f, fieldnames=COLS + ["pulled_at"], extrasaction="ignore")
                if not exists: w.writeheader()
                w.writerows(new)
        if mp.exists() and self.st.get("bak_day") != self.now.date().isoformat():
            shutil.copy(mp, mp.with_suffix(".bak.csv")); self.st["bak_day"] = self.now.date().isoformat()
        self.new_rows = new

    # ---------- AW-03 stories ----------
    def stories(self):
        sp = self.d / "IG_stories.csv"
        rows = {r["story_id"]: r for r in self.safe_rows(sp, STORY_COLS)}
        live = self.call(f"{self.env['IG_USER_ID']}/stories", {"fields": "id,permalink,timestamp"})
        if "error" in live:
            self.gap("stories", "live stories", f"not read: {live['error']}"); live = {"data": []}
        seen_now = set()
        for s in live.get("data", []):
            sid = s["id"]; seen_now.add(sid)
            posted = ts(s["timestamp"]); ends = posted + dt.timedelta(hours=24)
            v = self.insights(sid, "story", STORY_METRICS)
            nv = self.insights(sid, "story_navigation", ["navigation"], {"breakdown": "story_navigation_action_type"})
            nav = nv.get("navigation") if isinstance(nv.get("navigation"), dict) else {}
            rows[sid] = {"story_id": sid, "permalink": s.get("permalink", NA), "posted_at": s["timestamp"], "expires_at": ends.isoformat() + "Z",
                         "last_read_at": self.now.isoformat(timespec="minutes") + "Z", "hours_before_end": round((ends - self.now).total_seconds() / 3600, 1),
                         **{m: v.get(m, NA) for m in STORY_METRICS},
                         "exits": nav.get("TAP_EXIT", nav.get("SWIPE_DOWN", NA)), "taps_forward": nav.get("TAP_FORWARD", NA),
                         "taps_back": nav.get("TAP_BACK", NA), "swipe_forward": nav.get("SWIPE_FORWARD", NA)}
            self.st["stories"][sid] = {"ends": ends.isoformat(), "last": self.now.isoformat()}
        for sid, info in list(self.st["stories"].items()):        # ended since the last run: was the last read close to the end?
            ends = dt.datetime.fromisoformat(info["ends"])
            if sid in seen_now or ends > self.now: continue
            before = (ends - dt.datetime.fromisoformat(info["last"])).total_seconds() / 3600
            if before > 2:
                self.gap("story", rows.get(sid, {}).get("permalink", sid),
                         f"story expired before the final read: last read {before:.1f} h before it ended; no run between "
                         f"{info['last'][11:16]} and {ends:%H:%M} UTC (computer off/asleep) — its final numbers are lower than real")
            del self.st["stories"][sid]
        self.write_rows(sp, STORY_COLS, sorted(rows.values(), key=lambda r: r["posted_at"]))

    # ---------- AW-02 account daily ----------
    def account_daily(self):
        day = (self.now - dt.timedelta(days=1)).date().isoformat()
        if self.st.get("account_day") == day: return
        ap = self.d / "IG_account_daily.csv"
        rows = self.safe_rows(ap, ACCOUNT_COLS)
        me = self.call(self.env["IG_USER_ID"], {"fields": "followers_count"})
        row = {"date": day, "followers": me.get("followers_count", NA) if "error" not in me else NA, "note": ""}
        if "error" in me: self.gap("account", day, f"followers not read: {me['error']}")
        since = int(dt.datetime.fromisoformat(day).replace(tzinfo=dt.timezone.utc).timestamp())
        for m in ("reach", "profile_views", "accounts_engaged"):
            if m in self.st["unsupported"].get("account", []): row[m] = NA; continue
            r = self.call(f"{self.env['IG_USER_ID']}/insights", {"metric": m, "period": "day", "metric_type": "total_value", "since": since, "until": since + 86400})
            if "error" in r:
                row[m] = NA; self.gap("account", day, f"{m} not read: {r['error'][:150]}")
            else:
                try: row[m] = value_of(r["data"][0])
                except Exception: row[m] = NA; self.gap("account", day, f"{m}: empty answer")
        rows = [x for x in rows if x["date"] != day] + [row]
        self.write_rows(ap, ACCOUNT_COLS, rows); self.st["account_day"] = day

    # ---------- AW-04 competitors (weekly, Monday 06:00 run, shared file; before Monday research) ----------
    def competitor_list(self):
        names = []
        cache = Path("accounts") / self.acct / "cache" / "input_master.json"
        try:
            for r in json.loads(cache.read_text(encoding="utf-8")).get("Competitors", []):
                h = next((str(v) for k, v in r.items() if any(x in k.lower() for x in ("handle", "username", "instagram"))), "")
                h = h.strip().lstrip("@").rstrip("/").split("/")[-1]
                if h and str(r.get("Status", "Active")).lower() not in ("removed", "inactive"): names.append(h)
        except Exception:
            pass
        f = self.d / "competitors.txt"                      # fallback list, one username per line
        if f.exists(): names += [l.strip().lstrip("@") for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        return list(dict.fromkeys(names))

    def competitors(self, force=False):
        last = self.st.get("comp_pulled", "")
        due = force or not last or (self.now - dt.datetime.fromisoformat(last)).days >= 7 or (self.now.weekday() == 0 and last[:10] != self.now.date().isoformat() and (self.now - dt.datetime.fromisoformat(last)).days >= 6)
        names = self.competitor_list()
        if not due or not names: return
        cp = self.d / "IG_competitors.csv"
        rows = {(r["account"], r["post_id"]): r for r in self.safe_rows(cp, COMP_COLS)}
        fields = "{username,followers_count,media.limit(25){id,permalink,timestamp,media_type,media_product_type,like_count,comments_count,view_count,caption}}"
        for u in names[:10]:
            r = self.call(self.env["IG_USER_ID"], {"fields": f"business_discovery.username({u}){fields}"})
            if "error" in r:
                self.gap("competitor", u, f"not read: {r['error'][:150]} (only public professional accounts are visible)"); continue
            bd = r.get("business_discovery", {})
            for m in bd.get("media", {}).get("data", []):
                rows[(u, m["id"])] = {"account": u, "followers": bd.get("followers_count", NA), "post_id": m["id"], "permalink": m.get("permalink", NA),
                                      "published_at": m.get("timestamp", ""), "format": kind_of(m), "likes": m.get("like_count", NA),
                                      "comments": m.get("comments_count", NA), "views": m.get("view_count", NA),
                                      "caption": " ".join((m.get("caption") or "").split())[:150], "pulled_at": self.now.isoformat(timespec="minutes") + "Z"}
        self.write_rows(cp, COMP_COLS, sorted(rows.values(), key=lambda x: (x["account"], x["published_at"])))
        self.st["comp_pulled"] = self.now.isoformat()

    # ---------- audience (monthly; Meta needs 100+ followers) ----------
    AUD_COLS = ["month", "metric", "breakdown", "value", "followers", "pulled_at"]
    ONLINE_COLS = ["date", "hour_utc", "followers", "pulled_at"]

    def audience(self, followers=None):
        month = self.now.strftime("%Y-%m")
        if self.st.get("audience_month") == month: return
        if followers is not None and followers < 100:
            if self.st.get("audience_small") != month:            # said once a month, not every run
                self.gap("audience", month, f"not available: demographics need 100+ followers (now {followers})")
                self.st["audience_small"] = month
            return
        ap = self.d / "IG_audience.csv"
        rows = [r for r in self.safe_rows(ap, self.AUD_COLS) if r["month"] != month]
        got = 0
        for metric, extra in (("follower_demographics", {}), ("engaged_audience_demographics", {"timeframe": "this_month"})):
            for b in ("country", "city", "age", "gender"):
                r = self.call(f"{self.env['IG_USER_ID']}/insights", dict({"metric": metric, "period": "lifetime", "metric_type": "total_value", "breakdown": b}, **extra))
                if "error" in r:
                    self.gap("audience", f"{metric} {b}", f"not read: {r['error'][:150]}"); continue
                for it in r.get("data", []):
                    for bd in it.get("total_value", {}).get("breakdowns", []):
                        for res in bd.get("results", []):
                            rows.append({"month": month, "metric": metric, "breakdown": b, "value": "/".join(res.get("dimension_values", [])),
                                         "followers": res.get("value", NA), "pulled_at": self.now.isoformat(timespec="minutes") + "Z"}); got += 1
        self.write_rows(ap, self.AUD_COLS, rows)
        r = self.call(f"{self.env['IG_USER_ID']}/insights", {"metric": "online_followers", "period": "lifetime"})
        if "error" in r:
            self.gap("audience", "online_followers", f"not read: {r['error'][:150]} (Meta lists it only in its limits section)")
        else:
            orows = []
            for it in r.get("data", []):
                for v in it.get("values", [])[-1:]:
                    for h, n in sorted((v.get("value") or {}).items(), key=lambda x: int(x[0])):
                        orows.append({"date": (v.get("end_time") or "")[:10], "hour_utc": int(h), "followers": n, "pulled_at": self.now.isoformat(timespec="minutes") + "Z"})
            if orows: self.write_rows(self.d / "IG_online_followers.csv", self.ONLINE_COLS, orows)
        if got: self.st["audience_month"] = month

    # ---------- profile fields (auditor, ig-07) and own media URLs (media_frames.py) ----------
    def profile(self):
        r = self.call(self.env["IG_USER_ID"], {"fields": "username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url"})
        if "error" in r:
            self.gap("profile", "profile", f"not read: {r['error'][:150]}"); return
        r.pop("id", None); r["pulled_at"] = self.now.isoformat(timespec="minutes") + "Z"
        (self.d / "IG_profile.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")

    def media_urls(self):
        try:
            media = media_list(self.env, 35)
        except RuntimeError as e:
            self.gap("posts", "media urls", f"not read: {e}"); return
        out = [{k: m.get(k) for k in ("id", "permalink", "timestamp", "media_type", "media_product_type", "media_url", "thumbnail_url")} for m in media]
        tmp = self.d / "IG_media_urls.json.tmp"
        tmp.write_text(json.dumps({"pulled_at": self.now.isoformat(timespec="minutes") + "Z", "media": out}, indent=1), encoding="utf-8")
        os.replace(tmp, self.d / "IG_media_urls.json")

    # ---------- facts + gaps ----------
    def facts(self):
        path = Path("accounts") / self.acct / "instagram" / "hive" / "facts.json"; path.parent.mkdir(parents=True, exist_ok=True)
        try: f = json.loads(path.read_text(encoding="utf-8"))
        except Exception: f = {}
        me = self.call(self.env["IG_USER_ID"], {"fields": "followers_count,media_count"})
        if "error" in me:
            self.gap("facts", "profile", f"not read: {me['error']}")
            raise SystemExit(f"BLOCKED: D03/D02 profile read failed: {me['error']}")
        if me.get("followers_count") is not None: f["followers"] = me["followers_count"]
        page = self.call(f"{self.env['IG_USER_ID']}/media", {"fields": "id,timestamp,comments_count", "limit": 50})
        if "error" not in page:
            ages, total = [], 0
            for m in page.get("data", []):
                ages.append((self.now - ts(m["timestamp"])).total_seconds() / 3600); total += int(m.get("comments_count") or 0)
            f["posts_24h"] = sum(1 for h in ages if h <= 24); f["posts_7d"] = sum(1 for h in ages if h <= 168)
            if "comments_total" in f: f["new_comments"] = max(0, total - int(f["comments_total"]))
            f["comments_total"] = total
        sr = self.safe_rows(self.d / "IG_stories.csv", STORY_COLS)
        f["stories_24h"] = sum(1 for r in sr if (self.now - ts(r["posted_at"])).total_seconds() <= 86400)
        f["stories_7d"] = sum(1 for r in sr if (self.now - ts(r["posted_at"])).days < 7)
        mrows = self.safe_rows(self.d / "IG_metrics.csv", COLS)
        recent = [r for r in mrows if r.get("pulled_at") and (self.now - ts(r["pulled_at"])).total_seconds() <= 86400 and r.get("note") != "late"]
        f["new_reels_s72"] = sum(1 for r in recent if r["snapshot"] == "S72" and r["format"] == "reel")
        f["new_posts_s72"] = sum(1 for r in recent if r["snapshot"] == "S72" and r["format"] in ("post", "carousel", "video"))
        f["spikes_s24"] = spikes(mrows, recent)
        comp = self.safe_rows(self.d / "IG_competitors.csv", COMP_COLS)
        br = comp_breakouts(comp, days=8)
        f["comp_breakouts_reels"] = sum(1 for r in br if r["format"] == "reel")
        f["comp_breakouts_posts"] = sum(1 for r in br if r["format"] != "reel")
        f["_updated"] = self.now.isoformat(timespec="minutes") + "Z (ig_collect --due)"
        tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(f, indent=1), encoding="utf-8"); os.replace(tmp, path)
        return f

    def flush_gaps(self):
        last = self.st.get("last_run")
        if last:
            off = (self.now - dt.datetime.fromisoformat(last)).total_seconds() / 3600
            if off > 6:
                self.gap("collector", "all", f"no collector run from {last[:16]} to {self.now:%Y-%m-%dT%H:%M} UTC ({off:.0f} h; computer off/asleep) — "
                                              "stories posted and ended in that time were never read")
        self.st["last_run"] = self.now.isoformat()
        if not self.gaps: return
        gp = self.d / "IG_data_gaps.csv"; new = not gp.exists()
        with open(gp, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(GAP_COLS)
            w.writerows(self.gaps)
        sheet_gaps(self.acct, self.gaps)
        cut = (self.now - dt.timedelta(days=14)).isoformat()
        for g in self.gaps:                                    # E-16: the same kind of gap 3 times in 14 days -> one alert
            key = g[1] + ":" + g[3].split(":")[0][:40]
            c = [t for t in self.st["gap_counts"].get(key, []) if t >= cut] + [g[0]]
            self.st["gap_counts"][key] = c[-10:]
            if len(c) == 3:
                fix = {"story": "keep the MacBook awake in the evening (launchd runs the tick hourly, D-15)",
                       "collector": "keep the MacBook awake (launchd runs the tick hourly, D-15)",
                       "snapshot": "keep the MacBook awake (launchd runs the tick hourly, D-15)"}.get(g[1], "see the reason; CUE can help")
                self.alert("E-16", f"The same data gap happened 3 times in 14 days ({g[1]}): {g[3][:160]}. Fix: {fix}.")


def sheet_gaps(acct, gaps):
    """One Live Activity row per data gap kind (no numbers, no personal data), through input_master.py activity.
    Best effort: only when the sheet is connected; never fatal."""
    try:
        env = Path("accounts") / acct / ".env"
        vals = dict(l.split("=", 1) for l in (env.read_text(encoding="utf-8").splitlines() if env.exists() else []) if "=" in l)
        if not (vals.get("INPUT_SHEET_URL", "").strip() and vals.get("INPUT_SHEET_TOKEN", "").strip()):
            return
        im = Path(__file__).resolve().parents[2] / "01_Main_Manager" / "scripts" / "input_master.py"
        import subprocess
        for kind in sorted({g[1] for g in gaps}):
            n = sum(1 for g in gaps if g[1] == kind)
            subprocess.run([sys.executable, str(im), "--account", acct, "activity", "--who", "IG-09",
                            "--what", f"data gap: {kind} x{n} (data/IG_data_gaps.csv)", "--status", "gap"], capture_output=True, timeout=60)
    except Exception:
        pass


def spikes(rows, recent):
    """S24 rows pulled in the last 24 h whose sends or views per reach are >= 2x or <= 0.5x the format's S24 median (needs 10+ posts)."""
    def per(r, c):
        try:
            a, b = float(r[c]), float(r["reach"])
            return a / b * 1000 if b > 0 else None
        except Exception:
            return None
    n = 0
    for r in [x for x in recent if x["snapshot"] == "S24"]:
        base = [per(x, "shares") for x in rows if x["snapshot"] == "S24" and x["format"] == r["format"] and x["post_id"] != r["post_id"] and x.get("note") != "late"]
        base = [b for b in base if b is not None][-20:]
        v = per(r, "shares")
        if len(base) >= 10 and v is not None:
            med = statistics.median(base)
            if med and (v / med >= 2 or v / med <= 0.5): n += 1
    return n


def comp_breakouts(rows, days=8):
    """Competitor posts from the last `days` days with likes >= 2x that account's own median likes (same format)."""
    cut = (utcnow() - dt.timedelta(days=days)).isoformat()
    out = []
    by = {}
    for r in rows:
        try: by.setdefault((r["account"], r["format"] == "reel"), []).append(float(r["likes"]))
        except Exception: pass
    for r in rows:
        try: likes = float(r["likes"])
        except Exception: continue
        med = statistics.median(by.get((r["account"], r["format"] == "reel"), [0])) if len(by.get((r["account"], r["format"] == "reel"), [])) >= 5 else None
        if med and r["published_at"][:19] >= cut[:19] and likes >= 2 * med:
            out.append(dict(r, multiple=round(likes / med, 1)))
    return out


def run_due(a, env):
    c = Collector(a.account, env)
    c.new_rows = []
    try:
        c.posts(); c.stories(); c.account_daily(); c.competitors(); c.media_urls()
        if c.st.get("profile_day") != c.now.date().isoformat():
            c.profile(); c.st["profile_day"] = c.now.date().isoformat()
        f = c.facts()
        c.audience(f.get("followers"))
    finally:
        c.flush_gaps(); c.save()
    print(f"DONE: {len(c.new_rows)} snapshot row(s), {c.calls} API call(s), {len(c.gaps)} gap(s); "
          f"new_reels_s72={f.get('new_reels_s72')} new_posts_s72={f.get('new_posts_s72')} spikes_s24={f.get('spikes_s24')} stories_7d={f.get('stories_7d')}")


def run_facts(a, env):
    c = Collector(a.account, env)
    try: f = c.facts()
    finally: c.flush_gaps(); c.save()
    print("DONE: facts " + ", ".join(f"{k}={v}" for k, v in f.items() if not k.startswith("_") and k != "comments_total"))


def run_competitor(a, env):
    fields = (f"business_discovery.username({a.competitor})"
              "{username,followers_count,media_count,media.limit(30){id,permalink,timestamp,media_type,media_product_type,like_count,comments_count,view_count}}")
    r = get(env, env["IG_USER_ID"], {"fields": fields})
    if "error" in r:
        sys.exit(f"BLOCKED: business discovery failed for {a.competitor}: {r['error']} (only business/creator accounts are visible)")
    print(json.dumps(r.get("business_discovery", {}), indent=2))


def run_limit(a, env):
    print(json.dumps(get(env, f"{env['IG_USER_ID']}/content_publishing_limit", {"fields": "quota_usage,config"}), indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account", required=True)
    p.add_argument("--due", action="store_true"); p.add_argument("--facts", action="store_true")
    p.add_argument("--competitor"); p.add_argument("--publish-limit", action="store_true")
    p.add_argument("--snapshot", help=argparse.SUPPRESS); p.add_argument("--days", type=int, help=argparse.SUPPRESS)   # v1 flags: now --due
    a = p.parse_args()
    e = load_env(a.account)
    if a.competitor: run_competitor(a, e)
    elif a.facts: run_facts(a, e)
    elif a.publish_limit: run_limit(a, e)
    else: run_due(a, e)
