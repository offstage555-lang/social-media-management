"""Facebook comments and Messenger (platform.json hook "community"; D-18 on Facebook, FD-04): collect new ones, check
reply drafts, send only approved replies inside Meta's windows.

    tools/community_collect.py --account A          new comment and Messenger text -> community/comments_new.csv, dms_new.csv
    tools/community_send.py    --account A [--dry-run]   send every approved, unsent reply through the Graph API (Page token)

Draft file (written by fb-community, skills fb-24 / fb-25): community/FB_comment-drafts_<date>_<HHMM>.md or
FB_dm-drafts_<date>_<HHMM>.md, one block per item:

    ## item <comment id or Messenger message id>
    kind: comment_reply | private_reply | dm
    target: <comment id (comment_reply, private_reply) or the person's Page-scoped ID (dm)>
    received: <ISO time of the comment, or of the person's last message>
    label: question | praise | criticism | lead | spam | troll | sensitive | other
    template: <template ID, e.g. T-02>
    draft: <one line of reply text; empty for sensitive items>
    flag: <optional: P1, lead, hide>

Edges (Graph API, FF-12/FF-13): a public reply POST /{comment-id}/comments; a private reply POST /{page-id}/messages
with recipient.comment_id (once per comment, within 7 days); a Messenger reply POST /{page-id}/messages with
recipient.id and messaging_type RESPONSE, only inside the 24-hour standard window from the person's LAST message (the
Human Agent tag is not used: FD-04). The owner approves each draft (smm.approve, D-17); the sender sends that exact text
(sha256 of kind|target|text) once. Every send is logged in community/sent.csv without the text. Groups have no API
(FF-07): never collected, never sent. All these files stay in accounts/<a>/facebook/ (git-ignored).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio

from fb import api

DATA = "facebook"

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
    return fileio.parse_time(s, timezone.utc)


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
        p.append("sensitive item has a draft: flag it P1 for the FB Manager instead")
    if not draft:
        return p
    if not d.get("template"):
        p.append("no template ID (every draft uses an approved template or FAQ answer)")
    if len(draft) > MAX_REPLY:
        p.append(f"reply is {len(draft)} characters (max {MAX_REPLY})")
    if LINK.search(draft):
        p.append("reply has a link (FC-09: no links in replies; the Page button carries the episode link)")
    if PRICE.search(draft):
        p.append("reply names a price or discount (no promises)")
    if SECRET_ASK.search(draft):
        p.append("reply asks for a password, code or payment")
    if niche:                                        # the account's niche pack (D-27)
        from smm_core.niche import phrase_problems
        p += phrase_problems(draft, niche)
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
        return ["no '## item <id>' blocks (format: 05_Facebook/src/fb/community.py)"]
    out = []
    for d in ds:
        out += [f"item {d['item']}: {x}" for x in check_item(d, niche)]
    return out


def replace_draft(path: Path, item: str, new_text: str, old_text: str | None = None) -> bool:
    """Put the owner's own text in the one block of this item (whose draft is old_text, when given). Returns False (and
    leaves the file untouched) when that block is not found."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"^##\s+item\s+", l, re.I)] + [len(lines)]
    for a, b in zip(starts, starts[1:], strict=False):
        if lines[a].split(None, 2)[-1].strip() != item:
            continue
        dl = next((i for i in range(a, b) if re.match(r"^\s*draft\s*:", lines[i], re.I)), None)
        if dl is None or (old_text is not None and lines[dl].split(":", 1)[1].strip() != old_text):
            continue
        lines[dl] = f"draft: {new_text}"
        for i in range(a, b):
            if re.match(r"^\s*template\s*:", lines[i], re.I):
                lines[i] = "template: owner"
        fileio.atomic_write_text(Path(path), "\n".join(lines) + "\n")
        return True
    return False


HANDLED_DAYS = 30


def handled_ids(ig: Path) -> set[str]:
    """Items a draft file (of the last 30 days) or sent.csv already covers."""
    ids = set()
    cut = fileio.utcnow().timestamp() - HANDLED_DAYS * 86400
    for f in Path(ig).glob("community/FB_*.md"):
        if f.stat().st_mtime < cut:
            continue
        ids |= {d["item"] for d in parse_drafts(f.read_text(encoding="utf-8", errors="ignore"))}
    for r in _rows(Path(ig) / "community" / "sent.csv"):
        ids.add(r.get("item", ""))
    return ids


