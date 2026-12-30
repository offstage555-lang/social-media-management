#!/usr/bin/env python3
"""LinkedIn numbers collector (job collect-facts, 07:05 and 19:05; skill li-29). Official API only, 0 tokens.

    python3 06_LinkedIn/tools/li_collect.py --account A [--due]

PAGE (Page token, Community Management API, an ADMINISTRATOR of the Page; LF-11):
  GET /rest/organizationalEntityShareStatistics?q=organizationalEntity&organizationalEntity=<org urn>   (organic only,
      rolling 12 months: impressions, unique impressions, clicks, likes, comments, shares)
  GET /rest/networkSizes/<org urn>?edgeType=COMPANY_FOLLOWED_BY_MEMBER   (followers)
  -> data/LI_page.csv (one row a day)
HOST (member token, only when platforms.linkedin.member_analytics is on: r_member_postAnalytics granted; LF-11):
  GET /rest/memberCreatorPostAnalytics?q=me&queryType=<metric>&aggregation=TOTAL for IMPRESSION, MEMBERS_REACHED, REACTION,
      COMMENT, RESHARE, POST_SAVE, POST_SEND, FOLLOWER_GAINED_FROM_CONTENT, PROFILE_VIEW_FROM_CONTENT -> data/LI_host.csv
Otherwise the numbers come from the owner's own analytics export (tools/li_handin.py). hive/facts.json gets the
follower count and the posts of the last 7 days (the senders' logs). Missing data is never written as 0.
"""
import argparse
import sys
from datetime import timedelta

import _common

HOST_METRICS = ["IMPRESSION", "MEMBERS_REACHED", "REACTION", "COMMENT", "RESHARE", "POST_SAVE", "POST_SEND",
                "FOLLOWER_GAINED_FROM_CONTENT", "PROFILE_VIEW_FROM_CONTENT"]


def _total(r: dict, key: str):
    els = r.get("elements") or []
    if not els:
        return None
    t = els[0].get("totalShareStatistics") or {}
    return t.get(key)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--account", required=True)
    ap.add_argument("--due", action="store_true")
    a = ap.parse_args(argv)
    from analytics import HOST_FIELDS, PAGE_FIELDS
    from smm_core import fileio, modes, profile
    from li import api
    root = _common.root()
    acc = fileio.check_account(a.account)
    prof = profile.activate(root / "accounts" / acc)
    li = root / "accounts" / acc / "linkedin"
    env0 = api.load_env(root, acc)
    now = fileio.utcnow()
    day = now.astimezone(profile.TZ).date().isoformat()
    notes = []
    (li / "data").mkdir(parents=True, exist_ok=True)
    followers = None
    if api.ready(env0, "page"):
        env = api.author_env(env0, "page")
        s = api.get(env, "organizationalEntityShareStatistics", {"q": "organizationalEntity", "organizationalEntity": env["URN"]})
        f = api.get(env, f"networkSizes/{api.urn_q(env['URN'])}", {"edgeType": "COMPANY_FOLLOWED_BY_MEMBER"})
        if "error" in s:
            notes.append(f"Page statistics not read: {s['error'][:120]}")
        else:
            followers = f.get("firstDegreeSize") if "error" not in f else None
            rows = [r for r in fileio.read_rows(li / "data" / "LI_page.csv") if r.get("date") != day]
            rows.append({"date": day, "followers": followers if followers is not None else "", "impressions": _total(s, "impressionCount"),
                         "unique_impressions": _total(s, "uniqueImpressionsCount"), "clicks": _total(s, "clickCount"),
                         "likes": _total(s, "likeCount"), "comments": _total(s, "commentCount"), "shares": _total(s, "shareCount"), "source": "api"})
            fileio.write_rows(li / "data" / "LI_page.csv", PAGE_FIELDS, rows)
    else:
        notes.append("Page statistics: no Page token yet (Community Management API); the owner's CSV hand-in fills data/LI_page.csv")
    on = str(profile.get(prof, "platforms.linkedin.member_analytics", "off") or "off").lower() in ("on", "yes", "true")
    if on and api.ready(env0, "host"):
        env = api.author_env(env0, "host")
        rows = [r for r in fileio.read_rows(li / "data" / "LI_host.csv") if r.get("date") != day]
        for m in HOST_METRICS:
            r = api.get(env, "memberCreatorPostAnalytics", {"q": "me", "queryType": m, "aggregation": "TOTAL"})
            if "error" in r:
                notes.append(f"host {m} not read: {r['error'][:80]}")
                if r.get("rate_limited"):
                    break
                continue
            v = ((r.get("elements") or [{}])[0]).get("count")
            if v is not None:
                rows.append({"date": day, "metric": m, "value": v, "source": "api"})
        fileio.write_rows(li / "data" / "LI_host.csv", HOST_FIELDS, rows)
    elif api.ready(env0, "host"):
        notes.append("host post numbers: member analytics off (r_member_postAnalytics not granted): the owner's export, li_handin.py")
    seven = now - timedelta(days=7)
    n7 = 0
    for r in fileio.read_rows(li / "board" / "published.csv"):
        t = fileio.parse_time(r.get("scheduled_at", ""))
        if t and seven <= t <= now and modes.taken(r):
            n7 += 1
    hive = li / "hive"
    hive.mkdir(parents=True, exist_ok=True)
    facts = fileio.load_json(hive / "facts.json", {}) or {}
    if followers is not None:
        facts["followers"] = followers
    facts.update(posts_7d=n7, _updated=now.isoformat(timespec="seconds"))
    fileio.atomic_write_json(hive / "facts.json", facts)
    for n in notes:
        print("NOTE", n)
    print(f"DONE collect-facts ({day})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
