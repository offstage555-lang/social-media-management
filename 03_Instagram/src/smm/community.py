"""Comments and DMs (decision D-18): collect new ones, check reply drafts, send only approved replies.

    tools/community_collect.py --account A          new comment and DM text -> community/comments_new.csv, dms_new.csv
    tools/community_send.py    --account A [--dry-run]   send every approved, unsent reply through the Meta Graph API

Draft file (written by the community agent, ig-30 / ig-31): community/IG_comment-drafts_<date>_<HHMM>.md or
IG_dm-drafts_<date>_<HHMM>.md, one block per item:

    ## item <comment id or DM message id>
    kind: comment_reply | private_reply | dm
    target: <comment id (comment_reply, private_reply) or the person's Instagram-scoped ID (dm)>
    received: <ISO time of the comment, or of the person's last message>
    label: question | praise | criticism | lead | spam | troll | sensitive | other
    template: <template ID, e.g. T-02>
    draft: <one line of reply text; empty for sensitive items>
    flag: <optional: P1, lead, hide>

The owner approves each draft (smm.approve, D-17). The sender sends that exact text (sha256 of kind|target|text) once,
inside Meta's windows (F16): a private reply within 7 days of the comment, a DM within 24 h of the person's last message.
Every send is logged in community/sent.csv (time, item, kind, sha256, status, result id); no message text is logged.
All these files stay in accounts/<a>/ (git-ignored, C8).
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

KINDS = ("comment_reply", "private_reply", "dm")
MAX_REPLY = 300
WINDOW = {"private_reply": timedelta(days=7), "dm": timedelta(hours=24)}
SENSITIVE = ("sensitive", "crisis")
CRISIS = re.compile(r"\b(fraud|scam|scammer|lawsuit|lawyer|legal action|police|abuse|suicide|self[- ]harm|"
                    r"gambling problem|addiction|addicted|refund my|stole|threat)\b", re.I)
LINK = re.compile(r"https?://|www\.|\b\w+\.(com|net|io|in|org)\b|link in bio", re.I)
PRICE = re.compile(r"[₹$€£]\s?\d|\b\d+\s?(usd|eur|inr|rs\.?)\b|\bprice is\b|\bdiscount\b", re.I)
SECRET_ASK = re.compile(r"\b(password|otp|card number|bank details|send money|pay (us|me))\b", re.I)
SENT_FIELDS = ["time", "item", "kind", "sha256", "status", "result"]
NEW_COMMENT_FIELDS = ["comment_id", "media_id", "text", "timestamp"]
NEW_DM_FIELDS = ["message_id", "thread_id", "from_id", "text", "received_at"]
SEEN_FIELDS = ["item", "source", "target", "received", "thread", "text"]     # community/items_seen.csv (Python only)


# ---------- draft files ----------

def parse_drafts(text: str) -> list[dict]:
    out = []
    for block in re.split(r"^##\s+item\s+", text, flags=re.M | re.I)[1:]:
        lines = block.splitlines()
        d = {"item": lines[0].strip()}
        for l in lines[1:]:
            if l.startswith("## "):
                break
            m = re.match(r"^\s*([a-z_]+)\s*:\s*(.*)$", l, re.I)
            if m:
                d[m.group(1).lower()] = m.group(2).strip()
        out.append(d)
    return out


def item_sha(d: dict) -> str:
    return hashlib.sha256(f"{d.get('kind', '')}|{d.get('target', '')}|{d.get('draft', '')}".encode("utf-8")).hexdigest()


def _time(s: str) -> datetime | None:
    try:
        t = datetime.fromisoformat((s or "").replace("Z", "+00:00").replace("+0000", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def window_closed(d: dict, now: datetime) -> str:
    """'' while the reply can still be sent; else the reason (F16)."""
    w = WINDOW.get(d.get("kind", ""))
    if not w:
        return ""
    t = _time(d.get("received", ""))
    if not t:
        return "no received time: the window cannot be checked"
    return f"window closed ({d['kind']}: {w} after {t.isoformat()})" if now - t > w else ""


def check_item(d: dict, niche: str | None = None) -> list[str]:
    """Problems with one reply draft (empty = can go to the owner)."""
    p = []
    draft = d.get("draft", "")
    if d.get("kind") not in KINDS:
        p.append(f"kind must be one of {', '.join(KINDS)}")
    if not d.get("target"):
        p.append("target missing")
    if d.get("label", "").lower() in SENSITIVE and draft:
        p.append("sensitive item has a draft: flag it P1 for the IG Manager instead")
    if not draft:
        return p
    if not d.get("template"):
        p.append("no template ID (every draft uses an approved template or FAQ answer)")
    if len(draft) > MAX_REPLY:
        p.append(f"reply is {len(draft)} characters (max {MAX_REPLY})")
    if LINK.search(draft):
        p.append("reply has a link or 'link in bio' (RR-75)")
    if PRICE.search(draft):
        p.append("reply names a price or discount (no promises)")
    if SECRET_ASK.search(draft):
        p.append("reply asks for a password, code or payment")
    if niche == "igaming":
        from smm.checker import IGAMING_BLOCKED
        low = draft.lower()
        p += [f"blocked phrase (C7): '{w}'" for w in IGAMING_BLOCKED if re.search(r"\b" + re.escape(w) + r"\b", low)]
    return p


def sources(ig: Path) -> dict[str, dict]:
    """What the collector really saw, by item id: {source: comment|dm, target, received, text}. Read from the protected
    files only Python writes (items_seen.csv, comments_new.csv, dms_new.csv), never from an agent's draft. For a DM,
    'received' is the person's LAST message in that thread (the 24 h window runs from it)."""
    ig = Path(ig)
    out: dict[str, dict] = {}
    for r in _rows(ig / "community" / "items_seen.csv"):
        out[r["item"]] = dict(r)
    for r in _rows(ig / "community" / "comments_new.csv"):
        out.setdefault(r["comment_id"], {"item": r["comment_id"], "source": "comment", "target": r["comment_id"],
                                         "received": r.get("timestamp", ""), "thread": r.get("media_id", ""), "text": r.get("text", "")})
    for r in _rows(ig / "community" / "dms_new.csv"):
        out.setdefault(r["message_id"], {"item": r["message_id"], "source": "dm", "target": r.get("from_id", ""),
                                         "received": r.get("received_at", ""), "thread": r.get("thread_id", ""), "text": r.get("text", "")})
    last: dict[str, datetime] = {}
    for v in out.values():
        if v["source"] == "dm":
            tm = _time(v["received"])
            if tm and (v["target"] not in last or tm > last[v["target"]]):
                last[v["target"]] = tm
    for v in out.values():
        if v["source"] == "dm" and v["target"] in last:
            v["last_received"] = last[v["target"]].isoformat()
    return out


