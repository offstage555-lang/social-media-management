"""Regression tests from the independent check (/tmp/VERIFY_FB.md, 29 Dec 2026). Each asserts the SAFE behaviour."""
import json
import threading
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import PAGE, make_account
from fake_graph import FakeGraph
from fbtest import approve_all, pack_post, review
from fb import collab, community, fb_jobs, post_check, ramp, sender
from smm_core import approval, fileio, publisher, runner

GUEST_PAGE = "555666777888"
T = runner.now_ist("2026-12-29T12:00:00+00:00")


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    f = FakeGraph()
    yield f
    f.close()


# ---------- Collab permission: only a plain yes ----------

def _collab_q(tmp_path, g):
    from test_collab import collab_post, live
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    f = collab_post(a)
    approve_all(a)
    live(a, f)
    q = next(x for x in fb_jobs.owner_questions(a, T) if x["id"] != fb_jobs.AUTOSHARE_Q)
    return a, q


@pytest.mark.parametrize("words", ["ok, but let me ask him first", "done? not yet", "off the record: no", "yes, if he agrees"])
def test_collab_not_granted_by_unclear_words(tmp_path, g, words):
    a, q = _collab_q(tmp_path, g)
    with pytest.raises(ValueError):                  # V3: any text but the exact word is no decision
        fb_jobs.answer_question(a, q["id"], words, now=T)
    assert (collab.permissions(a.ig).get(GUEST_PAGE) or {}).get("status") != "granted"


# ---------- duplicates ----------

def test_two_approved_public_replies_to_one_comment_send_once(tmp_path, g):
    from test_community import block, drafts, setup
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=runner.now_ist("2026-12-29T09:00:00+00:00"))
    src = community.sources(a.ig)
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "comment_reply", "c1", src["c1"]["received"])])
    drafts(a, "FB_comment-drafts_2026-12-29_1915.md", [block("c1", "comment_reply", "c1", src["c1"]["received"],
                                                            draft="Thanks. The episode covers it at 15:42. What slows your team most?")])
    t = runner.now_ist("2026-12-29T20:00:00+00:00")
    for i in approval.pending(a.ig, None, t):
        if i["kind"] == "reply":
            approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
    community.send(a.root, a.name, now=t)
    assert len(g.posts_to("c1/comments")) <= 1


class _Flaky:
    """Creates the post, then answers 502 the first time (Meta did the work, the answer was lost)."""
    def __init__(self):
        self.feed_posts = 0
        srv = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", "0")))
                srv.feed_posts += 1
                code, body = (502, {"error": {"message": "bad gateway"}}) if srv.feed_posts == 1 else (200, {"id": f"{PAGE}_1"})
                b = json.dumps(body).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.host = f"127.0.0.1:{self.httpd.server_address[1]}"


