"""Refresh the Instagram access token before it expires (long-lived tokens last about 60 days).

    python3 03_Instagram/tools/refresh_token.py --account A          refresh now and save the new token in accounts/A/.env
    python3 03_Instagram/tools/refresh_token.py --account A --status days left (from the last refresh)

Instagram Login (IG_GRAPH_HOST=graph.instagram.com): GET /refresh_access_token?grant_type=ig_refresh_token
Facebook Login (graph.facebook.com): GET /<version>/oauth/access_token?grant_type=fb_exchange_token (needs FACEBOOK_APP_ID/SECRET)
The token is never printed. Verify both endpoints against Meta's current docs during setup. Standard library only.
"""
import argparse, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path


def read_env(p):
    out = {}
    for l in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        if "=" in l and not l.lstrip().startswith("#"):
            k, v = l.split("=", 1); out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def write_key(p, key, value):
    lines, seen = [], False
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.split("=", 1)[0].strip() == key:
            l, seen = f"{key}={value}", True
        lines.append(l)
    if not seen:
        lines.append(f"{key}={value}")
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try: p.chmod(0o600)
    except OSError: pass


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--account", required=True); ap.add_argument("--status", action="store_true"); a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    envp = root / "accounts" / a.account / ".env"; env = read_env(envp)
    info = root / "accounts" / a.account / "instagram" / "board" / "token.json"
    if a.status:
        if not info.exists(): print("unknown: never refreshed by this script"); return 0
        exp = datetime.fromisoformat(json.loads(info.read_text())["expires_at"])
        print(f"{(exp - datetime.now(timezone.utc)).days} days left"); return 0
    tok = env.get("IG_ACCESS_TOKEN")
    if not tok: sys.exit("NEED IG_TOKEN: no token in .env (set_secret.py)")
    # D-15: this runs on the owner's MacBook, so the new token is saved in the local .env and lasts.
    host = env.get("IG_GRAPH_HOST", "graph.facebook.com")
    if host == "graph.instagram.com":
        url = "https://graph.instagram.com/refresh_access_token?" + urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": tok})
    else:
        if not (env.get("FACEBOOK_APP_ID") and env.get("FACEBOOK_APP_SECRET")):
            sys.exit("NEED FACEBOOK_APP_ID and FACEBOOK_APP_SECRET in .env to refresh a Facebook Login token")
        url = f"https://{host}/{env.get('IG_API_VERSION', 'v26.0')}/oauth/access_token?" + urllib.parse.urlencode(
            {"grant_type": "fb_exchange_token", "client_id": env["FACEBOOK_APP_ID"], "client_secret": env["FACEBOOK_APP_SECRET"], "fb_exchange_token": tok})
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            data = json.loads(r.read().decode())
    except Exception as e:  # never echo the URL (it holds the token)
        sys.exit(f"BLOCKED token_expired: refresh failed: {type(e).__name__} (CUE asks the owner for a new token)")
    new = data.get("access_token")
    if not new: sys.exit("BLOCKED token_expired: refresh failed: no token in the answer")
    write_key(envp, "IG_ACCESS_TOKEN", new)
    exp = datetime.now(timezone.utc) + timedelta(seconds=int(data.get("expires_in", 60 * 86400)))
    info.parent.mkdir(parents=True, exist_ok=True)
    info.write_text(json.dumps({"refreshed_at": datetime.now(timezone.utc).isoformat(), "expires_at": exp.isoformat()}))
    print(f"token refreshed ({len(new)} characters); expires {exp.date().isoformat()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