def check_source(d: dict, src: dict | None) -> list[str]:
    """The draft must name the collected item's real recipient and time (an agent cannot redirect or reopen a window)."""
    if not src:
        return [f"item {d.get('item')} is not a comment or DM the collector saw: not sendable"]
    p = []
    want_kinds = ("comment_reply", "private_reply") if src["source"] == "comment" else ("dm",)
    if d.get("kind") not in want_kinds:
        p.append(f"kind {d.get('kind')} does not fit a collected {src['source']}")
    if d.get("target") != src["target"]:
        p.append(f"target {d.get('target')} is not the collected recipient {src['target']}")
    a, b = _time(d.get("received", "")), _time(src.get("received", ""))
    if not a or not b or abs((a - b).total_seconds()) > 60:
        p.append("received time differs from the collected message time")
    return p


def recipient(src: dict | None, d: dict, snippet: bool = True) -> str:
    """Who receives the reply, from the collected item. snippet=False for the report (no follower text in it)."""
    if not src:
        return f"UNKNOWN recipient (item {d.get('item')})"
    text = " ".join((src.get("text") or "").split())[:80]
    if src["source"] == "dm":
        return f"DM to user {src['target']}" + (f" (their message: \"{text}\")" if snippet else "")
    where = "private reply to the author of comment" if d.get("kind") == "private_reply" else "public reply under comment"
    return f"{where} {src['target']}" + (f" (comment: \"{text}\")" if snippet else "")


def window_closed_src(d: dict, src: dict | None, now: datetime) -> str:
    """Meta's window from the collected times (the last message for a DM), not from the draft."""
    if not src:
        return "not a collected item"
    rec = src.get("last_received") or src.get("received", "")
    return window_closed(dict(d, received=rec), now)


def check_file(path: Path, niche: str | None = None) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    ds = parse_drafts(text)
    if not ds and "## item" not in text:
        return ["no '## item <id>' blocks (format: src/smm/community.py)"]
    out = []
    for d in ds:
        out += [f"item {d['item']}: {x}" for x in check_item(d, niche)]
    return out


