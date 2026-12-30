#!/usr/bin/env python3
"""Check the LinkedIn tokens (weekly job token-check; setup probes li-member-token, li-org-token). Official API only.

    python3 06_LinkedIn/tools/li_token.py --account A --check [--scopes]

For each author with a token in .env (HOST: LI_MEMBER_TOKEN + LI_MEMBER_URN; PAGE: LI_ORG_TOKEN + LI_ORG_URN):
when the developer app's LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET are set, POST /oauth/v2/introspectToken (form body,
never a URL; status, expiry, granted scopes); else one versioned GET as the PAGE (its own posts; a HOST token cannot read
anything, so it is only introspected). -> board/li_token.json {host: {...}, page: {...}, checked_at} with missing_scopes (never the token).
HOST needs w_member_social (Share on LinkedIn; replies: w_member_social_feed or w_member_social); r_member_postAnalytics only for
member post numbers. PAGE needs w_organization_social, r_organization_social_feed (or r_organization_social), w_organization_social_feed
(or w_organization_social) and rw_organization_admin (Community Management API, a NEW app). Runs daily (token-check) and in setup.
Exit 0 = every present token works, 3 = NEED (none, or one dead), 4 = --scopes and a needed scope is missing.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

import _common

# Each need: (what it is for, the scope names that grant it). The Comments API page now names the comment permissions with a
# _feed suffix (w_member_social_feed, w_organization_social_feed, r_organization_social_feed); older apps show the plain names.
# Either name counts (V3 LI-2); a missing one is named with its purpose in CUE's To do.
NEEDS = {"host": [("posts", ("w_member_social",)), ("replies under the host's posts", ("w_member_social_feed", "w_member_social"))],
         "page": [("Page posts", ("w_organization_social",)),
                  ("reading Page comments", ("r_organization_social_feed", "r_organization_social")),
                  ("Page replies", ("w_organization_social_feed", "w_organization_social")),
                  ("Page statistics", ("rw_organization_admin",))]}
WANT = {k: [names[0] for _, names in v] for k, v in NEEDS.items()}


def missing(who: str, scopes: list[str]) -> list[str]:
    have = set(scopes)
    return [f"{names[0]}{' (or ' + ', '.join(names[1:]) + ')' if len(names) > 1 else ''} for {what}"
            for what, names in NEEDS[who] if not have & set(names)]


def introspect(env: dict, token: str) -> dict:
    from li import api
    if api.offline():
        return {"error": "offline"}
    host = env.get("LI_OAUTH_HOST") or "www.linkedin.com"
    url = f"{os.environ.get('LI_API_SCHEME', 'https')}://{host}/oauth/v2/introspectToken"
    data = urllib.parse.urlencode({"client_id": env["LINKEDIN_CLIENT_ID"], "client_secret": env["LINKEDIN_CLIENT_SECRET"], "token": token}).encode()
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except Exception as e:                           # never prints the token
        return {"error": f"{type(e).__name__}"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--scopes", action="store_true")
    a = ap.parse_args(argv)
    from smm_core import fileio
    from li import api
    root = _common.root()
    acc = fileio.check_account(a.account)
    env0 = api.load_env(root, acc)
    li = root / "accounts" / acc / "linkedin"
    out = {"checked_at": fileio.utcnow().isoformat(timespec="seconds")}
    dead = missing = False
    for who in ("host", "page"):
        if not api.ready(env0, who):
            continue
        env = api.author_env(env0, who)
        rec: dict = {"urn": env["URN"]}
        if env0.get("LINKEDIN_CLIENT_ID") and env0.get("LINKEDIN_CLIENT_SECRET"):
            d = introspect(env0, env["TOKEN"])
            rec.update(ok=d.get("active") is True, status=d.get("status", ""), expires_at=d.get("expires_at", 0),
                       scopes=[s for s in str(d.get("scope", "")).replace(",", " ").split() if s])
            if "error" in d:
                rec.update(ok=False, error=d["error"])
        else:
            if who == "page":
                r = api.get(env, "posts", {"q": "author", "author": env["URN"], "count": 1})
                rec.update(ok="error" not in r or int(r.get("http") or 0) == 403, scopes=[])
                if "error" in r:
                    rec["error"] = r["error"][:150]
            else:                                    # w_member_social cannot read anything: only introspection proves it
                rec.update(ok=True, scopes=[], note="not verified: set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET to introspect")
        rec["missing_scopes"] = missing(who, rec["scopes"]) if rec.get("scopes") else []
        dead = dead or not rec["ok"]
        missing = missing or bool(rec["missing_scopes"]) or not rec.get("scopes")
        out[who] = rec
    (li / "board").mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_json(li / "board" / "li_token.json", out)
    if "host" not in out and "page" not in out:
        print("NEED LI_TOKEN: no LinkedIn token in .env (python3 01_Main_Manager/setup/set_secret.py --account <a> --set LI_MEMBER_TOKEN or LI_ORG_TOKEN)")
        return 3
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "scopes"} if isinstance(v, dict) else v) for k, v in out.items()}))
    if dead:
        print("BLOCKED token_expired: a LinkedIn token does not work (INSTALL_GUIDE, LinkedIn)")
        return 3
    if a.scopes and missing:
        print("NEED LI_SCOPES: a needed product is not granted yet (Share on LinkedIn / Community Management API)")
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
