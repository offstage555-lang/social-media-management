"""Verifier round 2: adversarial probes for the H/M fixes. Each test asserts the SAFE behaviour."""
import json
import threading
import urllib.parse
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import PAGE, make_account
from fbtest import approve_all, pack_post
from fb import community, fb_jobs, ramp, sender
from smm_core import approval, fileio, publisher, runner

T10 = "2026-12-29T10:00:00+00:00"


class Scripted:
    """Fake Graph: POST/GET answers scripted per path suffix; every POST is counted (made = Meta did the work)."""
    def __init__(self, post_rules: dict, get_rules: dict):
        self.post_rules, self.get_rules = post_rules, get_rules
        self.posts: list[tuple[str, dict, dict]] = []
        self.gets: list[str] = []
        srv = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, body):
                b = json.dumps(body).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def _match(self, rules, path):
                for suf, fn in rules.items():
                    if path.rstrip("/").endswith(suf):
                        return fn
                return None

            def do_POST(self):
                u = urllib.parse.urlparse(self.path)
                q = {k: v[-1] for k, v in urllib.parse.parse_qs(u.query).items()}
                raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                try:
                    body = json.loads(raw) if raw and self.headers.get("Content-Type", "").startswith("application/json") else {}
                except ValueError:
                    body = {}
                srv.posts.append((u.path, q, body))
                fn = self._match(srv.post_rules, u.path)
                code, out = fn(len([p for p in srv.posts if p[0] == u.path]), q, body) if fn else (200, {"id": "x1"})
                self._send(code, out)

            def do_GET(self):
                u = urllib.parse.urlparse(self.path)
                srv.gets.append(u.path)
                fn = self._match(srv.get_rules, u.path)
                code, out = fn() if fn else (404, {"error": {"message": "unknown", "code": 803}})
                self._send(code, out)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.host = f"127.0.0.1:{self.httpd.server_address[1]}"

    def n(self, suffix):
        return sum(1 for p, _, _ in self.posts if p.rstrip("/").endswith(suffix))

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