def test_a_lost_answer_never_posts_twice(tmp_path, monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    fl = _Flaky()
    a = make_account(tmp_path, sender="api")
    (a.dir / ".env").write_text(f"FB_PAGE_ID={PAGE}\nFB_PAGE_ACCESS_TOKEN=FAKE_page_token\nFB_GRAPH_HOST={fl.host}\n")
    pack_post(a, "text")
    approve_all(a)
    sender.send_due(a.root, a.name, None, runner.now_ist("2026-12-29T10:00:00+00:00"))
    fl.httpd.shutdown()
    assert fl.feed_posts == 1, f"{fl.feed_posts} POSTs to /feed for one approved post"


# ---------- ramp ----------

def test_ramp_cap_is_feed_posts_not_any_kind(tmp_path):
    """Week 1 = 3 feed posts. Four reels without a story must not all get a day-1 slot."""
    a = make_account(tmp_path)
    fb = a.ig
    now = runner.now_ist("2027-01-04T07:00:00+00:00")
    taken, got = set(), []
    for _ in range(4):
        sl = publisher.next_slot(fb, now, "facebook", taken=set(taken))
        taken.add(sl.astimezone(publisher.TZ).isoformat()[:16])
        got.append(sl.date())
    assert got.count(got[0]) <= 3, f"{got.count(got[0])} feed slots on ramp day 1"


def test_publish_at_cannot_bypass_the_ramp(tmp_path):
    a = make_account(tmp_path)
    for n in range(1, 6):
        pack_post(a, "reel", n=n, publish_at=f"2026-12-29 {10 + 2 * n}:15")
    review(a)
    approve_all(a)
    ok = 0
    for p in sorted((a.ig / "pack" / "2026-W53" / "2026-12-29").glob("post_*.md")):
        r = publisher.prepare(a.ig, p, None, runner.now_ist("2026-12-29T09:00:00+00:00"), strict_media=False, dry=True, jit=False)
        ok += r.ok
    assert ok <= ramp.cap(a.ig, date(2026, 12, 29)) + post_check.STORY_SLOTS, f"{ok} reels ready on ramp day 1 (cap 3)"


def test_ramp_full_path_to_16(tmp_path):
    from test_ramp import posts, published
    from helpers import activate_test_profile
    d = activate_test_profile(tmp_path)
    fb = d / "facebook"
    (fb / "board").mkdir(parents=True)
    (fb / "data").mkdir(parents=True)
    s = date(2027, 1, 4)
    published(fb, s)
    rows = [(s + timedelta(days=i), 100) for i in range(0, 120)]
    posts(fb, rows)
    caps = [ramp.cap(fb, s + timedelta(days=x)) for x in (0, 13, 14, 27, 28, 34, 35, 42, 49, 56, 63, 70, 77, 90)]
    assert caps[:5] == [3, 3, 6, 6, 6] and caps[-1] == 16 and max(caps) <= 16 and caps == sorted(caps), caps


def test_ramp_start_ignores_agent_written_log(tmp_path):
    """fb_api_log.csv is not in the runner's PROTECTED list: an agent row there must not move the ramp start."""
    from smm_core import runner as R
    a = make_account(tmp_path)
    fileio.append_row(a.ig / "board" / "fb_api_log.csv", sender.LOG_FIELDS,
                      {"time": "2026-10-01T10:00:00+00:00", "path": "pack/x/y/post_1.md", "sha256": "x", "kind": "reel",
                       "scheduled_at": "2026-10-01T11:15:00+00:00", "status": "sent", "mode": ""})
    protected = any("fb_api_log" in p for p in R.protected(a))
    assert protected or ramp.cap(a.ig, date(2026, 12, 29)) == 3, ramp.explain(a.ig, date(2026, 12, 29))


# ---------- sleep guard (D-31) on the Postiz path ----------

def test_sleep_guard_holds_a_facebook_post_when_no_keep_awake_runs(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_SLEEP_GUARD", "on")
    monkeypatch.setenv("SMM_HORIZON_MIN", "90")
    a = make_account(tmp_path)
    p = pack_post(a, "reel", publish_at="2026-12-29 11:25")
    approve_all(a)
    (a.dir / "board").mkdir(parents=True, exist_ok=True)
    (a.dir / "board" / "sleep_guard.json").write_text(json.dumps({"pid": 999999, "until": "2026-12-29T23:00:00+00:00"}))   # dead
    r = publisher.prepare(a.ig, p, None, runner.now_ist("2026-12-29T10:00:00+00:00"), strict_media=False)
    assert not r.ok and "waiting" in r.reason, r.reason


def test_agent_clearing_fb_api_log_does_not_resend(tmp_path, g):
    a = make_account(tmp_path, sender="api")
    (a.dir / ".env").write_text(g.env_lines())
    pack_post(a, "text")
    approve_all(a)
    sender.send_due(a.root, a.name, None, runner.now_ist("2026-12-29T10:00:00+00:00"))
    (a.ig / "board" / "fb_api_log.csv").unlink()            # not PROTECTED: an agent's Write could do this
    sender.send_due(a.root, a.name, None, runner.now_ist("2026-12-29T10:05:00+00:00"))
    assert len(g.posts_to(f"{PAGE}/feed")) == 1


def test_agent_clearing_collab_log_does_not_reinvite(tmp_path, g):
    a, q = _collab_q(tmp_path, g)
    fb_jobs.answer_question(a, q["id"], "yes", now=T)
    collab.send_due(a.root, a.name, now=T)
    (a.ig / "board" / "fb_collab_log.csv").unlink()
    collab.send_due(a.root, a.name, now=T)
    assert len([c for c in g.sent if c["path"].endswith("/collaborators")]) == 1


def test_story_reusing_a_published_reel_file_is_refused(tmp_path, g):
    """FF-05: media used in a published post cannot be a story."""
    a = make_account(tmp_path, sender="api")
    (a.dir / ".env").write_text(g.env_lines())
    pack_post(a, "reel", n=1, name="same.mp4", publish_at="2026-12-29 10:30")
    approve_all(a)
    sender.send_due(a.root, a.name, None, runner.now_ist("2026-12-29T10:00:00+00:00"))
    pack_post(a, "story", n=2, name="same.mp4", publish_at="2026-12-29 12:00")
    pend = [i for i in approval.pending(a.ig, None, runner.now_ist("2026-12-29T10:05:00+00:00")) if i["path"].endswith("post_2.md")]
    assert not pend or not pend[0].get("ready")


def test_ramp_holds_when_every_post_performs_the_same(tmp_path):
    """Collector rows: one row per post AND snapshot (D1, D7, D28). Every post: D1 50 views, D7 100, D28 120.
    Performance is flat, so the ramp must not go down at the first decision (day 35)."""
    from test_ramp import published
    from helpers import activate_test_profile
    d = activate_test_profile(tmp_path)
    fb = d / "facebook"
    (fb / "board").mkdir(parents=True)
    (fb / "data").mkdir(parents=True)
    s = date(2027, 1, 4)
    published(fb, s)
    decision = s + timedelta(days=35)
    lines = ["post_id,created_time,kind,length_s,permalink,snapshot,views,unique_views,engagements,video_view_time_s,comments,shares,reactions,pulled_at"]
    for i in range(35):
        day = s + timedelta(days=i)
        age = (decision - day).days
        for snap, need, v in (("D1", 1, 50), ("D7", 7, 100), ("D28", 28, 120)):
            if age >= need:
                lines.append(f"p{i},{day}T10:00:00+00:00,reel,30,,{snap},{v},,,,,,,")
    rows = sorted(lines[1:], key=lambda r: (r.split(",")[1], r.split(",")[5]))
    (fb / "data" / "FB_posts.csv").write_text("\n".join([lines[0]] + rows) + "\n")
    assert ramp.cap(fb, decision) >= 6, ramp.explain(fb, decision)


def test_agents_never_fetch_facebook_or_instagram_pages():
    """VERIFY_FB M5: like LinkedIn (D-30), facebook.com and instagram.com are denied to every agent run and session."""
    from smm_core import platforms, skillfinder
    deny = platforms.no_fetch()
    for d in ("facebook.com", "www.facebook.com", "*.facebook.com", "fb.com", "instagram.com", "*.instagram.com"):
        assert f"WebFetch(domain:{d})" in deny
        assert f"WebFetch(domain:{d})" in skillfinder.session_deny()
