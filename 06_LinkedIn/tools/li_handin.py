#!/usr/bin/env python3
"""The owner's LinkedIn hand-in (job handin-import, hourly, 0 tokens; skills li-06, li-26, li-28, li-29; LF-09).

    python3 06_LinkedIn/tools/li_handin.py --account A import
    python3 06_LinkedIn/tools/li_handin.py --account A template      print the CSV headers the owner can use
    python3 06_LinkedIn/tools/li_handin.py --account A add FILE.csv [...]   the owner's paste path: copies his export into
                                                                          the hand-in folder (signed in the owner journal)

What LinkedIn's API cannot give us, the owner exports or copies himself and drops as CSV into the hand-in folder
(accounts/<a>/linkedin/config.json "handin_inbox", default accounts/<a>/linkedin/inputs/handin). Each file is read once
(community/handin_seen.csv by sha256; Python only). The default folder is protected (platform.json): a file an agent
writes there is removed when its run ends (V3 LI-L1), so only the owner's `add` (or his own copy while no agent runs)
puts files there; `add` is the safe way. Stats files are read before comment files. The kind comes from its header:
  stats        post_id, author, kind, created, impressions, members_reached, reactions, comments, reshares, saves, sends,
               link_clicks, followers_gained, profile_views[, link]        -> data/LI_posts.csv (source handin)
  page         date, followers, impressions, unique_impressions, clicks, likes, comments, shares   -> data/LI_page.csv
  comments     post_urn, comment_urn (optional: from the comment's link), text, time  -> comments on the HOST's posts for
               li-community (a row without a comment URN can only get a hand_reply, which the owner pastes himself).
               Only comments under OUR posts (li.community.our_posts: our send logs, the Page collector, his stats
               hand-in) go to li-community; a comment under anyone else's post goes to community/LI_comment_yourself.csv
               for the host to answer himself if he wants: never drafted, never sent (V3 LI-M1)
  dms          from, text, time            -> leads/LI_dm_handin.csv (lead tagging only, LI-28; never answered by code)
  peers        voice, post_url, published, reactions_or_comments, outlier   -> data/LI_competitors.csv
A file whose header fits none of these is skipped with a NOTE. The URLs in it are identifiers only: never opened.
"""
import argparse
import csv
import hashlib
import io
import sys

import _common

KINDS = {"stats": {"post_id", "impressions"}, "page": {"date", "followers"}, "comments": {"post_urn", "text"},
         "dms": {"from", "text"}, "peers": {"voice", "post_url"}}
SEEN_FIELDS = ["time", "file", "sha256", "kind", "rows"]