def _rows(p: Path) -> list[dict]:
    return fileio.read_rows(p)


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
    """Versions that went out or may have (sending: a run stopped mid-call; unsure: the answer was lost): never offered
    or sent again without a lookup (VERIFY_FB H1)."""
    return {k for k, st in _last_status(ig, "sha256").items() if st in ("sending", "sent", "unsure", "checking", "held")}


def replied_items(ig: Path) -> set[str]:
    """'<kind>:<item>' of every reply that went out or may have: one public reply per comment, one Messenger reply per
    message, one private reply per comment (VERIFY_FB M2). A second needs a new collected item."""
    ls = _last_status(ig, "sha256")
    return {f"{r.get('kind')}:{r.get('item')}" for r in _rows(Path(ig) / "community" / "sent.csv")
            if ls.get(r.get("sha256", "")) in ("sending", "sent", "unsure", "checking", "held")}


def refused_replies(ig: Path) -> list[str]:
    """Items Facebook refused 3 times and that were never sent (community.send stops retrying them)."""
    rows, sent = _rows(Path(ig) / "community" / "sent.csv"), set()
    fails: dict[str, int] = {}
    for r in rows:
        if r.get("status") == "sent":
            sent.add(r.get("item", ""))
        elif r.get("status") == "failed":
            fails[r.get("item", "")] = fails.get(r.get("item", ""), 0) + 1
    return [i for i, n in fails.items() if n >= 3 and i not in sent]


def stuck_sends(ig: Path) -> list[str]:
    return [k for k, st in _last_status(ig, "item").items() if st in ("sending", "unsure", "checking", "held")]


def new_items(ig: Path) -> dict:
    """Counts the runner uses as needs: unhandled comments, DMs and crisis comments."""
    done = handled_ids(ig)
    c = [r for r in _rows(Path(ig) / "community" / "comments_new.csv") if r["comment_id"] not in done]
    d = [r for r in _rows(Path(ig) / "community" / "dms_new.csv") if r["message_id"] not in done]
    crisis = [r for r in c + d if CRISIS.search(r.get("text", ""))]
    return {"comments": len(c), "dms": len(d), "crisis": len(crisis)}


def _write_rows(p: Path, fields: list[str], rows: list[dict]) -> None:
    fileio.write_rows(p, fields, rows)


# ---------- Graph API (fb.api: Bearer header, JSON bodies, retries, rate limits) ----------