@pytest.fixture
def net(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    made = []
    yield made
    for s in made:
        s.close()


def acct(tmp_path, s, sender_kind="api"):
    a = make_account(tmp_path, sender=sender_kind)
    (a.dir / ".env").write_text(f"FB_PAGE_ID={PAGE}\nFB_PAGE_ACCESS_TOKEN=FAKE_page_token\nFB_GRAPH_HOST={s.host}\n")
    return a


def first_502_then_ok(i, q, body):
    return (502, {"error": {"message": "bad gateway"}}) if i == 1 else (200, {"id": f"{PAGE}_{i}"})


def t(h, m=0):
    return runner.now_ist(f"2026-12-29T{h:02d}:{m:02d}:00+00:00")


# ---------- H1: lost answers ----------

def test_lost_answer_then_lookup_error_never_reposts(tmp_path, net):
    s = Scripted({"/feed": first_502_then_ok}, {"/published_posts": lambda: (500, {"error": {"message": "down"}}),
                                                "/scheduled_posts": lambda: (500, {"error": {"message": "down"}})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for m in (0, 5, 10, 15):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert s.n("/feed") == 1, f"{s.n('/feed')} feed POSTs: a failed lookup was taken as 'not on the Page'"


def test_lost_answer_then_lookup_rate_limited_never_reposts(tmp_path, net):
    s = Scripted({"/feed": first_502_then_ok}, {"/published_posts": lambda: (400, {"error": {"message": "limit", "code": 4}}),
                                                "/scheduled_posts": lambda: (400, {"error": {"message": "limit", "code": 4}})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for m in (0, 5, 10):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert s.n("/feed") == 1


def test_lost_answer_found_on_the_page_is_recorded_not_resent(tmp_path, net):
    box = {}
    s = Scripted({"/feed": lambda i, q, b: (box.update(msg=b.get("message")), (502, {"error": {"message": "x"}}))[1]},
                 {"/published_posts": lambda: (200, {"data": []}),
                  "/scheduled_posts": lambda: (200, {"data": [{"id": f"{PAGE}_77", "message": box.get("msg", ""),
                                                               "created_time": "2026-12-29T10:00:30+0000"}]})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for m in (0, 5, 10):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert s.n("/feed") == 1
    assert sender.latest(a.ig) and list(sender.latest(a.ig).values())[-1]["status"] == "sent"


def test_crash_mid_call_then_lookup_error_never_reposts(tmp_path, net):
    s = Scripted({}, {"/published_posts": lambda: (500, {"error": {"message": "down"}}),
                      "/scheduled_posts": lambda: (500, {"error": {"message": "down"}})})
    net.append(s)
    a = acct(tmp_path, s)
    f = pack_post(a, "text")
    approve_all(a)
    sha = approval.file_hash(f)
    rel = f.relative_to(a.ig).as_posix()
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": "2026-12-29T09:55:00+00:00", "path": rel, "sha256": sha, "kind": "text",
                                                             "scheduled_at": "2026-12-29T10:30", "status": "sending"})
    for m in (0, 5):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert s.n("/feed") == 0, "a crash mid-call was resent without a working lookup"


def test_reel_finish_lost_then_lookup_error_never_reuploads(tmp_path, net):
    def reels(i, q, b):
        if q.get("upload_phase") == "start":
            return 200, {"video_id": f"55{i}", "upload_url": "x"}
        return 502, {"error": {"message": "x"}}
    s = Scripted({"/video_reels": reels, "": lambda i, q, b: (200, {"success": True})},
                 {"/videos": lambda: (500, {"error": {"message": "down"}})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "reel", publish_at="2026-12-29 10:30")
    approve_all(a)
    for m in (0, 5, 10):
        sender.send_due(a.root, a.name, None, t(10, m))
    fins = [p for p in s.posts if p[1].get("upload_phase") == "finish"]
    assert len(fins) == 1, f"{len(fins)} reel finishes"


def test_reel_finish_lost_and_reel_not_yet_listed_is_not_reposted_blindly(tmp_path, net):
    """Meta lists a new reel in /videos only after processing; an empty list right after a lost finish is no proof."""
    def reels(i, q, b):
        if q.get("upload_phase") == "start":
            return 200, {"video_id": f"55{i}", "upload_url": "x"}
        return 502, {"error": {"message": "x"}}
    s = Scripted({"/video_reels": reels, "": lambda i, q, b: (200, {"success": True})},
                 {"/videos": lambda: (200, {"data": []})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "reel", publish_at="2026-12-29 10:40")
    approve_all(a)
    for m in (0, 5, 10):
        sender.send_due(a.root, a.name, None, t(10, m))
    fins = [p for p in s.posts if p[1].get("upload_phase") == "finish"]
    assert len(fins) == 1, f"{len(fins)} reel finishes (the reel id of the lost finish was never checked)"


def test_story_lost_answer_is_never_resent(tmp_path, net):
    def st(i, q, b):
        if q.get("upload_phase") == "start":
            return 200, {"video_id": f"66{i}"}
        return 502, {"error": {"message": "x"}}
    s = Scripted({"/video_stories": st, "": lambda i, q, b: (200, {"success": True})}, {})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "story", publish_at="2026-12-29 10:30")
    approve_all(a)
    for m in (0, 5, 10):
        sender.send_due(a.root, a.name, None, t(10, m))
    assert len([p for p in s.posts if p[1].get("upload_phase") == "finish"]) == 1


def _community(tmp_path, s):
    from test_community import setup
    from fake_graph import FakeGraph
    g = FakeGraph()
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=runner.now_ist("2026-12-29T09:00:00+00:00"))
    g.close()
    (a.dir / ".env").write_text(f"FB_PAGE_ID={PAGE}\nFB_PAGE_ACCESS_TOKEN=FAKE_page_token\nFB_GRAPH_HOST={s.host}\n")
    return a


def _approve_replies(a, when):
    for i in approval.pending(a.ig, None, when):
        if i["kind"] == "reply":
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=when)


def test_comment_reply_lost_answer_then_lookup_error_never_resent(tmp_path, net):
    from test_community import block, drafts
    s = Scripted({"/comments": first_502_then_ok, "/messages": first_502_then_ok},
                 {"/comments": lambda: (500, {"error": {"message": "down"}})})
    net.append(s)
    a = _community(tmp_path, s)
    src = community.sources(a.ig)
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "comment_reply", "c1", src["c1"]["received"])])
    drafts(a, "FB_dm-drafts_2026-12-29_1115.md", [block("m2", "dm", "u9", src["m2"]["received"])])
    w = runner.now_ist("2026-12-29T11:00:00+00:00")
    _approve_replies(a, w)
    for k in range(4):
        community.send(a.root, a.name, now=w + timedelta(minutes=5 * k))
    assert s.n("c1/comments") == 1 and s.n("/messages") == 1, (s.n("c1/comments"), s.n("/messages"))


@pytest.mark.parametrize("kind,item,target", [("dm", "m2", "u9"), ("private_reply", "c1", "c1"), ("comment_reply", "c1", "c1")])
def test_one_reply_per_comment_or_message(tmp_path, net, kind, item, target):
    from test_community import block, drafts
    s = Scripted({}, {})
    net.append(s)
    a = _community(tmp_path, s)
    src = community.sources(a.ig)
    drafts(a, "FB_x-drafts_2026-12-29_1115.md", [block(item, kind, target, src[item]["received"])])
    drafts(a, "FB_x-drafts_2026-12-29_1915.md", [block(item, kind, target, src[item]["received"],
                                                       draft="Thanks, the episode covers it at 15:42. What slows your team?")])
    w = runner.now_ist("2026-12-29T11:00:00+00:00")
    _approve_replies(a, w)
    community.send(a.root, a.name, now=w)
    community.send(a.root, a.name, now=w + timedelta(minutes=5))
    assert len(s.posts) == 1, [p[0] for p in s.posts]


# ---------- H2: ramp like for like ----------

def _fb(tmp_path):
    from test_ramp import published
    from helpers import activate_test_profile
    d = activate_test_profile(tmp_path)
    fb = d / "facebook"
    (fb / "board").mkdir(parents=True)
    (fb / "data").mkdir(parents=True)
    s = date(2027, 1, 4)
    published(fb, s)
    return fb, s


def _rows(fb, s, decision, views):
    lines = ["post_id,created_time,kind,length_s,permalink,snapshot,views,unique_views,engagements,video_view_time_s,comments,shares,reactions,pulled_at"]
    for i in range((decision - s).days):
        day = s + timedelta(days=i)
        age = (decision - day).days
        for snap, need, mult in (("D1", 1, 1.0), ("D7", 7, 2.0), ("D28", 28, 2.4)):
            if age >= need:
                lines.append(f"p{i},{day}T10:00:00+00:00,reel,30,,{snap},{views(i) * mult},,,,,,,")
    body = sorted(lines[1:], key=lambda r: (r.split(",")[1], r.split(",")[5]))
    (fb / "data" / "FB_posts.csv").write_text("\n".join([lines[0]] + body) + "\n")


def test_ramp_flat_views_climbs_to_16(tmp_path):
    fb, s = _fb(tmp_path)
    caps = []
    for wk in range(5, 13):
        d = s + timedelta(days=7 * wk)
        _rows(fb, s, d, lambda i: 50)
        caps.append(ramp.cap(fb, d))
    assert caps[0] >= 8 and caps[-1] == 16 and caps == sorted(caps), caps


def test_ramp_falling_views_drop_never_under_3(tmp_path):
    fb, s = _fb(tmp_path)
    d = s + timedelta(days=35)
    _rows(fb, s, d, lambda i: 100 if i < 28 else 20)
    assert ramp.cap(fb, d) == 4
    d = s + timedelta(days=70)
    _rows(fb, s, d, lambda i: max(1, 1000 // (2 ** (i // 7))))
    assert ramp.cap(fb, d) >= 3


# ---------- M1 strict Collab yes (V3: the exact word yes only; a conditional or any sentence grants nothing) ----------

@pytest.mark.parametrize("words,ok", [("yes", True), ("Yes", True), (" YES ", True), ("Yes, Jane confirmed on the call", False),
                                      ("haan", False), ("y", False), ("ok", False), ("sure", False), ("yes?", False),
                                      ("yes but later", False), ("haan maybe", False), ("yes, if he agrees", False),
                                      ("no, yes later", False), ("YES — not sure though", False), ("confirmed", False), ("", False)])
def test_collab_plain_yes_only(words, ok):
    assert fb_jobs.plain_yes(words) is ok, words


# ---------- M3 Publish at through the ramp ----------

def _ready(a, when):
    out = []
    for p in sorted((a.ig / "pack" / "2026-W53" / "2026-12-29").glob("post_*.md")):
        r = publisher.prepare(a.ig, p, None, when, strict_media=False, dry=True, jit=False)
        out.append((p.name, r.ok, r.reason[:60]))
    return out


def test_publish_at_and_free_slots_together_stay_inside_the_ramp(tmp_path):
    a = make_account(tmp_path)
    for n in range(1, 4):
        pack_post(a, "reel", n=n, publish_at=f"2026-12-29 {11 + 2 * n}:15")
    for n in range(4, 6):
        pack_post(a, "text", n=n)
    pack_post(a, "story", n=6, publish_at="2026-12-29 12:00")
    approve_all(a)
    res = _ready(a, t(9))
    day1 = []
    for p in sorted((a.ig / "pack" / "2026-W53" / "2026-12-29").glob("post_*.md")):
        r = publisher.prepare(a.ig, p, None, t(9), strict_media=False, dry=True, jit=False)
        if r.ok and r.payload["scheduled_at"].startswith("2026-12-29") and "Kind: story" not in p.read_text():
            day1.append(p.name)
    assert len(day1) <= 3, (day1, res)
    st = [x for x in res if x[0] == "post_6.md"][0]
    assert st[1], st                                      # the story has its own slot


def test_dry_run_publish_at_ramp_counts_queued_posts(tmp_path):
    a = make_account(tmp_path)
    for n in range(1, 6):
        pack_post(a, "reel", n=n, publish_at=f"2026-12-29 {10 + 2 * n}:15")
    approve_all(a)
    ok = [x for x in _ready(a, t(9)) if x[1]]
    assert len(ok) <= 3, ok


# ---------- M4 / M5: agents cannot write the logs, cannot fetch the platforms ----------

def test_fb_agent_deny_list(tmp_path):
    a = make_account(tmp_path)
    allow, deny = runner.allowed_tools(a, "fb-writer")
    d = deny if isinstance(deny, str) else ",".join(deny)
    for f in ("board/fb_api_log.csv", "board/fb_collab_log.csv", "board/fb_token.json", "board/published.csv", "community/sent.csv", "inputs"):
        assert f"Write(accounts/{a.name}/facebook/{f})" in d and f"Edit(accounts/{a.name}/facebook/{f})" in d, f
    for dom in ("facebook.com", "*.facebook.com", "instagram.com", "*.instagram.com", "linkedin.com", "*.linkedin.com", "fb.com"):
        assert f"WebFetch(domain:{dom})" in d, dom


def test_sandbox_reverts_an_agent_write_to_fb_logs(tmp_path):
    a = make_account(tmp_path)
    log = a.ig / "board" / "fb_collab_log.csv"
    fileio.append_row(log, ["time", "post", "sha256", "video_id", "page_id", "status", "note"], {"status": "sent", "sha256": "s", "page_id": "p"})
    snap = runner._walk(a)
    log.write_text("time,post,sha256,video_id,page_id,status,note\n")
    bad = runner.sandbox_verify(a, snap)
    assert bad and "sent" in log.read_text(), (bad, log.read_text())
