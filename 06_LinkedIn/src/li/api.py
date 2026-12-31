"""One LinkedIn REST API client for the LinkedIn team (platform.json hook "api"): the Posts API fallback sender, the Images /
Videos / Documents upload APIs, comments (socialActions), Page statistics and member post statistics. Official API only
(LC-04); never the website, never a browser, never a scraper (LinkedIn bans bots and agents on linkedin.com, LF-15).

- Every call is versioned (LF-01): header `Linkedin-Version: YYYYMM` (LI_API_VERSION, default 202611, the version Postiz pins)
  and `X-Restli-Protocol-Version: 2.0.0`; a call without the header is an error at LinkedIn, so it is always set here.
- Two tokens, one per author (LD-01): the host's member token (LI_MEMBER_TOKEN, `w_member_social` from "Share on LinkedIn";
  author LI_MEMBER_URN `urn:li:person:<id>`) and the Page token (LI_ORG_TOKEN, Community Management API scopes; author
  LI_ORG_URN `urn:li:organization:<id>`). A token only ever acts for its own author: `author_env(env, "host"|"page")`.
- Tokens go in the Authorization header, never in a URL, never in an error text. JSON bodies.
- Retries: a GET is retried twice (network, timeout, HTTP 5xx) with backoff. A POST is NEVER retried blindly: LinkedIn may
  have made the post before the answer was lost (D-35); the caller records it as unsure and looks it up (or holds it).
  HTTP 429 comes back with "rate_limited": True (daily per app and per member, reset 00:00 UTC, LF-10).
- SMM_OFFLINE=1: no network at all. Tests set LI_API_HOST to a local fake (and LI_API_SCHEME=http).
"""
from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VERSION = "202611"
MEMBER_TOKEN, MEMBER_URN = "LI_MEMBER_TOKEN", "LI_MEMBER_URN"
ORG_TOKEN, ORG_URN = "LI_ORG_TOKEN", "LI_ORG_URN"
TOKEN_KEYS = (MEMBER_TOKEN, ORG_TOKEN)


def offline() -> bool:
    return os.environ.get("SMM_OFFLINE") == "1"


def host(env: dict) -> str:
    return env.get("LI_API_HOST") or "api.linkedin.com"


def base(env: dict) -> str:
    return f"{os.environ.get('LI_API_SCHEME', 'https')}://{host(env)}/rest"


def version(env: dict) -> str:
    v = str(env.get("LI_API_VERSION") or VERSION).strip()
    return v if v.isdigit() and len(v) == 6 else VERSION


def author_env(env: dict, author: str) -> dict:
    """The env for ONE author: its own token and URN under the generic keys TOKEN/URN (never the other author's)."""
    a = (author or "").strip().lower()
    if a == "host":
        return {**env, "TOKEN": env.get(MEMBER_TOKEN, ""), "URN": env.get(MEMBER_URN, ""), "AUTHOR": "host"}
    if a == "page":
        return {**env, "TOKEN": env.get(ORG_TOKEN, ""), "URN": env.get(ORG_URN, ""), "AUTHOR": "page"}
    return {**env, "TOKEN": "", "URN": "", "AUTHOR": ""}


def ready(env: dict, author: str = "host") -> bool:
    e = author_env(env, author)
    want = "urn:li:person:" if author == "host" else "urn:li:organization:"
    return bool(e["TOKEN"]) and str(e["URN"]).startswith(want)


def token_dead(msg: str) -> bool:
    import re
    return bool(re.search(r"HTTP 401\b|invalid_token|expired_token|EXPIRED_ACCESS_TOKEN|REVOKED_ACCESS_TOKEN", msg or "", re.I))


def _sleep(attempt: int) -> None:
    time.sleep(float(os.environ.get("SMM_LI_BACKOFF", os.environ.get("SMM_GRAPH_BACKOFF", "1.0"))) * (2 ** attempt) * (0.5 + random.random()))


def _scrub(env: dict, s: str) -> str:
    for k in (*TOKEN_KEYS, "TOKEN"):
        if env.get(k):
            s = s.replace(env[k], "***")
    return s


