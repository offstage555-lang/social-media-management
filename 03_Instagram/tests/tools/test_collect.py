#!/usr/bin/env python3
"""Tests for ig_collect.py v2 (IG-09 pure Python, C-67) against a local fake Instagram Graph API. No network, no token.
Run: python3 03_Instagram/install/tests/test_collect.py"""
import csv, datetime as dt, json, os, shutil, subprocess, sys, tempfile, threading, unittest, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLLECT = HERE.parent.parent / "tools" / "ig_collect.py"
ACCT = "t1"
NOW = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def iso(hours_ago):
    return (NOW - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%S+0000")


MEDIA = [{"id": "r1", "permalink": "https://www.instagram.com/reel/r1/", "timestamp": iso(2), "media_type": "VIDEO", "media_product_type": "REELS"},
         {"id": "c1", "permalink": "https://www.instagram.com/p/c1/", "timestamp": iso(25), "media_type": "CAROUSEL_ALBUM", "media_product_type": "FEED"},
         {"id": "r2", "permalink": "https://www.instagram.com/reel/r2/", "timestamp": iso(70), "media_type": "VIDEO", "media_product_type": "REELS"}]
UNSUPPORTED = {"c1": {"views"}}          # the fake API refuses 'views' for the carousel (E-18 path)


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); parts = u.path.strip("/").split("/")[1:]
        Fake.calls += 1
        if parts == ["42", "media"]:
            if "comments_count" in q.get("fields", ""):
                return self.send(200, {"data": [dict(m, comments_count=2) for m in MEDIA]})
            return self.send(200, {"data": MEDIA})
        if parts == ["42", "stories"]:
            return self.send(200, {"data": [{"id": "s1", "permalink": "https://www.instagram.com/stories/x/s1/", "timestamp": iso(3)}]})
        if parts == ["42", "insights"]:
            return self.send(200, {"data": [{"name": q["metric"], "total_value": {"value": 120}}]})
        if parts == ["42"]:
            if "business_discovery" in q.get("fields", ""):
                user = q["fields"].split("(")[1].split(")")[0]
                media = [{"id": f"{user}{i}", "permalink": f"https://www.instagram.com/p/{user}{i}/", "timestamp": iso(24 * (i + 1)),
                          "media_type": "VIDEO", "media_product_type": "REELS", "like_count": 500 if i == 0 else 100, "comments_count": 3, "caption": "hook"} for i in range(6)]
                return self.send(200, {"business_discovery": {"followers_count": 5000, "media": {"data": media}}})
            return self.send(200, {"followers_count": 89, "media_count": 3})
        if len(parts) == 2 and parts[1] == "insights":
            mid, metrics = parts[0], q["metric"].split(",")
            bad = [m for m in metrics if m in UNSUPPORTED.get(mid, set())]
            if bad:
                return self.send(400, {"error": {"message": f"(#100) metric[0] must be one of the following values: reach, likes; {bad[0]} is not supported"}})
            if mid == "s1" and metrics == ["navigation"]:
                return self.send(200, {"data": [{"name": "navigation", "total_value": {"value": 30, "breakdowns": [{"results": [
                    {"dimension_values": ["TAP_FORWARD"], "value": 20}, {"dimension_values": ["TAP_EXIT"], "value": 6}]}]}}]})
            vals = {"reach": 1000, "views": 1500, "likes": 40, "comments": 3, "shares": 12, "saved": 9, "reposts": 1, "profile_visits": 7,
                    "follows": 2, "ig_reels_avg_watch_time": 6400, "reels_skip_rate": 0.42, "crossposted_views": 0, "facebook_views": 0,
                    "replies": 1, "total_interactions": 5}
            return self.send(200, {"data": [{"name": m, "values": [{"value": vals.get(m, 1)}]} for m in metrics]})
        self.send(404, {"error": {"message": "unknown path"}})


