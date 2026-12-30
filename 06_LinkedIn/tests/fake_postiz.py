"""A minimal fake Postiz public API for the LinkedIn tests (no network): /integrations, /upload, /posts (GET, POST),
DELETE /posts/{id}, /find-slot/{id}, under /api/public/v1. Records every call and every created post's settings."""
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PREFIX = "/api/public/v1"


class FakePostiz:
    def __init__(self, key="FAKE_pz"):
        self.key, self.calls, self.uploads, self.posts = key, [], [], {}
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

            def _path(self):
                u = urllib.parse.urlparse(self.path)
                return u, (u.path[len(PREFIX):] if u.path.startswith(PREFIX) else u.path)

            def do_GET(self):
                u, path = self._path()
                srv.calls.append(("GET", path))
                if self.headers.get("Authorization") != srv.key:
                    return self._send(401, {"message": "Unauthorized"})
                if path == "/integrations":
                    return self._send(200, [{"id": "li-host-ch", "name": "Alex Rivera", "identifier": "linkedin", "disabled": False}, {"id": "li-page-ch", "name": "Testcast", "identifier": "linkedin-page", "disabled": False}])
                if path.startswith("/find-slot/"):
                    return self._send(200, {"date": "2026-12-30T13:00:00.000Z"})
                if path == "/posts":
                    return self._send(200, {"posts": list(srv.posts.values())})
                self._send(404, {"message": "not found"})

            def do_POST(self):
                u, path = self._path()
                srv.calls.append(("POST", path))
                if self.headers.get("Authorization") != srv.key:
                    return self._send(401, {"message": "Unauthorized"})
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                if path == "/upload":
                    n = len(srv.uploads) + 1
                    item = {"id": f"m{n}", "path": f"https://postiz.example.test/uploads/f{n}"}
                    srv.uploads.append(item)
                    return self._send(200, item)
                if path == "/posts":
                    req = json.loads(body)
                    out = []
                    for p in req["posts"]:
                        pid = f"p{len(srv.posts) + 1}"
                        srv.posts[pid] = {"id": pid, "content": p["value"][0]["content"], "thread": [v["content"] for v in p["value"][1:]], "publishDate": req["date"], "state": "QUEUE",
                                          "settings": p["settings"], "image": p["value"][0]["image"], "request": req,
                                          "integration": {"id": p["integration"]["id"], "providerIdentifier": p["settings"].get("__type", "")}}
                        out.append({"postId": pid, "integration": p["integration"]["id"]})
                    return self._send(200, out)
                self._send(404, {"message": "not found"})

            def do_DELETE(self):
                u, path = self._path()
                srv.calls.append(("DELETE", path))
                pid = path.rsplit("/", 1)[-1]
                if srv.posts.pop(pid, None) is None:
                    return self._send(404, {"message": "gone"})
                self._send(200, {"id": pid})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}{PREFIX}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
