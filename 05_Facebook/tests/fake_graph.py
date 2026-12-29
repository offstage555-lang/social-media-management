"""A minimal fake Meta Graph API for the Facebook tests (no network): the Page, Insights, published posts, comments,
Messenger conversations, replies, feed/photos/videos/reels/stories publishing, the Reels rupload host, Collab invites
and debug_token. Records every call (method, path, query, body, auth header). Errors can be injected per path."""
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = "100200300400"


class FakeGraph:
    def __init__(self, page: str = PAGE, token: str = "FAKE_page_token"):
        self.page, self.token = page, token
        self.calls: list[dict] = []
        self.posts: list[dict] = []           # published posts the Page has: {id, created_time, permalink_url, ...}
        self.comments: dict[str, list] = {}   # post id -> comments
        self.conversations: list[dict] = []
        self.sent: list[dict] = []            # POSTs that send or publish
        self.labels: list[str] = []           # objects given the AI label after they were made
        self.fail: dict[str, dict] = {}       # path -> error body (once per entry: {"error": {...}, "times": n})
        self.bad_metrics: set[str] = set()
        self.n = 0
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

            def _parts(self):
                u = urllib.parse.urlparse(self.path)
                q = {k: v[-1] for k, v in urllib.parse.parse_qs(u.query).items()}
                p = u.path
                import re
                if re.match(r"^/v\d+\.\d+/", p):
                    p = "/" + p.split("/", 2)[2]
                return p, q

            def _auth_ok(self, q):
                h = self.headers.get("Authorization", "")
                return h in (f"Bearer {srv.token}", f"OAuth {srv.token}") or "access_token" in q

            def _injected(self, path):
                f = srv.fail.get(path)
                if f and f.get("times", 1) > 0:
                    f["times"] = f.get("times", 1) - 1
                    self._send(f.get("http", 400), {"error": f["error"]})
                    return True
                return False

            def do_GET(self):
                path, q = self._parts()
                srv.calls.append({"m": "GET", "path": path, "q": q, "auth": self.headers.get("Authorization", "")})
                if not self._auth_ok(q):
                    return self._send(400, {"error": {"message": "Invalid OAuth access token", "code": 190}})
                if self._injected(path):
                    return
                seg = path.strip("/").split("/")
                if path == "/debug_token":
                    return self._send(200, {"data": {"is_valid": True, "expires_at": 0, "scopes": ["pages_show_list", "pages_manage_posts",
                                        "pages_read_engagement", "pages_manage_engagement", "pages_read_user_content", "read_insights"]}})
                if seg == [srv.page]:
                    return self._send(200, {"id": srv.page, "name": "Testcast", "category": "Podcast", "about": "B2B talks",
                                            "link": "https://example.test", "followers_count": 120})
                if len(seg) == 2 and seg[1] == "insights":
                    ms = q.get("metric", "").split(",")
                    if any(m in srv.bad_metrics for m in ms):
                        return self._send(400, {"error": {"message": "(#100) The value must be a valid insights metric", "code": 100}})
                    return self._send(200, {"data": [{"name": m, "period": q.get("period", "lifetime"), "values": [{"value": 100 + i}]}
                                                     for i, m in enumerate(ms)]})
                if seg == [srv.page, "published_posts"]:
                    return self._send(200, {"data": srv.posts, "paging": {}})
                if len(seg) == 2 and seg[1] == "comments":
                    return self._send(200, {"data": srv.comments.get(seg[0], []), "paging": {}})
                if seg == [srv.page, "conversations"]:
                    return self._send(200, {"data": srv.conversations, "paging": {}})
                if len(seg) == 1:
                    return self._send(200, {"id": seg[0], "shares": {"count": 3}, "comments": {"summary": {"total_count": 2}},
                                            "reactions": {"summary": {"total_count": 7}}})
                self._send(404, {"error": {"message": "unknown path", "code": 803}})

            def do_POST(self):
                path, q = self._parts()
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                ctype = self.headers.get("Content-Type", "")
                try:
                    data = json.loads(body) if ctype.startswith("application/json") and body else {}
                except ValueError:
                    data = {}
                if ctype.startswith("multipart/"):
                    data = {"_multipart": True, "_bytes": len(body), **{k: v for k, v in q.items()}}
                    for part in body.split(b"--"):
                        if b'name="' in part and b"filename=" not in part:
                            try:
                                k = part.split(b'name="', 1)[1].split(b'"', 1)[0].decode()
                                v = part.split(b"\r\n\r\n", 1)[1].rsplit(b"\r\n", 1)[0].decode()
                                data[k] = v
                            except (IndexError, UnicodeDecodeError):
                                pass
                rec = {"m": "POST", "path": path, "q": q, "body": data, "auth": self.headers.get("Authorization", "")}
                srv.calls.append(rec)
                if not self._auth_ok(q):
                    return self._send(400, {"error": {"message": "Invalid OAuth access token", "code": 190}})
                if self._injected(path):
                    return
                srv.n += 1
                nid = f"9{srv.n:08d}"
                seg = path.strip("/").split("/")
                if len(seg) == 1 and "is_ai_generated" in data:          # the AI label on a made post (L1)
                    srv.labels.append(seg[0])
                    return self._send(200, {"success": True})
                if seg[0] == "video-upload":
                    srv.sent.append(rec)
                    return self._send(200, {"success": True})
                if len(seg) == 2 and seg[1] in ("video_reels", "video_stories") and q.get("upload_phase") == "start":
                    return self._send(200, {"video_id": nid, "upload_url": f"https://rupload.test/{nid}"})
                if len(seg) == 2 and seg[1] in ("video_reels", "video_stories") and q.get("upload_phase") == "finish":
                    srv.sent.append(rec)
                    return self._send(200, {"success": True, "post_id": f"{srv.page}_{nid}"})
                if len(seg) == 2 and seg[1] == "photos" and str(data.get("published", "")).lower() == "false" and "scheduled_publish_time" not in data:
                    return self._send(200, {"id": nid})
                srv.sent.append(rec)
                if len(seg) == 2 and seg[1] in ("feed", "photos", "videos", "photo_stories"):
                    return self._send(200, {"id": f"{srv.page}_{nid}" if seg[1] == "feed" else nid})
                if len(seg) == 2 and seg[1] == "messages":
                    return self._send(200, {"recipient_id": "u", "message_id": f"m_{nid}"})
                if len(seg) == 2 and seg[1] == "comments":
                    return self._send(200, {"id": f"{seg[0]}_{nid}"})
                if len(seg) == 2 and seg[1] == "collaborators":
                    return self._send(200, {"success": True})
                self._send(404, {"error": {"message": "unknown path", "code": 803}})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.host = f"127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def env_lines(self) -> str:
        return f"FB_PAGE_ID={self.page}\nFB_PAGE_ACCESS_TOKEN={self.token}\nFB_GRAPH_HOST={self.host}\n"

    def posts_to(self, suffix: str) -> list[dict]:
        return [c for c in self.sent if c["path"].endswith(suffix)]

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
