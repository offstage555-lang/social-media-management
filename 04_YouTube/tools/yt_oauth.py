#!/usr/bin/env python3
"""The owner's one-time Google sign-in for the YouTube Data and Analytics APIs (YC-03). Run it in HIS OWN terminal.

    python3 04_YouTube/tools/yt_oauth.py --account A            sign in (opens Google in his own browser)
    python3 04_YouTube/tools/yt_oauth.py --account A --check    one cheap call (channels.list, 1 unit): is the login good

Before: in Google Cloud (his own project) he enables 'YouTube Data API v3' and 'YouTube Analytics API', makes an OAuth
client of type 'Desktop app' and puts its id and secret in accounts/A/.env with set_secret.py (hidden prompt):
    python3 01_Main_Manager/setup/set_secret.py --account A YT_CLIENT_ID
    python3 01_Main_Manager/setup/set_secret.py --account A YT_CLIENT_SECRET
This tool then opens Google's consent page in HIS browser (he types his own password there, never here), receives the
code on http://127.0.0.1:<port>/ and writes YT_REFRESH_TOKEN to accounts/A/.env (chmod 600). Nothing is printed.
Refused inside an agent run. Scopes: youtube.upload, youtube, youtube.force-ssl, yt-analytics.readonly.
"""
import argparse
import http.server
import json
import os
import secrets
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser

import _common

AUTH = "https://accounts.google.com/o/oauth2/v2/auth"


def write_env(path, key, value):
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    lines = [ln for ln in lines if not ln.startswith(key + "=")] + [f"{key}={value}"]
    tmp = path.with_suffix(".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def auth_url(client_id: str, redirect: str, state: str) -> str:
    from yt import api
    return AUTH + "?" + urllib.parse.urlencode({"client_id": client_id, "redirect_uri": redirect, "response_type": "code",
                                                "scope": " ".join(api.SCOPES), "access_type": "offline", "prompt": "consent",
                                                "state": state})


def exchange(env: dict, code: str, redirect: str) -> dict:
    from yt import api
    body = urllib.parse.urlencode({"code": code, "client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
                                   "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
    req = urllib.request.Request(api.TOKEN_URL, data=body, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded"})
    with api._urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def serve_until(srv, got: dict, seconds: float) -> None:
    """Answer local requests until the one with our state arrives or the time is up: a favicon or a prefetch with the
    wrong state no longer ends the sign-in (VERIFY_YT B9)."""
    import time
    end = time.time() + seconds
    srv.timeout = 1.0
    while "code" not in got and time.time() < end:
        srv.handle_request()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-browser", action="store_true", help="print nothing secret; show the consent link to open by hand")
    a = ap.parse_args(argv)
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        print("REFUSED: only the owner signs in, in his own terminal (YC-03)")
        return 2
    from smm_core import fileio
    from yt import api
    acc = _common.root() / "accounts" / fileio.check_account(a.account)
    envp = acc / ".env"
    env = fileio.read_env(envp)
    if a.check:
        if not api.Client.ready(env):
            print("NEED YT_OAUTH: run python3 04_YouTube/tools/yt_oauth.py --account " + a.account + " in your own terminal")
            return 3
        try:
            ch = api.Client(env, acc / "youtube").channel()
        except api.ApiError as e:
            print(("token_expired: " if e.reason == "token_expired" else "") + str(e)[:200])
            return 1
        print(f"YouTube login OK: channel {(ch.get('snippet') or {}).get('title', '?')}")
        return 0
    if not (env.get("YT_CLIENT_ID") and env.get("YT_CLIENT_SECRET")):
        print("NEED YT_CLIENT: put YT_CLIENT_ID and YT_CLIENT_SECRET in accounts/<a>/.env with set_secret.py first (see --help)")
        return 3
    state = secrets.token_urlsafe(16)
    got: dict = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get("state", [""])[0] == state:
                got["code"] = q.get("code", [""])[0]
                got["error"] = q.get("error", [""])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab and go back to the terminal.")

        def log_message(self, *_):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_address[1]}/"
    t = threading.Thread(target=serve_until, args=(srv, got, 600), daemon=True)
    t.start()
    url = auth_url(env["YT_CLIENT_ID"], redirect, state)
    print("Opening Google sign-in in your browser. Sign in with the account that owns the channel.")
    if a.no_browser or not webbrowser.open(url):
        print("Open this link yourself: " + url)
    t.join(timeout=600)
    srv.server_close()
    if not got.get("code"):
        print("No sign-in received (" + (got.get("error") or "timed out") + "). Run it again.")
        return 1
    tok = exchange(env, got["code"], redirect)
    if not tok.get("refresh_token"):
        print("Google gave no refresh token. Remove the app's access in your Google account and run this again.")
        return 1
    write_env(envp, "YT_REFRESH_TOKEN", tok["refresh_token"])
    print("Saved. Check: python3 04_YouTube/tools/yt_oauth.py --account " + a.account + " --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