def _call(env: dict, method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
    return api.call(env, method, path, params, body)


def load_env(root: Path, account: str) -> dict:
    return api.load_env(root, account)


token_dead = api.token_dead
POST_PAGES, COMMENT_PAGES, CONV_PAGES = 10, 5, 10
SEEN_MAX = 20000
NEED_TOKEN = "NEED FB_TOKEN: no Facebook Page token in .env (FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN; set_secret.py, INSTALL_GUIDE Facebook)"


def _load_state(p: Path) -> dict:
    st = fileio.load_json(p, {})
    if not isinstance(st, dict):
        st = {}
    if not isinstance(st.get("seen"), dict):
        st["seen"] = {}
    st.setdefault("last_comment", {})
    return st


def collect(root: Path, account: str, post_days: int = 30, max_posts: int = 200, now: datetime | None = None) -> dict:
    """Fetch new comment and Messenger text into community/comments_new.csv and dms_new.csv (unseen ids, kept until
    handled). Every Page post of the last `post_days` days (paging), its comment pages newest first until the newest one
    we already saw, every Messenger conversation page with its last 20 messages. A rate limit stops the run and keeps
    what was read (the next run goes on). The Page's own comments and messages are never collected."""
    env = load_env(root, account)
    if not api.ready(env):
        raise SystemExit(NEED_TOKEN)
    page = env[api.PAGE_KEY]
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    ig = Path(root) / "accounts" / account / DATA
    st_p = ig / "community" / "collect_state.json"
    st = _load_state(st_p)
    seen: dict = st["seen"]
    done = handled_ids(ig)
    notes, stop = [], False
    comments = [r for r in _rows(ig / "community" / "comments_new.csv") if r["comment_id"] not in done]
    have_c = {r["comment_id"] for r in comments}
    since = t - timedelta(days=post_days)
    posts: list[dict] = []
    for pg in api.pages(env, f"{page}/published_posts", {"fields": "id,created_time", "limit": 50}, POST_PAGES):
        if "error" in pg:
            if token_dead(pg["error"]):
                raise SystemExit(f"BLOCKED token_expired: {pg['error'][:150]}")
            notes.append(f"posts not read: {pg['error'][:150]}")
            stop = bool(pg.get("rate_limited"))
            break
        old = False
        for m in pg.get("data", []):
            mt = _time(m.get("created_time", ""))
            if mt and mt < since:
                old = True
                break
            posts.append(m)
        if old or len(posts) >= max_posts:
            break
    n_new_c = 0
    for m in posts[:max_posts]:
        if stop:
            break
        last_seen = st["last_comment"].get(m["id"], "")
        newest = ""
        for pg in api.pages(env, f"{m['id']}/comments", {"fields": "id,message,created_time,from", "order": "reverse_chronological",
                                                          "filter": "stream", "limit": 50}, COMMENT_PAGES):
            if "error" in pg:
                notes.append(f"comments of {m['id']} not read: {pg['error'][:100]}")
                stop = bool(pg.get("rate_limited"))
                break
            data = sorted(pg.get("data", []), key=lambda c: c.get("created_time", ""), reverse=True)
            reached = False
            for c in data:
                ct = c.get("created_time", "")
                newest = max(newest, ct)
                if last_seen and ct and ct < last_seen:
                    reached = True
                    continue
                if c["id"] in seen or c["id"] in done or c["id"] in have_c or (c.get("from") or {}).get("id") == page:
                    continue
                seen[c["id"]] = t.isoformat(timespec="seconds")
                have_c.add(c["id"])
                comments.append({"comment_id": c["id"], "media_id": m["id"], "text": " ".join((c.get("message") or "").split())[:1000],
                                 "timestamp": ct})
                n_new_c += 1
            if reached:
                break
        if newest:
            st["last_comment"][m["id"]] = max(newest, last_seen)
    _write_rows(ig / "community" / "comments_new.csv", NEW_COMMENT_FIELDS, comments)
    seen_rows = {r["item"]: r for r in _rows(ig / "community" / "items_seen.csv")}
    for c in comments:
        seen_rows.setdefault(c["comment_id"], {"item": c["comment_id"], "source": "comment", "target": c["comment_id"],
                                               "received": c["timestamp"], "thread": c["media_id"], "text": c["text"][:300]})
    dms = [r for r in _rows(ig / "community" / "dms_new.csv") if r["message_id"] not in done]
    have_d = {r["message_id"] for r in dms}
    n_new_d = 0
    if not stop and messenger_on():
        for conv in api.pages(env, f"{page}/conversations", {"platform": "messenger",
                                                             "fields": "id,messages.limit(20){id,message,from,created_time}"}, CONV_PAGES):
            if "error" in conv:
                notes.append("Messenger not read (the token needs pages_messaging, App Review): " + conv["error"][:120])
                break
            for th in conv.get("data", []):
                for msg in (th.get("messages") or {}).get("data", []):
                    frm = (msg.get("from") or {}).get("id", "")
                    if msg["id"] in seen or msg["id"] in done or msg["id"] in have_d or not frm or frm == page:
                        continue
                    seen[msg["id"]] = t.isoformat(timespec="seconds")
                    have_d.add(msg["id"])
                    dms.append({"message_id": msg["id"], "thread_id": th["id"], "from_id": frm,
                                "text": " ".join((msg.get("message") or "").split())[:1000], "received_at": msg.get("created_time", "")})
                    n_new_d += 1
    _write_rows(ig / "community" / "dms_new.csv", NEW_DM_FIELDS, dms)
    for m in dms:
        seen_rows.setdefault(m["message_id"], {"item": m["message_id"], "source": "dm", "target": m["from_id"],
                                               "received": m["received_at"], "thread": m["thread_id"], "text": m["text"][:300]})
    cut = t - timedelta(days=30)
    _write_rows(ig / "community" / "items_seen.csv", SEEN_FIELDS, [r for r in seen_rows.values() if (_time(r["received"]) or t) >= cut])
    if len(seen) > SEEN_MAX:
        for k in list(seen)[: len(seen) - SEEN_MAX]:
            del seen[k]
    keep = {m["id"] for m in posts}
    st["last_comment"] = {k: v for k, v in st["last_comment"].items() if k in keep}
    st["seen"], st["last_run"] = seen, t.isoformat(timespec="seconds")
    fileio.atomic_write_json(st_p, st, indent=None)
    if stop:
        notes.append("Meta rate limit reached: stopped early, the next run goes on")
    return {"new_comments": n_new_c, "new_dms": n_new_d, "waiting_comments": len(comments), "waiting_dms": len(dms), "notes": notes}


def messenger_on() -> bool:
    """FD-04: Messenger drafts are on unless the profile says platforms.facebook.messenger: off."""
    from smm_core import profile
    return str(profile.get(profile.current(), "platforms.facebook.messenger", "on") or "on").lower() not in ("off", "no", "false")


def _log_sent(ig: Path, row: dict, dry: bool) -> None:
    fileio.append_row(ig / "community" / ("sent_dryrun.csv" if dry else "sent.csv"), SENT_FIELDS, row)


def send(root: Path, account: str, dry_run: bool = False, now: datetime | None = None) -> dict:
    """Send each approved reply once, exactly as approved, inside Meta's windows. Nothing else is ever sent."""
    from smm_core import approval
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    ig = Path(root) / "accounts" / account / DATA
    if (ig / "board" / "PAUSE").exists():
        return {"sent": 0, "skipped": ["PAUSE: sending is stopped (D-06)"], "failed": []}
    if os.environ.get("SMM_AGENT_RUN"):
        return {"sent": 0, "skipped": ["REFUSED inside an agent run: only Python sends, after the owner's yes"], "failed": []}
    env = load_env(root, account)
    if not dry_run and not api.ready(env):
        raise SystemExit(NEED_TOKEN)
    page = env.get(api.PAGE_KEY, "")
    already = sent_shas(ig) | ({r["sha256"] for r in _rows(ig / "community" / "sent_dryrun.csv")} if dry_run else set())
    rows_ = _rows(ig / "community" / "sent.csv")
    ls = _last_status(ig, "sha256")
    done_items = replied_items(ig)
    if dry_run:
        done_items |= {f"{r.get('kind')}:{r.get('item')}" for r in _rows(ig / "community" / "sent_dryrun.csv")}
    sent, skipped, failed = 0, [], []
    srcs = sources(ig)
    tries: dict[str, int] = {}
    for r in rows_:
        if r.get("status") == "failed":
            tries[r["sha256"]] = tries.get(r["sha256"], 0) + 1
    for row in approval.approved(ig, "reply", t):
        sha = row["sha256"]
        if ls.get(sha) in ("unsure", "checking") and not dry_run:     # R2-H1: only the lookup is retried, with backoff
            fpath0, _, iid0 = row["path"].partition("#")
            note = _resolve_unsure(env, ig, row, fpath0, iid0, t)
            if note:
                skipped.append(note)
            continue
        if sha in already:
            continue
        from smm_core import lost_answer as _la
        led = _la.ledger_state(ig, "reply:" + sha)               # V3 R5-M1: the second record, if sent.csv was lost
        if led in ("sent", "dropped"):
            continue
        if led == "unknown" and not dry_run:
            fpath0, _, iid0 = row["path"].partition("#")
            _log_sent(ig, {"time": t.isoformat(timespec="seconds"), "item": iid0, "kind": "", "sha256": sha, "status": "held",
                           "result": "the attempt ledger has a send with no result in sent.csv: the owner checks"}, False)
            skipped.append(f"{row['id']}: HELD: a send attempt with no known result (sent.csv missing or cut); never sent by itself")
            continue
        if tries.get(sha, 0) >= 3:
            skipped.append(f"{row['id']}: Facebook refused it 3 times; not retried (fix it, then a new yes)")
            continue
        fpath, _, iid = row["path"].partition("#")
        f = ig / fpath
        d = next((x for x in parse_drafts(f.read_text(encoding="utf-8")) if x["item"] == iid and item_sha(x) == sha), None) if f.exists() else None
        if not d:
            skipped.append(f"{row['id']}: the draft changed after the yes; not sent")
            continue
        src = srcs.get(iid)
        bad = check_source(d, src)
        if bad:
            skipped.append(f"{row['id']}: {bad[0]}; not sent")
            continue
        d = dict(d, target=src["target"])
        if d["kind"] == "dm" and not messenger_on():
            skipped.append(f"{row['id']}: Messenger replies are off in the profile (platforms.facebook.messenger)")
            continue
        if f"{d['kind']}:{iid}" in done_items:
            skipped.append(f"{row['id']}: a {d['kind']} already went out for {iid} (one reply per comment or message, FF-13)")
            continue
        why = window_closed_src(d, src, t)
        if why:
            skipped.append(f"{row['id']}: {why}; not sent")
            continue
        base = {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": d["kind"], "sha256": sha}
        if dry_run:
            _log_sent(ig, dict(base, status="dry-run", result=""), True)
            sent += 1
            done_items.add(f"{d['kind']}:{iid}")
            continue
        _log_sent(ig, dict(base, status="sending", result=""), False)        # written first: a crash never sends twice
        _la.record(ig, "reply:" + sha, "fb-reply", "start", d["kind"], t)
        if d["kind"] == "comment_reply":
            r = _call(env, "POST", f"{d['target']}/comments", body={"message": d["draft"]})
        elif d["kind"] == "private_reply":
            r = _call(env, "POST", f"{page}/messages", body={"recipient": {"comment_id": d["target"]}, "message": {"text": d["draft"]}})
        else:
            r = _call(env, "POST", f"{page}/messages", body={"recipient": {"id": d["target"]}, "messaging_type": "RESPONSE",
                                                             "message": {"text": d["draft"]}})
        if "error" in r and _unsure(r):                                  # maybe done: never resent without a lookup (H1)
            _la.record(ig, "reply:" + sha, "fb-reply", "lost", r["error"][:100], t)
            _log_sent(ig, dict(base, status="unsure", result=r["error"][:120]), False)
            failed.append(f"{row['id']}: no clear answer ({r['error'][:80]}): looked up before any new try")
            done_items.add(f"{d['kind']}:{iid}")
            continue
        if "error" in r:
            _la.record(ig, "reply:" + sha, "fb-reply", "refused", r["error"][:100], t)
            _log_sent(ig, dict(base, status="failed", result=r["error"][:120]), False)
            failed.append(f"{row['id']}: {r['error'][:120]}")
            if token_dead(r["error"]):
                raise SystemExit(f"BLOCKED token_expired: {r['error'][:150]}")
            continue
        _la.record(ig, "reply:" + sha, "fb-reply", "sent", "", t)
        _log_sent(ig, dict(base, status="sent", result=str(r.get("id") or r.get("message_id") or "")), False)
        sent += 1
        done_items.add(f"{d['kind']}:{iid}")
    return {"sent": sent, "skipped": skipped, "failed": failed}


def _unsure(r: dict) -> bool:
    """No clear answer (api.unsure: network, HTTP 5xx, Meta's transient error even as HTTP 400, V3 M2)."""
    return api.unsure(r)


def _resolve_unsure(env: dict, ig: Path, row: dict, fpath: str, iid: str, t) -> str:
    """A reply whose answer was lost: a public comment reply is looked up under the comment (ours, same text) and recorded
    as sent when found; otherwise it is never sent again by itself (V3 R4): 'checking' with backoff, then 'held' (the
    owner checks it in the app and replies by hand if it is missing). A DM or private reply cannot be looked
    up: it stays 'unsure' (the owner checks; never resent automatically). A failed, refused or partial lookup is never
    'not found': it is retried with backoff and then held for the owner (smm_core.lost_answer, VERIFY_FB R2-H1)."""
    f = ig / fpath
    d = next((x for x in parse_drafts(f.read_text(encoding="utf-8")) if x["item"] == iid and item_sha(x) == row["sha256"]), None) if f.exists() else None
    if not d or d.get("kind") != "comment_reply":
        return f"{row['id']}: the last send got no clear answer and cannot be looked up: check it by hand (never resent)"
    me = env.get(api.PAGE_KEY, "")
    from smm_core import lost_answer
    hist = [x for x in _rows(Path(ig) / "community" / "sent.csv") if x.get("sha256") == row["sha256"]]
    due, done, _first = lost_answer.state(hist, t)
    if not due:
        return ""
    r = _call(env, "GET", f"{d['target']}/comments", {"fields": "id,message,from", "limit": 50})
    base = {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": d["kind"], "sha256": row["sha256"]}
    mine = [c for c in r.get("data", []) if ((c.get("from") or {}).get("id") in (me, "") or not c.get("from"))
            and " ".join((c.get("message") or c.get("text") or "").split()) == " ".join(d["draft"].split())]
    if mine:
        lost_answer.record(ig, "reply:" + row["sha256"], "lookup", "sent", "found", t)
        _log_sent(ig, dict(base, status="sent", result=str(mine[0].get("id", ""))), False)
        return f"{row['id']}: found on the platform after a lost answer: recorded as sent, not sent again"
    complete = "error" not in r and not ((r.get("paging") or {}).get("next"))
    # failed, refused, partial or empty: never 'not there' (V3 R4): checking, then held
    st = lost_answer.after_unclear(done)
    why = r["error"][:60] if "error" in r else ("more replies than one page" if not complete else
                                                "not found under the comment (no proof: never resent by itself)")
    _log_sent(ig, dict(base, status=st, result=f"lookup unclear: {why}"[:120]), False)
    if st == "held":
        return f"{row['id']}: HELD for the owner: no clear answer and no clear lookup ({why}); never resent by itself"
    return f"{row['id']}: unknown, checking ({why}); lookup {done + 1} of {lost_answer.CAP}, never resent meanwhile"


def check_audience(path: Path) -> list[str]:
    """research/FB_audience_questions_<date>.md (fb-community for FB-06, V3 R4-8) must be de-identified: no collected id
    (comment, message, thread, sender), no @handle, no link, and no run of 8+ words copied from a collected comment or
    message (questions are reworded). The research file lies outside community/, where follower data may not go."""
    ig = Path(path).resolve().parents[1]
    text = Path(path).read_text(encoding="utf-8")
    low = " ".join(re.findall(r"[a-z0-9']+", text.lower()))
    fails = []
    ids, texts = set(), []
    for name, keys in (("comments_new.csv", ("comment_id", "media_id")), ("dms_new.csv", ("message_id", "thread_id", "from_id")),
                       ("items_seen.csv", ("item", "target", "thread"))):
        for r in _rows(ig / "community" / name):
            ids |= {str(r.get(k) or "").strip() for k in keys if len(str(r.get(k) or "").strip()) >= 5}
            if r.get("text"):
                texts.append(" ".join(re.findall(r"[a-z0-9']+", r["text"].lower())))
    hit = sorted(i for i in ids if i and i in text)
    if hit:
        fails.append("a collected comment or message id is in the file: questions only, never ids")
    if re.search(r"(^|\s)@\w{2,}", text):
        fails.append("an @handle is in the file: no names or handles (de-identified)")
    if re.search(r"https?://|www\.", text):
        fails.append("a link is in the file")
    for t in texts:
        w = t.split()
        for i in range(0, max(0, len(w) - 7)):
            if " ".join(w[i:i + 8]) in low:
                fails.append("8+ words copied from a collected comment or message: reword the question")
                break
        else:
            continue
        break
    return fails


def _root() -> Path:
    return Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[3])


def main_collect(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="community_collect")
    ap.add_argument("--account", required=True)
    a = ap.parse_args(argv)
    from smm_core import profile
    profile.activate(_root() / "accounts" / fileio.check_account(a.account))
    r = collect(_root(), fileio.check_account(a.account))
    print(f"DONE: {r['new_comments']} new comment(s), {r['new_dms']} new Messenger message(s); waiting {r['waiting_comments']} comment(s), {r['waiting_dms']} message(s)")
    for n in r["notes"]:
        print("NOTE", n)
    return 0


def main_send(argv: list[str]) -> int:
    if "--dry-run" not in list(argv or []):
        from smm_core import sendguard
        if sendguard.refused("community_send"):
            return 2
    import argparse
    ap = argparse.ArgumentParser(prog="community_send")
    ap.add_argument("--account", required=True)
    ap.add_argument("--dry-run", action="store_true", help="check and log what would go; no network call")
    a = ap.parse_args(argv)
    from smm_core import profile
    profile.activate(_root() / "accounts" / fileio.check_account(a.account))
    r = send(_root(), fileio.check_account(a.account), dry_run=a.dry_run)
    print(f"{'DRY RUN: would send' if a.dry_run else 'SENT'} {r['sent']} reply(ies)")
    for s in r["skipped"]:
        print("SKIP", s)
    for s in r.get("failed", []):
        print("FAIL", s)
    return 0


if __name__ == "__main__":
    sys.exit(main_send(sys.argv[1:]))
