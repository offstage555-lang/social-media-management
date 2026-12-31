"""One Meta Graph API client for the Facebook team (platform.json hook "api"): Page insights, posts, comments,
Messenger, the Graph API fallback sender and Collab invites. Official API only (FC-04); never a scraper.

- The Page access token (FB_PAGE_ACCESS_TOKEN, from accounts/<a>/.env) goes in the Authorization header, never in a URL;
  appsecret_proof is added when FACEBOOK_APP_SECRET is set (the same Meta app as Instagram, D-01).
- POST bodies are JSON (a reply's text is never in a query string); media uploads are multipart (graph-video host for
  /videos) or the Reels resumable upload (rupload host) with the file bytes in the body.
- Retries: a GET is retried twice (network errors, timeouts, HTTP 5xx) with backoff. A POST is NEVER retried blindly
  (VERIFY_FB H1): Meta may have made the post before the answer was lost; the caller records it as unsure and looks it up
  before any new try (sender.lookup, community.lookup_reply), so one yes is at most one post or reply. Rate limits (codes 4, 17, 32, 613, 80001..80006,
  HTTP 429) come back with "rate_limited": True; callers stop and keep their state.
- SMM_OFFLINE=1: no network at all (every call returns {"error": "offline ..."}). Errors never contain the token.
Hosts: FB_GRAPH_HOST (default graph.facebook.com; tests point it at a local fake, then every host is that one),
FB_API_VERSION (default v26.0), FB_GRAPH_SCHEME in the process environment (tests: http).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

RATE_CODES = {4, 17, 32, 613, 80001, 80002, 80003, 80004, 80005, 80006}
TOKEN_KEY, PAGE_KEY = "FB_PAGE_ACCESS_TOKEN", "FB_PAGE_ID"


def offline() -> bool:
    return os.environ.get("SMM_OFFLINE") == "1"


def host(env: dict, kind: str = "graph") -> str:
    h = env.get("FB_GRAPH_HOST") or ""
    if h:
        return h                                           # a test fake: every host is that one
    return {"graph": "graph.facebook.com", "video": "graph-video.facebook.com", "rupload": "rupload.facebook.com"}[kind]


def base(env: dict, kind: str = "graph") -> str:
    scheme = os.environ.get("FB_GRAPH_SCHEME", "https")
    ver = env.get("FB_API_VERSION", "v26.0")
    return f"{scheme}://{host(env, kind)}" + (f"/{ver}" if ver and kind != "rupload" else "")


def _proof(env: dict) -> dict:
    sec, tok = env.get("FACEBOOK_APP_SECRET", ""), env.get(TOKEN_KEY, "")
    if sec and tok and not sec.lower().startswith(("fake", "test")):
        return {"appsecret_proof": hmac.new(sec.encode(), tok.encode(), hashlib.sha256).hexdigest()}
    return {}


def token_dead(msg: str) -> bool:
    import re
    return bool(re.search(r"code 190\b|OAuthException.*(expired|invalid)|session has expired|Error validating access token", msg or "", re.I))


def _sleep(attempt: int) -> None:
    time.sleep(float(os.environ.get("SMM_GRAPH_BACKOFF", "1.0")) * (2 ** attempt) * (0.5 + random.random()))


def _request(env: dict, method: str, url: str, data: bytes | None, headers: dict, retries: int, timeout: int) -> dict:
    tok = env.get(TOKEN_KEY, "")
    attempt = 0
    while True:
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            from smm_core import fileio as _fio
            if _fio.net_refused(url):          # round 8: a time override never reaches the real platform
                raise urllib.error.URLError(_fio.net_refused(url))
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                return json.loads(raw or b"{}") if raw.strip()[:1] in (b"{", b"[") else {"raw": raw.decode("utf-8", "replace")[:200]}
        except urllib.error.HTTPError as e:
            try:
                err = json.load(e).get("error", {})
            except Exception:
                err = {}
            code, msg = err.get("code", ""), str(err.get("message", ""))
            rate = e.code == 429 or (isinstance(code, int) and code in RATE_CODES)
            if e.code >= 500 and attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            out = {"error": f"HTTP {e.code} code {code} {msg}".strip(), "http": e.code, "code": code, "rate_limited": rate,
                   "subcode": err.get("error_subcode", ""), "transient": bool(err.get("is_transient")) or code in TRANSIENT_CODES
                   or err.get("error_subcode") == 99}
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            out = {"error": f"network: {e.__class__.__name__}", "network": True}
        if tok:
            out["error"] = out["error"].replace(tok, "***")
        return out


def call(env: dict, method: str, path: str, params: dict | None = None, body: dict | None = None, retries: int | None = None,
         timeout: int = 60, kind: str = "graph") -> dict:
    """One Graph call. Returns the JSON answer or {"error": ..., "code", "http", "rate_limited", "unsure"}. unsure: a POST
    whose answer was lost (network, timeout, HTTP 5xx): it may have been done; never resent without a lookup."""
    if retries is None:
        retries = 2 if method == "GET" else 0
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    q = dict(params or {}, **_proof(env))
    url = f"{base(env, kind)}/{path.lstrip('/')}" + ("?" + urllib.parse.urlencode(q) if q else "")
    data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
    headers = {"Content-Type": "application/json", "User-Agent": "smm/1.0"}
    if env.get(TOKEN_KEY):
        headers["Authorization"] = f"Bearer {env[TOKEN_KEY]}"
    return _request(env, method, url, data, headers, retries, timeout)


def get(env: dict, path: str, params: dict | None = None, **kw) -> dict:
    """The engine's api hook contract: (env, path, params) -> dict; never raises."""
    try:
        return call(env, "GET", path, params, **kw)
    except Exception as e:                                   # never raises (hook contract)
        return {"error": f"{type(e).__name__}: {str(e)[:120]}"}


