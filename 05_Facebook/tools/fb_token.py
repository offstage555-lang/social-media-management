#!/usr/bin/env python3
"""Check the Facebook Page token (weekly job token-check; setup probe fb-page-token). Official Graph API only.

    python3 05_Facebook/tools/fb_token.py --account A --check

GET /{page-id}?fields=id,name (the Page token works for this Page) and, when the app id and secret are set,
GET /debug_token (valid, expiry, granted scopes) -> board/fb_token.json {ok, page_id, name, scopes, missing_scopes,
missing_messenger_scopes, expires_at, checked_at}. Note: Meta's debug_token takes input_token and the app token
(app id|secret) as query parameters, the one documented exception to fb.api's "never a token in a URL" rule; this tool
never logs or prints that URL.
A Page token made from a long-lived user token does not expire; a dead one is "BLOCKED token_expired" (the owner makes a
new one: INSTALL_GUIDE, Facebook). Never prints the token. Exit 0 = ready, 3 = NEED (missing or dead).
"""
import argparse
import json
import sys

import _common

WANT = ["pages_show_list", "pages_manage_posts", "pages_read_engagement", "pages_manage_engagement", "pages_read_user_content", "read_insights"]
MESSENGER = ["pages_messaging", "pages_manage_metadata"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--scopes", action="store_true", help="exit 4 when a needed permission is missing (App Review not done; V3 C-12)")
    a = ap.parse_args(argv)
    from smm_core import fileio
    from fb import api
    root = _common.root()
    acc = fileio.check_account(a.account)
    env = api.load_env(root, acc)
    fb = root / "accounts" / acc / "facebook"
    if not api.ready(env):
        print("NEED FB_TOKEN: FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in .env (python3 01_Main_Manager/setup/set_secret.py --account <a> --set FB_PAGE_ACCESS_TOKEN)")
        return 3
    r = api.get(env, env[api.PAGE_KEY], {"fields": "id,name"})
    out = {"ok": "error" not in r, "page_id": env[api.PAGE_KEY], "name": r.get("name", ""), "checked_at": fileio.utcnow().isoformat(timespec="seconds")}
    if "error" in r:
        out["error"] = r["error"][:150]
    if env.get("FACEBOOK_APP_ID") and env.get("FACEBOOK_APP_SECRET") and "error" not in r:
        d = api.call({k: v for k, v in env.items() if k != api.TOKEN_KEY}, "GET", "debug_token",
                     {"input_token": env[api.TOKEN_KEY], "access_token": f"{env['FACEBOOK_APP_ID']}|{env['FACEBOOK_APP_SECRET']}"})
        data = d.get("data") or {}
        out.update(scopes=data.get("scopes", []), expires_at=data.get("expires_at", 0), valid=data.get("is_valid", None))
        out["missing_scopes"] = [s for s in WANT if s not in out["scopes"]] if out["scopes"] else []
        # Messenger replies (FD-04) need these too; missing ones are reported, not blocking (comments still work, VERIFY_FB L4)
        out["missing_messenger_scopes"] = [s for s in MESSENGER if s not in out["scopes"]] if out["scopes"] else []
    (fb / "board").mkdir(parents=True, exist_ok=True)
    fileio.atomic_write_json(fb / "board" / "fb_token.json", out)
    if not out["ok"]:
        print(("BLOCKED token_expired: " if api.token_dead(out.get("error", "")) else "NEED FB_TOKEN: ") + out.get("error", ""))
        return 3
    try:                                            # V3 C-15: the profile's Page id should be the token's Page
        from smm_core import profile
        prof = profile.activate(root / "accounts" / acc)
        want = str(profile.get(prof, "platforms.facebook.page_id", "") or "").strip()
        if want and want != str(env[api.PAGE_KEY]).strip():
            out["page_id_mismatch"] = f"profile platforms.facebook.page_id {want} != FB_PAGE_ID {env[api.PAGE_KEY]}"
            print("WARN " + out["page_id_mismatch"])
            fileio.atomic_write_json(fb / "board" / "fb_token.json", out)
    except Exception:                               # a profile problem never hides the token result
        pass
    print(json.dumps({k: v for k, v in out.items() if k != "scopes"}))
    if a.scopes and (out.get("missing_scopes") or not out.get("scopes")):
        print("NEED APP_REVIEW: missing " + (", ".join(out.get("missing_scopes") or []) or "the scope list (FACEBOOK_APP_ID/SECRET not set)"))
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