class Collect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Fake.calls = 0
        cls.srv = HTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close()

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="col_"))
        (self.root / "accounts" / ACCT).mkdir(parents=True)
        (self.root / "accounts" / ACCT / ".env").write_text(
            f"IG_USER_ID=42\nIG_ACCESS_TOKEN=secret-token-x\nIG_GRAPH_HOST=127.0.0.1:{self.srv.server_port}\n", encoding="utf-8")
        self.d = self.root / "accounts" / ACCT / "instagram" / "data"; self.d.mkdir(parents=True)
        (self.d / "competitors.txt").write_text("rival_one\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_c(self, *args):
        env = dict(os.environ, SMM_ROOT=str(self.root), IG_GRAPH_SCHEME="http", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", HTTPS_PROXY="", HTTP_PROXY="", https_proxy="", http_proxy="")
        p = subprocess.run([sys.executable, str(COLLECT), "--account", ACCT, *args], cwd=self.root, env=env, capture_output=True, text=True)
        self.assertNotIn("secret-token-x", p.stdout + p.stderr)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout

    def rows(self, name):
        p = self.d / name
        return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []

    def state(self): return json.loads((self.d / "collect_state.json").read_text())

    def put_state(self, st): (self.d / "collect_state.json").write_text(json.dumps(st))

    def test_first_run_snapshots_stories_account_competitors_facts(self):
        self.run_c("--due")
        snap = {r["post_id"]: r["snapshot"] for r in self.rows("IG_metrics.csv")}
        self.assertEqual(snap, {"r1": "S1", "c1": "S24", "r2": "S72"})
        r2 = next(r for r in self.rows("IG_metrics.csv") if r["post_id"] == "r2")
        self.assertEqual(r2["avg_watch_s"], "6.4"); self.assertEqual(r2["skip_rate"], "0.42")
        c1 = next(r for r in self.rows("IG_metrics.csv") if r["post_id"] == "c1")
        self.assertEqual(c1["views"], "not available"); self.assertEqual(c1["reach"], "1000")     # one refused metric, the rest kept
        self.assertIn("views", self.state()["unsupported"]["carousel"])
        gaps = self.rows("IG_data_gaps.csv")
        self.assertTrue(any("does not support views" in g["reason"] for g in gaps))
        self.assertFalse(any("missed" in g["reason"] for g in gaps))                              # first run = history, no flood
        st = self.rows("IG_stories.csv")[0]
        self.assertEqual((st["story_id"], st["taps_forward"], st["exits"]), ("s1", "20", "6"))
        self.assertEqual(self.rows("IG_account_daily.csv")[0]["followers"], "89")
        self.assertEqual(len(self.rows("IG_competitors.csv")), 6)
        f = json.loads((self.root / "accounts" / ACCT / "instagram" / "hive" / "facts.json").read_text())
        self.assertEqual((f["new_reels_s72"], f["followers"], f["stories_24h"], f["comp_breakouts_reels"]), (1, 89, 1, 1))
        self.assertTrue(any(a["code"] == "E-18" for a in json.loads((self.d / "gap_alerts.json").read_text())))

    def test_second_run_reads_nothing_new(self):
        self.run_c("--due"); n = len(self.rows("IG_metrics.csv"))
        out = self.run_c("--due")
        self.assertEqual(len(self.rows("IG_metrics.csv")), n)
        self.assertIn("0 snapshot row(s)", out)

    def test_missed_and_late_snapshots_carry_reasons(self):
        self.run_c("--due")
        st = self.state(); st["posts"]["r2"] = []; self.put_state(st)          # pretend r2 was never read (computer off)
        self.run_c("--due")
        r = [g["reason"] for g in self.rows("IG_data_gaps.csv") if "r2" in g["item"]]
        self.assertTrue(any(x.startswith("S1 missed") for x in r) and any(x.startswith("S24 missed") for x in r), r)

    def test_story_expired_and_collector_off_reasons(self):
        self.run_c("--due")
        st = self.state()
        st["stories"]["old"] = {"ends": (NOW - dt.timedelta(hours=1)).isoformat(), "last": (NOW - dt.timedelta(hours=9)).isoformat()}
        st["last_run"] = (NOW - dt.timedelta(hours=10)).isoformat(); self.put_state(st)
        self.run_c("--due")
        reasons = [g["reason"] for g in self.rows("IG_data_gaps.csv")]
        self.assertTrue(any("story expired before the final read" in x for x in reasons))
        self.assertTrue(any("no collector run from" in x for x in reasons))

    def test_corrupt_file_is_quarantined(self):
        self.run_c("--due")
        (self.d / "IG_stories.csv").write_text("garbage,,\n\x00\x00", encoding="utf-8")
        self.run_c("--due")
        self.assertTrue(list((self.d / "_corrupt").glob("IG_stories_*.csv")))
        self.assertTrue(any(a["code"] == "E-20" for a in json.loads((self.d / "gap_alerts.json").read_text())))
        self.assertEqual(self.rows("IG_stories.csv")[0]["story_id"], "s1")

    def test_repeated_gap_alerts_once(self):
        self.run_c("--due")
        for _ in range(3):
            st = self.state(); st["last_run"] = (NOW - dt.timedelta(hours=10)).isoformat(); self.put_state(st)
            self.run_c("--due")
        al = [a for a in json.loads((self.d / "gap_alerts.json").read_text()) if a["code"] == "E-16"]
        self.assertEqual(len(al), 1)


if __name__ == "__main__":
    unittest.main()


def test_due_snapshots_moved_into_ig_collect():
    sys.path.insert(0, str(COLLECT.parent))
    import ig_collect
    assert ig_collect.due_snapshots(10, set()) == []
    assert ig_collect.due_snapshots(30, set()) == [24]
    assert ig_collect.due_snapshots(80, {24}) == [72]
    assert ig_collect.due_snapshots(200, {24, 72, 168}) == []
