"""D-18: collect comments and DMs, check drafts, send only the exact approved text, once, inside Meta's windows.
A local fake Graph API; no network, no real token."""
import csv
import json
import threading
import urllib.parse
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from smm import approval, community, runner

NOW = datetime.now(timezone.utc)


def iso(h):
    return (NOW - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%S+0000")


class Fake(BaseHTTPRequestHandler):
    posts: list = []

    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        parts = u.path.strip("/").split("/")[1:]
        if parts == ["42", "media"]:
            return self._send({"data": [{"id": "m1", "timestamp": iso(30), "comments_count": 2}]})
        if parts == ["m1", "comments"]:
            return self._send({"data": [{"id": "c1", "text": "How do banks check operators?", "timestamp": iso(2), "from": {"id": "u9"}},
                                        {"id": "c2", "text": "our own reply", "timestamp": iso(1), "from": {"id": "42"}}]})
        if parts == ["42", "conversations"]:
            return self._send({"data": [{"id": "t1", "messages": {"data": [
                {"id": "d1", "message": "Can we talk about a partnership?", "from": {"id": "igsid7"}, "created_time": iso(3)},
                {"id": "d0", "message": "hello from us", "from": {"id": "42"}, "created_time": iso(4)}]}}]})
        return self._send({"error": {"message": "unknown"}}, 404)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        Fake.posts.append((u.path, dict(urllib.parse.parse_qsl(u.query)), body))
        return self._send({"id": f"sent{len(Fake.posts)}"})


@pytest.fixture
def graph(monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("IG_GRAPH_SCHEME", "http")
    Fake.posts = []
    yield f"127.0.0.1:{srv.server_port}"
    srv.shutdown()


@pytest.fixture
def acc(tmp_path, monkeypatch, graph):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    (a.dir / ".env").write_text(f"IG_USER_ID=42\nIG_ACCESS_TOKEN=FAKE\nIG_GRAPH_HOST={graph}\nIG_API_VERSION=v1\n")
    return a


SEEN = {"c1": ("comment", "c1", 2), "d1": ("dm", "igsid7", 3), "c5": ("comment", "c5", 2)}


def drafts(a, items):
    rows = "".join(f"{i},{s},{tg},{iso(h)},th,text\n" for i, (s, tg, h) in SEEN.items())
    (a.ig / "community" / "items_seen.csv").write_text("item,source,target,received,thread,text\n" + rows)
    f = a.ig / "community" / "IG_comment-drafts_x_1000.md"
    f.write_text("\n\n".join(
        f"## item {i}\nkind: {k}\ntarget: {t}\nreceived: {r}\nlabel: question\ntemplate: T-01\ndraft: {d}" for i, k, t, r, d in items) + "\n")
    return f


def test_collect_writes_new_comments_and_dms_once(acc):
    r = community.collect(acc.root, acc.name)
    assert r["new_comments"] == 1 and r["new_dms"] == 1
    c = list(csv.DictReader((acc.ig / "community" / "comments_new.csv").open()))
    d = list(csv.DictReader((acc.ig / "community" / "dms_new.csv").open()))
    assert [x["comment_id"] for x in c] == ["c1"] and d[0]["from_id"] == "igsid7"
    assert community.collect(acc.root, acc.name)["new_comments"] == 0          # seen IDs are not added twice
    assert community.new_items(acc.ig) == {"comments": 1, "dms": 1, "crisis": 0}
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Thanks, good question. What market are you in?")])
    assert community.new_items(acc.ig)["comments"] == 0                          # handled once drafted


def test_check_item_rules():
    ok = {"item": "c", "kind": "dm", "target": "x", "label": "question", "template": "T-1", "draft": "Thanks for asking. Which market?"}
    assert community.check_item(ok) == []
    assert community.check_item(dict(ok, draft="See www.offstage.com"))
    assert community.check_item(dict(ok, draft="Price is $500"))
    assert community.check_item(dict(ok, template=""))
    assert community.check_item(dict(ok, label="sensitive"))
    assert community.check_item(dict(ok, draft="Try our free spins"), niche="igaming")


def test_windows():
    d = {"kind": "dm", "received": (NOW - timedelta(hours=25)).isoformat()}
    assert community.window_closed(d, NOW)
    assert not community.window_closed(dict(d, kind="private_reply"), NOW)
    assert community.window_closed(dict(d, kind="private_reply", received=(NOW - timedelta(days=8)).isoformat()), NOW)
    assert not community.window_closed(dict(d, kind="comment_reply"), NOW)


def _approve_all(a):
    for i in approval.pending(a.ig, None):
        if i["kind"] == "reply":
            approval.decide(a.ig, i["id"], "yes", by="test")


def test_send_exact_approved_text_once_and_log_without_text(acc):
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?"),
                 ("c1", "private_reply", "c1", iso(2), "Thanks, sending you the episode details here."),
                 ("d1", "dm", "igsid7", iso(3), "Happy to talk. What do you have in mind?"),
                 ("c9", "comment_reply", "c9", iso(2), "Not approved, never sent")])
    assert all("c9" not in i["path"] for i in approval.pending(acc.ig, None))     # not a collected item: never listed
    for i in approval.pending(acc.ig, None):
        approval.decide(acc.ig, i["id"], "yes", by="test")
    r = community.send(acc.root, acc.name)
    assert r["sent"] == 3 and not r["failed"], r
    paths = [p for p, _, _ in Fake.posts]
    assert paths.count("/v1/42/messages") == 2 and "/v1/c1/replies" in paths
    q, b = next((q, b) for p, q, b in Fake.posts if p.endswith("/replies"))
    assert b["message"] == "Good question, which market are you in?"            # in the POST body, never the URL
    assert "message" not in q and "access_token" not in q                        # token in the Authorization header
    dm = next(b for p, _, b in Fake.posts if b.get("recipient", {}).get("id") == "igsid7")
    assert dm["message"]["text"] == "Happy to talk. What do you have in mind?"
    pr = next(b for p, _, b in Fake.posts if "comment_id" in b.get("recipient", {}))
    assert pr["recipient"]["comment_id"] == "c1"
    log = (acc.ig / "community" / "sent.csv").read_text()
    assert "Happy to talk" not in log and "Good question" not in log
    assert community.send(acc.root, acc.name)["sent"] == 0                       # never twice
    assert len(Fake.posts) == 3