def replace_draft(path: Path, item: str, new_text: str, old_text: str | None = None) -> None:
    """Put the owner's own text in the one block of this item (whose draft is old_text, when given)."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"^##\s+item\s+", l, re.I)] + [len(lines)]
    for a, b in zip(starts, starts[1:]):
        if lines[a].split(None, 2)[-1].strip() != item:
            continue
        dl = next((i for i in range(a, b) if re.match(r"^\s*draft\s*:", lines[i], re.I)), None)
        if dl is None or (old_text is not None and lines[dl].split(":", 1)[1].strip() != old_text):
            continue
        lines[dl] = f"draft: {new_text}"
        for i in range(a, b):
            if re.match(r"^\s*template\s*:", lines[i], re.I):
                lines[i] = "template: owner"
        break
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def handled_ids(ig: Path) -> set[str]:
    ids = set()
    for f in Path(ig).glob("community/IG_*.md"):
        ids |= {d["item"] for d in parse_drafts(f.read_text(encoding="utf-8", errors="ignore"))}
    for r in _rows(Path(ig) / "community" / "sent.csv"):
        ids.add(r.get("item", ""))
    return ids


def _rows(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _last_status(ig: Path, key: str) -> dict:
    """Newest status per sha256 (or item): 'sent' wins; a 'sending' with nothing after it means a run stopped mid-call
    (never resent automatically); a 'failed' after 'sending' is retried at the next run."""
    out: dict = {}
    for r in _rows(Path(ig) / "community" / "sent.csv"):
        k, st = r.get(key, ""), r.get("status", "")
        if out.get(k) == "sent":
            continue
        out[k] = st
    return out


def sent_shas(ig: Path) -> set[str]:
    return {k for k, st in _last_status(ig, "sha256").items() if st in ("sending", "sent")}


def stuck_sends(ig: Path) -> list[str]:
    return [k for k, st in _last_status(ig, "item").items() if st == "sending"]


def new_items(ig: Path) -> dict:
    """Counts the runner uses as needs: unhandled comments, DMs and crisis comments."""
    done = handled_ids(ig)
    c = [r for r in _rows(Path(ig) / "community" / "comments_new.csv") if r["comment_id"] not in done]
    d = [r for r in _rows(Path(ig) / "community" / "dms_new.csv") if r["message_id"] not in done]
    crisis = [r for r in c + d if CRISIS.search(r.get("text", ""))]
    return {"comments": len(c), "dms": len(d), "crisis": len(crisis)}


def _write_rows(p: Path, fields: list[str], rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, p)


# ---------- Graph API ----------

def _base(env: dict) -> str:
    scheme = os.environ.get("IG_GRAPH_SCHEME", "https")          # tests point this at a local fake server
    return f"{scheme}://{env.get('IG_GRAPH_HOST', 'graph.facebook.com')}/{env.get('IG_API_VERSION', 'v26.0')}"


def _call(env: dict, method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
    q = dict(params or {}, access_token=env["IG_ACCESS_TOKEN"])
    url = f"{_base(env)}/{path}?" + urllib.parse.urlencode(q)
    data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
            msg, code = err.get("message", ""), err.get("code", "")
        except Exception:
            msg, code = "", ""
        return {"error": f"HTTP {e.code} code {code} {msg}".replace(env["IG_ACCESS_TOKEN"], "***").strip()}
    except Exception as e:
        return {"error": f"network: {e.__class__.__name__}"}


def load_env(root: Path, account: str) -> dict:
    env = {}
    p = Path(root) / "accounts" / account / ".env"
    for l in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        if "=" in l and not l.lstrip().startswith("#"):
            k, v = l.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def token_dead(msg: str) -> bool:
    return bool(re.search(r"code 190|OAuthException|access token|session has expired", msg, re.I))


def collect(root: Path, account: str, media_days: int = 30, max_media: int = 25) -> dict:
    """Fetch new comment and DM text into community/comments_new.csv and dms_new.csv (unseen IDs, kept until handled)."""
    env = load_env(root, account)
    if not (env.get("IG_USER_ID") and env.get("IG_ACCESS_TOKEN")):
        raise SystemExit("NEED IG_TOKEN: no Instagram token in .env (set_secret.py)")
    ig = Path(root) / "accounts" / account / "instagram"
    st_p = ig / "community" / "collect_state.json"
    st = json.loads(st_p.read_text(encoding="utf-8")) if st_p.exists() else {"seen": []}
    seen = set(st.get("seen", []))
    done = handled_ids(ig)
    notes = []
    comments = [r for r in _rows(ig / "community" / "comments_new.csv") if r["comment_id"] not in done]
    since = datetime.now(timezone.utc) - timedelta(days=media_days)
    media = _call(env, "GET", f"{env['IG_USER_ID']}/media", {"fields": "id,timestamp,comments_count", "limit": 50})
    if "error" in media:
        if token_dead(media["error"]):
            raise SystemExit(f"BLOCKED token_expired: {media['error'][:150]}")
        notes.append(f"media not read: {media['error'][:150]}")
        media = {"data": []}
    n_new_c = 0
    for m in media.get("data", [])[:max_media]:
        t = _time(m.get("timestamp", ""))
        if (t and t < since) or m.get("comments_count") == 0:
            continue
        r = _call(env, "GET", f"{m['id']}/comments", {"fields": "id,text,timestamp,from", "limit": 50})
        if "error" in r:
            notes.append(f"comments of {m['id']} not read: {r['error'][:100]}")
            continue
        for c in r.get("data", []):
            if c["id"] in seen or (c.get("from") or {}).get("id") == env["IG_USER_ID"]:
                continue
            seen.add(c["id"])
            comments.append({"comment_id": c["id"], "media_id": m["id"], "text": " ".join((c.get("text") or "").split())[:1000],
                             "timestamp": c.get("timestamp", "")})
            n_new_c += 1
    _write_rows(ig / "community" / "comments_new.csv", NEW_COMMENT_FIELDS, comments)
    seen_rows = {r["item"]: r for r in _rows(ig / "community" / "items_seen.csv")}
    for c in comments:
        seen_rows.setdefault(c["comment_id"], {"item": c["comment_id"], "source": "comment", "target": c["comment_id"],
                                               "received": c["timestamp"], "thread": c["media_id"], "text": c["text"][:300]})
    dms = [r for r in _rows(ig / "community" / "dms_new.csv") if r["message_id"] not in done]
    n_new_d = 0
    conv = _call(env, "GET", f"{env['IG_USER_ID']}/conversations",
                 {"platform": "instagram", "fields": "id,messages.limit(5){id,message,from,created_time}"})
    if "error" in conv:
        notes.append("DMs not read (the token needs the messages permission): " + conv["error"][:120])
    else:
        for th in conv.get("data", []):
            for msg in (th.get("messages") or {}).get("data", []):
                frm = (msg.get("from") or {}).get("id", "")
                if msg["id"] in seen or not frm or frm == env["IG_USER_ID"]:
                    continue
                seen.add(msg["id"])
                dms.append({"message_id": msg["id"], "thread_id": th["id"], "from_id": frm,
                            "text": " ".join((msg.get("message") or "").split())[:1000], "received_at": msg.get("created_time", "")})
                n_new_d += 1
    _write_rows(ig / "community" / "dms_new.csv", NEW_DM_FIELDS, dms)
    for m in dms:
        seen_rows.setdefault(m["message_id"], {"item": m["message_id"], "source": "dm", "target": m["from_id"],
                                               "received": m["received_at"], "thread": m["thread_id"], "text": m["text"][:300]})
    cut = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    keep = [r for r in seen_rows.values() if (_time(r["received"]) or datetime.now(timezone.utc)).isoformat() >= cut]
    _write_rows(ig / "community" / "items_seen.csv", SEEN_FIELDS, keep)
    st["seen"] = sorted(seen)[-5000:]
    st["last_run"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    st_p.parent.mkdir(parents=True, exist_ok=True)
    st_p.write_text(json.dumps(st), encoding="utf-8")
    return {"new_comments": n_new_c, "new_dms": n_new_d, "waiting_comments": len(comments), "waiting_dms": len(dms), "notes": notes}


def _log_sent(ig: Path, row: dict, dry: bool) -> None:
    p = ig / "community" / ("sent_dryrun.csv" if dry else "sent.csv")
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SENT_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def send(root: Path, account: str, dry_run: bool = False, now: datetime | None = None) -> dict:
    """Send each approved reply once, exactly as approved, inside Meta's windows. Nothing else is ever sent."""
    from smm import approval
    t = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    ig = Path(root) / "accounts" / account / "instagram"
    if (ig / "board" / "PAUSE").exists():
        return {"sent": 0, "skipped": ["PAUSE: sending is stopped (D-06)"]}
    env = load_env(root, account)
    if not dry_run and not (env.get("IG_USER_ID") and env.get("IG_ACCESS_TOKEN")):
        raise SystemExit("NEED IG_TOKEN: no Instagram token in .env (set_secret.py)")
    already = sent_shas(ig) | ({r["sha256"] for r in _rows(ig / "community" / "sent_dryrun.csv")} if dry_run else set())
    rows_ = _rows(ig / "community" / "sent.csv")
    done_items = {r["item"] for r in rows_ if r.get("kind") == "private_reply" and r.get("status") in ("sending", "sent")
                  and _last_status(ig, "sha256").get(r["sha256"]) in ("sending", "sent")}
    sent, skipped, failed = 0, [], []
    srcs = sources(ig)
    for row in approval.approved(ig, "reply", t):
        sha = row["sha256"]
        if sha in already:
            continue
        fpath, _, iid = row["path"].partition("#")
        f = ig / fpath
        d = next((x for x in parse_drafts(f.read_text(encoding="utf-8")) if x["item"] == iid and item_sha(x) == sha), None) if f.exists() else None
        if not d or item_sha(d) != sha:
            skipped.append(f"{row['id']}: the draft changed after the yes; not sent")
            continue
        src = srcs.get(iid)
        bad = check_source(d, src)
        if bad:
            skipped.append(f"{row['id']}: {bad[0]}; not sent")
            continue
        d = dict(d, target=src["target"])                                   # the recipient is always the collected one
        if d["kind"] == "private_reply" and iid in done_items:
            skipped.append(f"{row['id']}: a private reply was already sent for this comment (one per comment, F16)")
            continue
        why = window_closed_src(d, src, t)
        if why:
            skipped.append(f"{row['id']}: {why}; not sent")
            continue
        base = {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": d["kind"], "sha256": sha}
        if dry_run:
            _log_sent(ig, dict(base, status="dry-run", result=""), True)
            sent += 1
            continue
        _log_sent(ig, dict(base, status="sending", result=""), False)        # written first: a crash never sends twice
        if d["kind"] == "comment_reply":
            r = _call(env, "POST", f"{d['target']}/replies", {"message": d["draft"]})
        elif d["kind"] == "private_reply":
            r = _call(env, "POST", f"{env['IG_USER_ID']}/messages", body={"recipient": {"comment_id": d["target"]}, "message": {"text": d["draft"]}})
        else:
            r = _call(env, "POST", f"{env['IG_USER_ID']}/messages", body={"recipient": {"id": d["target"]}, "message": {"text": d["draft"]}})
        if "error" in r:
            _log_sent(ig, dict(base, status="failed", result=r["error"][:120]), False)
            failed.append(f"{row['id']}: {r['error'][:120]}")
            if token_dead(r["error"]):
                raise SystemExit(f"BLOCKED token_expired: {r['error'][:150]}")
            continue
        _log_sent(ig, dict(base, status="sent", result=str(r.get("id") or r.get("message_id") or "")), False)
        sent += 1
        if d["kind"] == "private_reply":
            done_items.add(iid)
    return {"sent": sent, "skipped": skipped, "failed": failed}


def _main_collect(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="community_collect")
    ap.add_argument("--account", required=True)
    a = ap.parse_args(argv)
    root = Path(os.environ.get("SMM_ROOT") or os.getcwd())
    r = collect(root, a.account)
    print(f"DONE: {r['new_comments']} new comment(s), {r['new_dms']} new DM(s); waiting {r['waiting_comments']} comment(s), {r['waiting_dms']} DM(s)")
    for n in r["notes"]:
        print("NOTE", n)
    return 0


def _main_send(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="community_send")
    ap.add_argument("--account", required=True)
    ap.add_argument("--dry-run", action="store_true", help="check and log what would go; no network call")
    a = ap.parse_args(argv)
    root = Path(os.environ.get("SMM_ROOT") or os.getcwd())
    r = send(root, a.account, dry_run=a.dry_run)
    print(f"{'DRY RUN: would send' if a.dry_run else 'SENT'} {r['sent']} reply(ies)")
    for s in r["skipped"]:
        print("SKIP", s)
    for s in r["failed"]:
        print("FAIL", s)
    return 1 if r["failed"] else 0


if __name__ == "__main__":
    sys.exit(_main_send(sys.argv[1:]))
