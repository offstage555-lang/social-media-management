#!/usr/bin/env python3
"""Publish an OWNER-APPROVED post to Buffer (owner clauses C-43, C-62). Buffer GraphQL API, personal API key.
The key lives only in accounts/<A>/.env as BUFFER_API_KEY (set with 01_Main_Manager/setup/set_secret.py); it is never printed.

  python3 buffer_publish.py --account A channels
  python3 buffer_publish.py --account A draft --file <post.md> --channel <id> [--image-url URL ... | --video-url URL] [--draft]

Safety: refused unless the one approval ledger (accounts/A/instagram/board/approvals.csv, smm.approval) has a valid owner yes
for this exact file version (full sha256), and refused if board/buffer_log.csv already holds this version (never twice).
Default is a post added to the Buffer QUEUE: Buffer publishes it at the next queue time (set the queue times to the calendar slots, IST). Owner decision D-14:
after the owner's yes, the system schedules and posts; the owner never presses publish. --draft keeps it as a Buffer draft instead (tests). Media must be a public URL.
"""
import argparse, csv, hashlib, json, os, re, sys, urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import approval  # noqa: E402  (the one ledger)

API = "https://api.buffer.com"


def env(root, acct):
    p = root / "accounts" / acct / ".env"; out = {}
    if p.exists():
        for l in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in l and not l.lstrip().startswith("#"): k, v = l.split("=", 1); out[k.strip()] = v.strip().strip('"')
    return out


def gql(key, query):
    req = urllib.request.Request(API, data=json.dumps({"query": query}).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"errors": [{"message": f"HTTP {e.code}"}]}
    except Exception as e:
        return {"errors": [{"message": e.__class__.__name__}]}


def approved(root, acct, rel):
    """True when the approval ledger has a valid owner yes for this file at its current content (full sha256)."""
    return approval.is_approved(root / "accounts" / acct / "instagram", root / rel)


def in_buffer_log(log, sha):
    if not log.exists(): return False
    with open(log, newline="", encoding="utf-8") as f:
        return any(r.get("sha256") == sha for r in csv.DictReader(f))


def caption(text):
    m = re.search(r"^##\s*Caption\s*\n(.+?)(?=^##\s|\Z)", text, re.S | re.M | re.I)
    return (m.group(1) if m else text).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--account", required=True); s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("channels")
    x = s.add_parser("draft"); x.add_argument("--file", required=True); x.add_argument("--channel", required=True)
    x.add_argument("--image-url", action="append", default=[]); x.add_argument("--video-url"); x.add_argument("--draft", action="store_true")
    a = p.parse_args()
    if os.environ.get("HIVE_AGENT_RUN") and a.cmd == "draft" and not a.draft:
        sys.exit("REFUSED: only the publisher step (IG-29, after the owner's yes) may queue a post (C-43, D-14).")
    root = Path(os.environ.get("SMM_ROOT") or os.environ.get("HIVE_ROOT") or os.getcwd())
    key = env(root, a.account).get("BUFFER_API_KEY")
    if not key: sys.exit("NEED BUFFER_KEY: Buffer is not connected (setup step S06).")
    if a.cmd == "channels":
        r = gql(key, "query { account { organizations { id name } } }")
        if r.get("errors"): sys.exit("Buffer: " + "; ".join(e.get("message", "") for e in r["errors"]))
        for o in r["data"]["account"]["organizations"]:
            c = gql(key, f"query {{ channels(input: {{ organizationId: {json.dumps(o['id'])} }}) {{ id name service isDisconnected }} }}")
            for ch in (c.get("data") or {}).get("channels") or []:
                print(f"{ch['id']}  {ch['service']}  {ch['name']}{'  (DISCONNECTED: reconnect in Buffer)' if ch.get('isDisconnected') else ''}  (org {o['name']})")
        return
    rel = Path(a.file).as_posix()
    if not (root / rel).is_file(): sys.exit(f"no file {rel}")
    if not approved(root, a.account, rel):
        sys.exit("REFUSED: this exact version has no valid owner yes in board/approvals.csv (smm.approve). Send it for approval first (C1).")
    sha = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    log = root / "accounts" / a.account / "instagram" / "board" / "buffer_log.csv"
    if in_buffer_log(log, sha):
        sys.exit("REFUSED: this exact version is already in board/buffer_log.csv (never queued twice).")
    text = caption((root / rel).read_text(encoding="utf-8"))
    if len(text) > 2200: sys.exit(f"caption is {len(text)} characters; Instagram allows 2,200")
    assets = ""
    if a.image_url: assets = ", assets: { images: [" + ", ".join(f"{{ url: {json.dumps(u)} }}" for u in a.image_url) + "] }"
    if a.video_url: assets = f", assets: {{ videos: [{{ url: {json.dumps(a.video_url)} }}] }}"
    mode = ", saveToDraft: true" if a.draft else ""
    q = (f"mutation {{ createPost(input: {{ text: {json.dumps(text)}, channelId: {json.dumps(a.channel)}, schedulingType: automatic, "
         f"mode: addToQueue{mode}{assets} }}) {{ ... on PostActionSuccess {{ post {{ id }} }} ... on MutationError {{ message }} }} }}")
    r = gql(key, q)
    res = (r.get("data") or {}).get("createPost") or {}
    if r.get("errors") or res.get("message"):
        sys.exit("Buffer refused: " + (res.get("message") or "; ".join(e.get("message", "") for e in r.get("errors", []))))
    pid = res["post"]["id"]
    new = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["time", "file", "channel", "buffer_post_id", "mode", "sha256"])
        w.writerow([datetime.now().isoformat(timespec="minutes"), rel, a.channel, pid, "draft" if a.draft else "queue", sha])
    print(f"{'DRAFT' if a.draft else 'QUEUED'} in Buffer: post {pid}")


if __name__ == "__main__":
    main()