def pages(env: dict, path: str, params: dict, max_pages: int = 10):
    """Follow paging cursors (after) up to max_pages; stops on the first error page (yielded too)."""
    p = dict(params)
    for _ in range(max_pages):
        page = get(env, path, p)
        yield page
        if "error" in page:
            return
        paging = page.get("paging") or {}
        nxt = (paging.get("cursors") or {}).get("after")
        if not nxt or not paging.get("next"):
            return
        p = dict(params, after=nxt)


def upload_multipart(env: dict, path: str, fields: dict, file: Path, field: str = "source", kind: str = "graph", timeout: int = 1800) -> dict:
    """POST a file as multipart/form-data (photos to /photos, video to /videos on the graph-video host)."""
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    boundary = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{Path(file).name}\"\r\n"
                 "Content-Type: application/octet-stream\r\n\r\n".encode())
    body = b"".join(parts) + Path(file).read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    q = _proof(env)
    url = f"{base(env, kind)}/{path.lstrip('/')}" + ("?" + urllib.parse.urlencode(q) if q else "")
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": "smm/1.0",
               "Authorization": f"Bearer {env.get(TOKEN_KEY, '')}"}
    return _request(env, "POST", url, body, headers, 0, timeout)


TRANSIENT_CODES = (1, 2)       # Graph "unknown error" / "service temporarily unavailable": may come as HTTP 400 (V3 M2)


def unsure(r: dict) -> bool:
    """A POST that may have been done by Meta although we got no clear answer: network, HTTP 5xx, or Meta's transient
    errors (is_transient, code 1/2, subcode 99) even when they come as HTTP 400 (V3 M2). Looked up, never resent blindly."""
    return "error" in r and (bool(r.get("network")) or int(r.get("http") or 0) >= 500 or bool(r.get("transient")))


def rupload(env: dict, video_id: str, file: Path, timeout: int = 1800) -> dict:
    """The Reels resumable upload: POST the bytes to rupload.facebook.com/video-upload/<ver>/<video id> (FF-03)."""
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    data = Path(file).read_bytes()
    scheme = os.environ.get("FB_GRAPH_SCHEME", "https")
    url = f"{scheme}://{host(env, 'rupload')}/video-upload/{env.get('FB_API_VERSION', 'v26.0')}/{video_id}"
    headers = {"Authorization": f"OAuth {env.get(TOKEN_KEY, '')}", "offset": "0", "file_size": str(len(data)),
               "Content-Type": "application/octet-stream", "User-Agent": "smm/1.0"}
    return _request(env, "POST", url, data, headers, 1, timeout)      # the same bytes at offset 0: a retry is safe


def load_env(root: Path, account: str) -> dict:
    from smm_core import fileio
    return fileio.read_env(Path(root) / "accounts" / fileio.check_account(account) / ".env")


def ready(env: dict) -> bool:
    return bool(env.get(PAGE_KEY) and env.get(TOKEN_KEY))
