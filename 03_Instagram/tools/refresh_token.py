"""Refresh the Instagram access token before it expires, and record its REAL expiry (review: tools #2, #10).

    python3 03_Instagram/tools/refresh_token.py --account A          refresh now, save the new token in accounts/A/.env
    python3 03_Instagram/tools/refresh_token.py --account A --status days left (the real expiry Meta reports)

Instagram Login (IG_GRAPH_HOST=graph.instagram.com): GET /refresh_access_token?grant_type=ig_refresh_token (+60 days).
Facebook Login (graph.facebook.com): a weekly fb_exchange_token on a token that is already long-lived does NOT move its
expiry past about 60 days. So after the exchange the tool asks Meta itself (GET /debug_token, app token) for the real
`expires_at` and `data_access_expires_at` and writes the earlier one into board/token.json; CUE's report warns the owner
7 days before (a Page token or a Business System User token never expires: the better choice, INSTALL_GUIDE.md).
The .env is written atomically with mode 0600 (a crash never loses the only copy). In the Claude Code cloud the new token
cannot be written back into the task's environment: board/secret_update_needed.json tells CUE to ask the owner.
The token is never printed. Exit: 0 done, 1 BLOCKED (Meta refused: owner step), 1 + "RETRY" (no network: next run).
"""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import cloud, fileio, graph, host  # noqa: E402

WARN_DAYS = 7


def write_key(p, key, value):
    fileio.set_env_key(Path(p), key, value)          # temp file 0600 + fsync + os.replace


def real_expiry(env, tok):
    """The earlier of expires_at and data_access_expires_at from debug_token (Facebook Login), or None."""
    if not (env.get("FACEBOOK_APP_ID") and env.get("FACEBOOK_APP_SECRET")):
        return None
    app = f"{env['FACEBOOK_APP_ID']}|{env['FACEBOOK_APP_SECRET']}"
    r = graph.call(dict(env, IG_ACCESS_TOKEN=app), "GET", "debug_token", {"input_token": tok}, token_in_query=True)
    d = (r or {}).get("data") or {}
    ts = [int(d[k]) for k in ("expires_at", "data_access_expires_at") if str(d.get(k, "")).isdigit() and int(d[k]) > 0]
    return datetime.fromtimestamp(min(ts), timezone.utc) if ts else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True)
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    acc = root / "accounts" / fileio.check_account(a.account)
    envp = acc / ".env"
    env = fileio.read_env(envp)
    info = acc / "instagram" / "board" / "token.json"
    if a.status:
        d = fileio.load_json(info, {})
        exp = fileio.parse_time((d or {}).get("expires_at", ""), timezone.utc)
        print(f"{(exp - datetime.now(timezone.utc)).days} days left" if exp else "unknown: never refreshed by this script")
        return 0
    tok = env.get("IG_ACCESS_TOKEN")
    if not tok:
        sys.exit("NEED IG_TOKEN: no token in .env (set_secret.py)")
    hostname = env.get("IG_GRAPH_HOST", "graph.facebook.com")
    if hostname == "graph.instagram.com":
        r = graph.call(dict(env, IG_API_VERSION=""), "GET", "refresh_access_token", {"grant_type": "ig_refresh_token"},
                       token_in_query=True)
    else:
        if not (env.get("FACEBOOK_APP_ID") and env.get("FACEBOOK_APP_SECRET")):
            sys.exit("NEED FACEBOOK_APP_ID and FACEBOOK_APP_SECRET in .env to refresh a Facebook Login token")
        r = graph.call(dict(env, IG_ACCESS_TOKEN=""), "GET", "oauth/access_token",
                       {"grant_type": "fb_exchange_token", "client_id": env["FACEBOOK_APP_ID"],
                        "client_secret": env["FACEBOOK_APP_SECRET"], "fb_exchange_token": tok})
    if "error" in r:
        if r.get("network") or r.get("offline") or (r.get("http") or 0) >= 500:
            print(f"RETRY: token refresh not possible now ({r['error'][:80]}); retried at the next run")
            return 1
        sys.exit(f"BLOCKED token_expired: refresh failed: {r['error'][:120]} (CUE asks the owner for a new token)")
    new = r.get("access_token")
    if not new:
        sys.exit("BLOCKED token_expired: refresh failed: no token in the answer")
    if new != tok:
        write_key(envp, "IG_ACCESS_TOKEN", new)
        if host.is_cloud():
            cloud.note_secret_update(acc, ["IG_ACCESS_TOKEN"], "the weekly Meta token refresh made a new token")
    now = datetime.now(timezone.utc)
    exp = real_expiry(dict(env, IG_ACCESS_TOKEN=new), new) if hostname != "graph.instagram.com" else None
    source = "debug_token" if exp else "expires_in"
    if exp is None:
        secs = r.get("expires_in")
        exp = now + timedelta(seconds=int(secs)) if str(secs or "").isdigit() else None
        source = "expires_in" if exp else "unknown"
    fileio.atomic_write_json(info, {"refreshed_at": now.isoformat(), "expires_at": exp.isoformat() if exp else "",
                                    "source": source})
    if exp is None:
        print("WARN: token refreshed but Meta gave no expiry; CUE checks it weekly (debug_token needs the app id/secret)")
        return 0
    days = (exp - now).days
    print(f"token refreshed ({len(new)} characters); expires {exp.date().isoformat()} ({days} days, from {source})"
          + (f"; WARN: under {WARN_DAYS} days left: the owner needs a new long-lived, Page or System User token" if days < WARN_DAYS else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
