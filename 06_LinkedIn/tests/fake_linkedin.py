"""A minimal fake LinkedIn REST API (/rest/...) for the LinkedIn tests (no network). Checks the versioned headers on every
call (Linkedin-Version YYYYMM, X-Restli-Protocol-Version 2.0.0, a Bearer token), knows which token belongs to which
author, and serves: posts (create with x-restli-id, list by author), images / documents / videos initializeUpload, the
upload PUTs (ETags), videos finalizeUpload, socialActions comments (list, create), organizationalEntityShareStatistics,
networkSizes and memberCreatorPostAnalytics. Faults: `fail_next` = a list of (path prefix, kind) where kind is "500",
"drop" (the post is made, then the connection is cut: a lost answer), "403" or "429"."""
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeLinkedIn:
    def __init__(self, member="urn:li:person:abc123", org="urn:li:organization:12345678",
                 member_token="FAKE_member", org_token="FAKE_org"):
        self.member, self.org = member, org
        self.tokens = {member_token: member, org_token: org}
        self.calls, self.posts, self.comments, self.uploads, self.fail_next = [], [], {}, {}, []
        self.bad_headers = []
        self.clock_ms = None                       # createdAt of new posts (tests set the simulated time); else now
        srv = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _send(self, code, body=None, headers=None):
                b = json.dumps(body if body is not None else {}).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(b)

            def _who(self):
                tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ")
                return srv.tokens.get(tok)

            def _check(self, path):
                if path.startswith("/upload/"):
                    return True
                v = self.headers.get("Linkedin-Version") or ""
                if not (v.isdigit() and len(v) == 6) or self.headers.get("X-Restli-Protocol-Version") != "2.0.0":
                    srv.bad_headers.append(path)
                    self._send(400, {"message": "missing version header"})
                    return False
                if not self._who():
                    self._send(401, {"message": "invalid_token"})
                    return False
                return True

            def _fault(self, path, method="POST"):
                for i, (pre, kind) in enumerate(srv.fail_next):
                    if path.startswith(pre) and (method == "POST" or kind != "drop"):
                        del srv.fail_next[i]
                        return kind
                return ""

            def do_GET(self):
                u = urllib.parse.urlparse(self.path)
                path, q = u.path.removeprefix("/rest"), dict(urllib.parse.parse_qsl(u.query))
                srv.calls.append(("GET", path, q, self._who()))
                if not self._check(path):
                    return
                f = self._fault(path, "GET")
                if f in ("500", "403", "429"):
                    return self._send(int(f), {"message": f"fault {f}"})
                if path == "/posts":
                    if self._who() != srv.org or q.get("author") != srv.org:
                        return self._send(403, {"message": "member posts are not readable (r_member_social)"})
                    els = [p for p in srv.posts if p["author"] == q.get("author")]
                    start = int(q.get("start", 0))
                    return self._send(200, {"elements": els[start:start + int(q.get("count", 50))], "paging": {"total": len(els)}})
                if path.startswith("/socialActions/") and path.endswith("/comments"):
                    urn = urllib.parse.unquote(path.split("/")[2])
                    return self._send(200, {"elements": srv.comments.get(urn, [])})
                if path == "/organizationalEntityShareStatistics":
                    return self._send(200, {"elements": [{"totalShareStatistics": {"impressionCount": 1200, "uniqueImpressionsCount": 900,
                                                                                  "clickCount": 30, "likeCount": 40, "commentCount": 6, "shareCount": 3}}]})
                if path.startswith("/networkSizes/"):
                    return self._send(200, {"firstDegreeSize": 321})
                if path == "/memberCreatorPostAnalytics":
                    return self._send(200, {"elements": [{"count": 777}]})
                self._send(404, {"message": "not found"})

            def do_PUT(self):
                path = urllib.parse.urlparse(self.path).path
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                srv.calls.append(("PUT", path, len(body), None))
                srv.uploads[path] = srv.uploads.get(path, 0) + len(body)
                self._send(201, {}, {"ETag": f"etag-{len(srv.uploads)}-{len(body)}"})

            def do_POST(self):
                u = urllib.parse.urlparse(self.path)
                path, q = u.path.removeprefix("/rest"), dict(urllib.parse.parse_qsl(u.query))
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or b"{}")
                who = self._who()
                srv.calls.append(("POST", path + (f"?action={q['action']}" if "action" in q else ""), body, who))
                if not self._check(path):
                    return
                f = self._fault(path)
                if f in ("500", "403", "429"):
                    return self._send(int(f), {"message": f"fault {f}"})
                if path in ("/images", "/documents", "/videos") and q.get("action") == "initializeUpload":
                    owner = body["initializeUploadRequest"]["owner"]
                    if owner != who:
                        return self._send(403, {"message": "owner is not the token's author"})
                    n = len(srv.calls)
                    kind = path.strip("/")[:-1]
                    v = {kind: f"urn:li:{kind}:F{n}", "uploadUrl": f"http://x/upload/{kind}/{n}"}
                    if kind == "video":
                        size = body["initializeUploadRequest"]["fileSizeBytes"]
                        parts, step = [], 4 * 1024 * 1024
                        for a in range(0, size, step):
                            parts.append({"uploadUrl": f"http://x/upload/video/{n}/{a}", "firstByte": a, "lastByte": min(size, a + step) - 1})
                        v = {"video": f"urn:li:video:F{n}", "uploadInstructions": parts, "uploadToken": "tok"}
                    return self._send(200, {"value": v})
                if path == "/videos" and q.get("action") == "finalizeUpload":
                    return self._send(200, {})
                if path == "/posts":
                    if body.get("author") != who:
                        return self._send(403, {"message": "author is not the token's member or organization"})
                    urn = f"urn:li:share:{7000 + len(srv.posts)}"
                    srv.posts.append({**body, "id": urn, "createdAt": (srv.clock_ms or int(__import__("time").time() * 1000)) + len(srv.posts)})
                    if f == "drop":
                        self.close_connection = True
                        self.connection.shutdown(2)
                        return
                    return self._send(201, {}, {"x-restli-id": urn})
                if path.startswith("/socialActions/") and path.endswith("/comments"):
                    urn = urllib.parse.unquote(path.split("/")[2])
                    if body.get("actor") != who:
                        return self._send(403, {"message": "actor is not the token's author"})
                    c = {"id": f"c{len(srv.calls)}", "actor": who, "message": body.get("message", {}), "parentComment": body.get("parentComment")}
                    srv.comments.setdefault(urn, []).append(c)
                    if f == "drop":
                        self.close_connection = True
                        self.connection.shutdown(2)
                        return
                    return self._send(201, {}, {"x-restli-id": c["id"]})
                self._send(404, {"message": "not found"})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.host = f"127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def env(self) -> str:
        return f"LI_API_HOST={self.host}\n"

    def posts_by(self, urn):
        return [p for p in self.posts if p["author"] == urn]

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