def kind_of(header: list[str]) -> str:
    h = {c.strip().lower() for c in header}
    for k, need in KINDS.items():
        if need <= h:
            return k
    return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["import", "template", "add"])
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    from analytics import PAGE_FIELDS, POST_FIELDS
    from smm_core import approval, fileio, profile
    from li import community
    if a.cmd == "template":
        print("stats: " + ",".join(f for f in POST_FIELDS if f not in ("source", "pulled_at")))
        print("page: " + ",".join(f for f in PAGE_FIELDS if f != "source"))
        print("comments: post_urn,comment_urn,text,time")
        print("dms: from,text,time")
        print("peers: voice,post_url,published,reactions_or_comments,outlier")
        return 0
    root = _common.root()
    acc = fileio.check_account(a.account)
    profile.activate(root / "accounts" / acc)
    li = root / "accounts" / acc / "linkedin"
    now = fileio.utcnow()
    cfg = fileio.load_json(li / "config.json", {}) or {}
    from pathlib import Path
    inbox = Path(cfg.get("handin_inbox") or (li / "inputs" / "handin"))
    if a.cmd == "add":
        import os
        import shutil
        from smm_core import journal
        if os.environ.get("SMM_AGENT_RUN"):
            print("REFUSED inside an agent run: only the owner hands files in")
            return 2
        inbox.mkdir(parents=True, exist_ok=True)
        for src in a.files:
            sp = Path(src)
            if not sp.is_file() or sp.suffix.lower() != ".csv":
                print(f"NOTE {src}: not a .csv file: skipped")
                continue
            dst = inbox / f"{now.strftime('%Y%m%d_%H%M%S')}_{sp.name}"
            shutil.copyfile(sp, dst)
            journal.note(root / "accounts" / acc, dst)
            print(f"added {dst.name}")
        return 0
    seen = {r.get("sha256") for r in fileio.read_rows(li / "community" / "handin_seen.csv")}
    n_files = 0
    todo = []
    for f in sorted(inbox.glob("*.csv")) if inbox.is_dir() else []:
        sha = approval.file_hash(f)
        if sha in seen or f.is_symlink():
            continue
        data = list(csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig", errors="replace"))))
        todo.append((f, sha, data, kind_of(list(data[0].keys()) if data else [])))
    todo.sort(key=lambda x: (x[3] == "comments", x[0].name))    # his stats (his own posts) before the comments on them
    for f, sha, data, kind in todo:
        if not kind:
            print(f"NOTE {f.name}: header fits no hand-in kind (python3 06_LinkedIn/tools/li_handin.py --account {acc} template)")
            continue
        rows = [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in data]
        if kind == "stats":
            have = fileio.read_rows(li / "data" / "LI_posts.csv")
            for r in rows:
                r.update(source="handin", pulled_at=now.isoformat(timespec="seconds"))
                r["author"] = (r.get("author") or "host").lower()
                have.append({k: r.get(k, "") for k in POST_FIELDS})
            fileio.write_rows(li / "data" / "LI_posts.csv", POST_FIELDS, have)
        elif kind == "page":
            have = {r["date"]: r for r in fileio.read_rows(li / "data" / "LI_page.csv")}
            for r in rows:
                have[r["date"]] = {**{k: r.get(k, "") for k in PAGE_FIELDS}, "source": "handin"}
            fileio.write_rows(li / "data" / "LI_page.csv", PAGE_FIELDS, sorted(have.values(), key=lambda x: x["date"]))
        elif kind == "comments":
            new = []
            known = community.our_posts(li)
            for r in rows:
                if not community.ours(li, r.get("post_urn", ""), "host", known):
                    fileio.append_row(li / community.FOREIGN, community.FOREIGN_FIELDS,
                                      {"time": now.isoformat(timespec="seconds"), "post_urn": r.get("post_urn", "")[:120],
                                       "comment_urn": r.get("comment_urn", "")[:160], "text": " ".join(r.get("text", "").split())[:500],
                                       "file": f.name})
                    print(f"NOTE {f.name}: a comment under {r.get('post_urn', '?')[:60]}, not one of the host's posts we know: "
                          "listed for the host to answer himself (never sent)")
                    continue
                cid = r.get("comment_urn") or ("h-" + hashlib.sha256(f"{r.get('post_urn')}|{r.get('text')}|{r.get('time')}".encode()).hexdigest()[:12])
                t = fileio.parse_time(r.get("time", "")) or now
                new.append({"comment_id": cid, "post_urn": r.get("post_urn", ""), "author": "host", "via": "handin",
                            "text": " ".join(r.get("text", "").split())[:1000], "timestamp": t.isoformat(timespec="seconds")})
            print(f"NOTE {community.add_comments(li, new, now)} new HOST comment(s) from {f.name}")
        elif kind == "dms":
            (li / "leads").mkdir(parents=True, exist_ok=True)
            for r in rows:
                fileio.append_row(li / "leads" / "LI_dm_handin.csv", ["from", "text", "time", "file"],
                                  {"from": r.get("from", "")[:80], "text": r.get("text", "")[:1000], "time": r.get("time", ""), "file": f.name})
        elif kind == "peers":
            have = fileio.read_rows(li / "data" / "LI_competitors.csv")
            have += [{k: r.get(k, "") for k in ("voice", "post_url", "published", "reactions_or_comments", "outlier")} for r in rows]
            fileio.write_rows(li / "data" / "LI_competitors.csv", ["voice", "post_url", "published", "reactions_or_comments", "outlier"], have)
        fileio.append_row(li / "community" / "handin_seen.csv", SEEN_FIELDS,
                          {"time": now.isoformat(timespec="seconds"), "file": f.name, "sha256": sha, "kind": kind, "rows": len(rows)})
        n_files += 1
    print(f"DONE handin-import: {n_files} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
