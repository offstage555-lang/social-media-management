"""One Meta Graph API client for every tool (comments, DMs, insights, hashtags, competitors, token refresh).

- The token goes in the Authorization header, never in the URL (proxy and server logs); appsecret_proof is added when
  FACEBOOK_APP_SECRET is set (apps with "Require App Secret" on).
- POST bodies are JSON (a reply's text is never in a query string).
- Retries: a GET is retried twice (network errors, timeouts, HTTP 5xx) with jittered backoff. A POST is never retried
  blindly (VERIFY_FB H1, the same bug on Instagram): the answer may be lost after Meta did it; callers look it up first.
- Rate limits: Graph error codes 4, 17, 32, 613 and HTTP 429 come back with "rate_limited": True (callers stop the run
  and keep their state); the X-App-Usage / X-Business-Use-Case-Usage headers are read after every call and
  `usage_high()` says when any counter passed 90 % (callers slow down before Meta blocks them).
- SMM_OFFLINE=1 (or the old HIVE_OFFLINE=1): no network at all, every call returns {"error": "offline ..."}.
Errors never contain the token.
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

RATE_CODES = {4, 17, 32, 613, 80001, 80002, 80004}
LAST_USAGE: dict = {}


def offline() -> bool:
    return os.environ.get("SMM_OFFLINE") == "1" or os.environ.get("HIVE_OFFLINE") == "1"


def base(env: dict) -> str:
    scheme = os.environ.get("IG_GRAPH_SCHEME", "https")          # tests point this at a local fake server
    ver = env.get("IG_API_VERSION", "v26.0")
    host = env.get("IG_GRAPH_HOST") or "graph.facebook.com"
    return f"{scheme}://{host}" + (f"/{ver}" if ver else "")


def _proof(env: dict) -> dict:
    sec = env.get("FACEBOOK_APP_SECRET", "")
    tok = env.get("IG_ACCESS_TOKEN", "")
    if sec and tok and not sec.lower().startswith(("fake", "test")):
        return {"appsecret_proof": hmac.new(sec.encode(), tok.encode(), hashlib.sha256).hexdigest()}
    return {}


def _usage(headers) -> None:
    LAST_USAGE.clear()
    for h in ("X-App-Usage", "X-Business-Use-Case-Usage", "X-Ad-Account-Usage"):
        v = headers.get(h) if headers else None
        if not v:
            continue
        try:
            d = json.loads(v)
        except ValueError:
            continue
        vals = []
        stack = [d]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                for k, y in x.items():
                    if isinstance(y, (int, float)) and k in ("call_count", "total_cputime", "total_time", "acc_id_util_pct"):
                        vals.append(float(y))
                    elif isinstance(y, (dict, list)):
                        stack.append(y)
            elif isinstance(x, list):
                stack.extend(x)
        if vals:
            LAST_USAGE[h] = max(vals)


def usage_high(limit: float = 90.0) -> bool:
    return any(v >= limit for v in LAST_USAGE.values())


def _sleep(attempt: int) -> None:
    scale = float(os.environ.get("SMM_GRAPH_BACKOFF", "1.0"))
    time.sleep(scale * (2 ** attempt) * (0.5 + random.random()))


def call(env: dict, method: str, path: str, params: dict | None = None, body: dict | None = None,
         retries: int | None = None, timeout: int = 30, token_in_query: bool = False) -> dict:
    """One Graph call. Returns the JSON answer, or {"error": "...", "code": n, "http": n, "rate_limited": bool}."""
    if retries is None:
        retries = 2 if method == "GET" else 0
    tok = env.get("IG_ACCESS_TOKEN", "")
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    q = dict(params or {}, **_proof(env))
    if token_in_query:                       # only token-exchange endpoints that need it in the query (refresh)
        q.setdefault("access_token", tok)
    url = f"{base(env)}/{path.lstrip('/')}" + ("?" + urllib.parse.urlencode(q) if q else "")
    data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
    headers = {"Content-Type": "application/json", "User-Agent": "smm/1.0"}
    if tok and not token_in_query:
        headers["Authorization"] = f"Bearer {tok}"
    attempt = 0
    while True:
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            from smm_core import fileio as _fio
            if _fio.net_refused(url):          # round 8: a time override never reaches the real platform
                raise urllib.error.URLError(_fio.net_refused(url))
            with urllib.request.urlopen(req, timeout=timeout) as r:
                _usage(r.headers)
                return json.load(r)
        except urllib.error.HTTPError as e:
            _usage(e.headers)
            try:
                err = json.load(e).get("error", {})
            except Exception:
                err = {}
            code = err.get("code", "")
            msg = str(err.get("message", ""))
            rate = e.code == 429 or (isinstance(code, int) and code in RATE_CODES)
            if e.code >= 500 and attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            out = {"error": f"HTTP {e.code} code {code} {msg}".strip(), "http": e.code, "code": code, "rate_limited": rate,
                   "transient": bool(err.get("is_transient")) or code in (1, 2) or err.get("error_subcode") == 99}   # V3 M2
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            out = {"error": f"network: {e.__class__.__name__}", "network": True}
        if tok:
            out["error"] = out["error"].replace(tok, "***")
        return out


def get(env: dict, path: str, params: dict | None = None, **kw) -> dict:
    return call(env, "GET", path, params, **kw)


def pages(env: dict, path: str, params: dict, max_pages: int = 10):
    """Follow paging cursors (after) up to max_pages. Yields each page; stops on the first error page (yielded too)."""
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
