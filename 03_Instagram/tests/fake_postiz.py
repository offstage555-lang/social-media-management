"""A fake Postiz public API (no network) for tests: /integrations, /upload, /posts (GET, POST), /posts/{id} DELETE,
/find-slot/{id}. Paths are served under /api/public/v1 like a self-hosted Postiz. Records every call."""
from __future__ import annotations

import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PREFIX = "/api/public/v1"


class FakePostiz:
    def __init__(self, key: str = "FAKE_pz_key"):
        self.key = key
        self.calls: list[tuple[str, str]] = []
        self.uploads: list[dict] = []
        self.posts: dict[str, dict] = {}
        self.fail_next: list[int] = []          # HTTP codes to answer the next create-post calls with
        self.store_then_fail = False            # create the post, then answer 502 (a lost answer)
        self.hang_after_store = 0.0             # create the post, then wait this long before answering (kill the sender meanwhile)
        self.stored = threading.Event()
        self.integrations = [{"id": "ig-ch-1", "name": "OFFSTAGE", "identifier": "instagram", "picture": "", "disabled": False,
                              "profile": "offstage", "customer": None}]
        self.slot = "2026-12-22T13:30:00.000Z"
        self.media_host = "https://postiz.example.test"   # Postiz behind its public HTTPS address
        self.html_content = False                         # store captions as HTML (<p>..</p>), as some versions may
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

            def _auth(self):
                if self.headers.get("Authorization") != srv.key:
                    self._send(401, {"message": "Unauthorized"})
                    return False
                return True

            def do_GET(self):
                u = urllib.parse.urlparse(self.path)
                path = u.path[len(PREFIX):] if u.path.startswith(PREFIX) else u.path
                srv.calls.append(("GET", path))
                if u.path == "/" or not u.path.startswith(PREFIX):
                    return self._send(200, {"ok": True})
                if not self._auth():
                    return
                if path == "/integrations":
                    return self._send(200, srv.integrations)
                if path.startswith("/find-slot/"):
                    return self._send(200, {"date": srv.slot})
                if path == "/posts":
                    q = urllib.parse.parse_qs(u.query)
                    if "startDate" not in q or "endDate" not in q:
                        return self._send(400, {"message": "dates required"})
                    return self._send(200, {"posts": list(srv.posts.values()), "total": len(srv.posts)})
                self._send(404, {"message": "not found"})

            def do_POST(self):
                path = self.path[len(PREFIX):]
                srv.calls.append(("POST", path))
                if not self._auth():
                    return
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                if path == "/upload":
                    if b'name="file"' not in body or "multipart/form-data" not in self.headers.get("Content-Type", ""):
                        return self._send(400, {"message": "file required"})
                    n = len(srv.uploads) + 1
                    item = {"id": f"m{n}", "name": f"f{n}", "path": f"{srv.media_host}/uploads/f{n}.mp4", "status": "ready"}
                    srv.uploads.append(item)
                    return self._send(200, item)
                if path == "/posts":
                    if srv.fail_next:
                        return self._send(srv.fail_next.pop(0), {"message": "fake failure"})
                    req = json.loads(body)
                    out = []
                    for p in req["posts"]:
                        pid = f"p{len(srv.posts) + 1}"
                        c = p["value"][0]["content"]
                        c = "".join(f"<p>{x.replace('&', '&amp;')}</p>" for x in c.split("\n")) if srv.html_content else c
                        srv.posts[pid] = {"id": pid, "content": c, "publishDate": req["date"], "state": "QUEUE",
                                          "releaseURL": None, "error": None, "settings": p["settings"], "request": req,
                                          "integration": {"id": p["integration"]["id"], "providerIdentifier": "instagram"}}
                        out.append({"postId": pid, "integration": p["integration"]["id"]})
                    srv.stored.set()
                    if srv.hang_after_store:
                        import time as _t
                        _t.sleep(srv.hang_after_store)
                    if srv.store_then_fail:
                        srv.store_then_fail = False
                        return self._send(502, {"message": "bad gateway"})
                    return self._send(200, out)
                self._send(404, {"message": "not found"})

            def do_DELETE(self):
                path = self.path[len(PREFIX):]
                srv.calls.append(("DELETE", path))
                if not self._auth():
                    return
                pid = path.rsplit("/", 1)[-1]
                if srv.posts.pop(pid, None) is None:
                    return self._send(404, {"message": "gone"})
                self._send(200, {"id": pid})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}{PREFIX}"
        self.local = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def creates(self) -> int:
        return sum(1 for m, p in self.calls if m == "POST" and p == "/posts")

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