def test_changed_draft_after_yes_is_not_sent(acc):
    f = drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market?")])
    _approve_all(acc)
    f.write_text(f.read_text().replace("which market", "buy now"))
    r = community.send(acc.root, acc.name)
    assert r["sent"] == 0 and "changed after the yes" in r["skipped"][0] and not Fake.posts


def test_dm_outside_24h_is_not_sent(acc, monkeypatch):
    drafts(acc, [("d1", "dm", "igsid7", iso(3), "Happy to talk. What do you have in mind?")])
    _approve_all(acc)
    r = community.send(acc.root, acc.name, now=NOW + timedelta(hours=22))
    assert r["sent"] == 0 and "window closed" in r["skipped"][0]


def test_dry_run_and_pause_send_nothing(acc):
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market?")])
    _approve_all(acc)
    assert community.send(acc.root, acc.name, dry_run=True)["sent"] == 1
    assert not Fake.posts and (acc.ig / "community" / "sent_dryrun.csv").exists()
    (acc.board / "PAUSE").write_text("x")
    assert community.send(acc.root, acc.name)["sent"] == 0 and not Fake.posts


def test_crisis_comment_counts(acc):
    (acc.ig / "community" / "comments_new.csv").write_text("comment_id,media_id,text,timestamp\nc5,m1,This is a scam and fraud,2026-12-21T03:00:00+0000\n")
    assert community.new_items(acc.ig)["crisis"] == 1


def test_buffer_style_retry_after_a_failed_send(acc, monkeypatch):
    """Verify B3 (replies): a 'failed' send is retried next run; a 'sending' with no result is never resent."""
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market?")])
    _approve_all(acc)
    real = community._call
    monkeypatch.setattr(community, "_call", lambda *a, **k: {"error": "HTTP 500 code 1 temporary"})
    r = community.send(acc.root, acc.name)
    assert r["sent"] == 0 and r["failed"]
    monkeypatch.setattr(community, "_call", real)
    assert community.send(acc.root, acc.name)["sent"] == 1
    assert community.send(acc.root, acc.name)["sent"] == 0


def test_one_approved_reply_per_comment(acc):
    """VERIFY_FB M2 parity: two approved public replies to the same comment (a redraft in a new file) send only one."""
    drafts(acc, [("c1", "comment_reply", "c1", iso(2), "Good question, which market are you in?")])
    f2 = acc.ig / "community" / "IG_comment-drafts_x_1100.md"
    f2.write_text(f"## item c1\nkind: comment_reply\ntarget: c1\nreceived: {iso(2)}\nlabel: question\ntemplate: T-01\ndraft: Which market are you in?\n")
    _approve_all(acc)
    r = community.send(acc.root, acc.name)
    assert r["sent"] == 1, r
    assert [p for p, _, _ in Fake.posts].count("/v1/c1/replies") == 1
    assert community.send(acc.root, acc.name)["sent"] == 0