def _request(env: dict, method: str, url: str, data: bytes | None, headers: dict, retries: int, timeout: int) -> dict:
    attempt = 0
    while True:
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            from smm_core import fileio as _fio
            if _fio.net_refused(url):          # round 8: a time override never reaches the real platform
                raise urllib.error.URLError(_fio.net_refused(url))
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                out = json.loads(raw or b"{}") if raw.strip()[:1] in (b"{", b"[") else {}
                if not isinstance(out, dict):
                    out = {"elements": out}
                rid = r.headers.get("x-restli-id") or r.headers.get("x-linkedin-id") or ""
                if rid and "id" not in out:
                    out["id"] = rid                       # the new post's URN comes in this header (201 Created)
                if r.headers.get("ETag"):
                    out["_etag"] = r.headers.get("ETag")  # a video part's ETag (finalizeUpload needs them in order)
                out["_http"] = r.status
                return out
        except urllib.error.HTTPError as e:
            try:
                err = json.load(e)
            except Exception:
                err = {}
            msg = str(err.get("message") or err.get("error_description") or "")
            code = str(err.get("serviceErrorCode") or err.get("code") or "")
            if e.code >= 500 and attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            return {"error": _scrub(env, f"HTTP {e.code} {code} {msg}".strip()), "http": e.code, "code": code,
                    "rate_limited": e.code == 429}
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if attempt < retries:
                attempt += 1
                _sleep(attempt)
                continue
            return {"error": f"network: {e.__class__.__name__}", "network": True}


def headers(env: dict, json_body: bool = True) -> dict:
    h = {"Linkedin-Version": version(env), "X-Restli-Protocol-Version": "2.0.0", "User-Agent": "smm/1.0"}
    if json_body:
        h["Content-Type"] = "application/json"
    if env.get("TOKEN"):
        h["Authorization"] = f"Bearer {env['TOKEN']}"
    return h


def call(env: dict, method: str, path: str, params: dict | None = None, body: dict | None = None, retries: int | None = None,
         timeout: int = 60) -> dict:
    """One versioned REST call for the author in env (author_env). Returns the JSON answer (with "id" from x-restli-id on a
    create) or {"error", "http", "rate_limited", "network"}."""
    if retries is None:
        retries = 2 if method == "GET" else 0
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    q = "?" + urllib.parse.urlencode(params, safe="(),:") if params else ""
    url = f"{base(env)}/{path.lstrip('/')}{q}"
    data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
    return _request(env, method, url, data, headers(env), retries, timeout)


def get(env: dict, path: str, params: dict | None = None, **kw) -> dict:
    """The engine's api hook contract: (env, path, params) -> dict; never raises."""
    try:
        return call(env, "GET", path, params, **kw)
    except Exception as e:                                   # never raises (hook contract)
        return {"error": f"{type(e).__name__}: {str(e)[:120]}"}


def put_bytes(env: dict, url: str, data: bytes, timeout: int = 1800) -> dict:
    """PUT the file bytes to an upload URL LinkedIn gave (images, documents, one video part). The same bytes to the same
    URL: a retry is safe (nothing is posted by an upload)."""
    if offline():
        return {"error": "offline: SMM_OFFLINE=1 (dry run, no network)", "offline": True}
    u = urllib.parse.urlparse(url)
    if env.get("LI_API_HOST"):                               # a test fake: every host is that one
        url = f"{os.environ.get('LI_API_SCHEME', 'https')}://{env['LI_API_HOST']}{u.path}" + (f"?{u.query}" if u.query else "")
    elif u.scheme != "https" or not (u.hostname or "").endswith((".linkedin.com", ".licdn.com")):
        return {"error": f"upload URL refused (not an https LinkedIn host): {u.hostname or '?'}"}
    h = {"Content-Type": "application/octet-stream", "User-Agent": "smm/1.0"}
    if env.get("TOKEN"):
        h["Authorization"] = f"Bearer {env['TOKEN']}"
    return _request(env, "PUT", url, data, h, 1, timeout)


def unsure(r: dict) -> bool:
    """A POST that LinkedIn may have done although we got no clear answer: network, timeout or HTTP 5xx (D-35)."""
    return "error" in r and (bool(r.get("network")) or int(r.get("http") or 0) >= 500)


def urn_q(urn: str) -> str:
    """A URN inside a URL path (socialActions/{urn}/comments): percent-encoded, as the docs require."""
    return urllib.parse.quote(urn, safe="")


def load_env(root: Path, account: str) -> dict:
    from smm_core import fileio
    return fileio.read_env(Path(root) / "accounts" / fileio.check_account(account) / ".env")
