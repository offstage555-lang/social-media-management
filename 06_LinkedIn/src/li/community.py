"""LinkedIn comments (platform.json hook "community"; D-18 on LinkedIn, LD-05): collect new comments, check reply drafts,
send only approved replies, each by the author of the post it answers.

    tools/community_collect.py --account A     new Page comments (API) -> community/comments_new.csv
    tools/li_handin.py --account A             the owner's hand-in of comments on the HOST's posts (CSV) -> the same files
    tools/community_send.py --account A [--dry-run]   send every approved, unsent reply

Where comments come from (LF-09): comments on PAGE posts are read with the Page token (Community Management API,
`r_organization_social_feed` or `r_organization_social`, an ADMINISTRATOR or CONTENT_ADMIN of the Page): GET /rest/posts?q=author for the Page's posts of
the last 30 days, then GET /rest/socialActions/{post urn}/comments. Comments on the HOST's posts cannot be read by API
(`r_member_social` is closed to new apps): the owner hands them in (tools/li_handin.py; a comment link gives its URN).
DMs: no API at all; DMs the owner hands in are for lead tagging only (LI-28), never answered by code.

Draft file (written by li-community, skill li-26): community/LI_comment-drafts_<date>_<HHMM>.md, one block per item:

    ## item <collected item id>
    kind: comment_reply | hand_reply
    author: HOST | PAGE              (the author of the post it answers; never the other one, LD-01)
    target: <the comment URN (comment_reply) or the hand-in id (hand_reply)>
    received: <ISO time of the comment>
    label: question | praise | criticism | lead | spam | troll | sensitive | other
    template: <template ID, e.g. T-02>
    draft: <one line of reply text, 12+ words, that answers the commenter's own point; empty for sensitive items>
    flag: <optional: P1, lead>

comment_reply: POST /rest/socialActions/{post urn}/comments {actor: the author's URN, object: the post, message.text,
parentComment: the comment URN} with that author's token only (a HOST reply needs `w_member_social_feed` or `w_member_social`;
a PAGE reply the Page token). hand_reply: the owner pastes it himself (no comment URN or no token): it is listed in CUE's To do after his
yes. The owner (and the host for HOST replies when the host is not the owner) approves each draft; the sender sends that
exact text (sha256 of kind|author|target|text) once. After a lost answer it is never sent again by itself (D-35).
Every send is logged in community/sent.csv without the text. All these files stay in accounts/<a>/linkedin/ (git-ignored).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio

from li import api

DATA = "linkedin"
KINDS = ("comment_reply", "hand_reply")
AUTHORS = ("host", "page")
MIN_WORDS, MAX_REPLY = 12, 1250                    # LP-15 (L3 R22); LinkedIn's comment limit
SENSITIVE = ("sensitive", "crisis")
CRISIS = re.compile(r"\b(fraud|scam|scammer|lawsuit|lawyer|legal action|police|abuse|suicide|self[- ]harm|"
                    r"gambling problem|addiction|addicted|refund my|stole|threat|regulator|licen[cs]e revoked)\b", re.I)
LINK = re.compile(r"https?://|www\.|\b\w+\.(com|net|io|in|org)\b|lnkd\.in", re.I)
PRICE = re.compile(r"[₹$€£]\s?\d|\b\d+\s?(usd|eur|inr|rs\.?)\b|\bprice is\b|\bdiscount\b", re.I)
SECRET_ASK = re.compile(r"\b(password|otp|card number|bank details|send money|pay (us|me))\b", re.I)
GENERIC = re.compile(r"^\W*(great (post|point|question)|thanks? (for sharing|so much)|love this|well said|agreed|so true)\W*$", re.I)
DM_ASK = re.compile(r"\b(dm me|send me a dm|message me|inbox me|check your dms?)\b", re.I)
SENT_FIELDS = ["time", "item", "kind", "sha256", "status", "result"]
NEW_COMMENT_FIELDS = ["comment_id", "post_urn", "author", "via", "text", "timestamp"]
SEEN_FIELDS = ["item", "source", "target", "received", "thread", "author", "via", "text"]
POST_PAGES, COMMENT_PAGES = 4, 4
NEED_TOKEN = "NEED LI_ORG_TOKEN: no Page token in .env (LI_ORG_TOKEN, LI_ORG_URN; Community Management API, INSTALL_GUIDE LinkedIn)"


# ---------- draft files ----------

def parse_drafts(text: str) -> list[dict]:
    out = []
    for block in re.split(r"^##\s+item\s+", text, flags=re.M | re.I)[1:]:
        lines = block.splitlines()
        d = {"item": lines[0].strip()}
        for ln in lines[1:]:
            if ln.startswith("## "):
                break
            m = re.match(r"^\s*([a-z_]+)\s*:\s*(.*)$", ln, re.I)
            if m:
                d[m.group(1).lower()] = m.group(2).strip()
        d["author"] = d.get("author", "").lower()
        out.append(d)
    return out


def item_sha(d: dict) -> str:
    return hashlib.sha256(f"{d.get('kind', '')}|{d.get('author', '')}|{d.get('target', '')}|{d.get('draft', '')}".encode("utf-8")).hexdigest()


def _time(s: str) -> datetime | None:
    return fileio.parse_time(s, timezone.utc)


def window_closed(d: dict, now: datetime) -> str:
    return ""                                        # LinkedIn has no reply window; the first hour matters (LP-15)


def check_item(d: dict, niche: str | None = None) -> list[str]:
    p = []
    draft = d.get("draft", "")
    if d.get("kind") not in KINDS:
        p.append(f"kind must be one of {', '.join(KINDS)}")
    if d.get("author") not in AUTHORS:
        p.append("author must be HOST or PAGE (the author of the post it answers, LD-01)")
    if not d.get("target"):
        p.append("target missing")
    if d.get("label", "").lower() in SENSITIVE and draft:
        p.append("sensitive item has a draft: flag it P1 for the LI Manager instead")
    if not draft:
        return p
    if not d.get("template"):
        p.append("no template ID (every draft uses an approved template or FAQ answer)")
    if len(draft) > MAX_REPLY:
        p.append(f"reply is {len(draft)} characters (max {MAX_REPLY})")
    if len(re.findall(r"[\w'’-]+", draft)) < MIN_WORDS or GENERIC.search(draft):
        p.append(f"reply under {MIN_WORDS} words or generic thanks: answer the commenter's own point (LP-15)")
    if LINK.search(draft):
        p.append("reply has a link (LD-06: no links in replies unless the owner writes one himself)")
    if PRICE.search(draft):
        p.append("reply names a price or discount (no promises)")
    if SECRET_ASK.search(draft):
        p.append("reply asks for a password, code or payment")
    if DM_ASK.search(draft):
        p.append("reply pushes to DMs ('DM me', LC-06)")
    if niche:
        from smm_core.niche import phrase_problems
        p += phrase_problems(draft, niche)
    return p


def sources(ig: Path) -> dict[str, dict]:
    """What the collector or the owner's hand-in really gave, by item id (files only Python writes)."""
    ig = Path(ig)
    out: dict[str, dict] = {}
    for r in _rows(ig / "community" / "items_seen.csv"):
        out[r["item"]] = dict(r)
    for r in _rows(ig / "community" / "comments_new.csv"):
        out.setdefault(r["comment_id"], {"item": r["comment_id"], "source": "comment", "target": r["comment_id"],
                                         "received": r.get("timestamp", ""), "thread": r.get("post_urn", ""),
                                         "author": r.get("author", ""), "via": r.get("via", ""), "text": r.get("text", "")})
    known = our_posts(ig)
    for v in out.values():
        v["ours"] = known.get(v.get("thread", ""), "")      # the author of OUR post this comment sits under, or '' (V3 LI-M1)
    return out


POST_URN = re.compile(r"urn:li:(?:share|ugcPost|activity):\d{1,25}")
COMMENT_PARENT = re.compile(r"^urn:li:comment:\((urn:li:(?:share|ugcPost|activity):\d{1,25}),\s*\d{1,25}\)$")
FOREIGN = "community/LI_comment_yourself.csv"
FOREIGN_FIELDS = ["time", "post_urn", "comment_urn", "text", "file"]


def our_posts(ig: Path) -> dict[str, str]:
    """Post URNs that are provably OURS, with their author (host|page), from files only Python writes (V3 LI-M1): the REST
    sender's log, Postiz's published answers (releaseURL), the Page collector (it reads only our Page's own posts) and
    the owner's own analytics hand-in (stats rows: his posts). A comment under any other post is never answered by API."""
    from li import post_check
    ig = Path(ig)
    out: dict[str, str] = {}
    for r in _rows(ig / "board" / "li_api_log.csv"):
        oid = r.get("object_id", "")
        if r.get("status") == "sent" and r.get("kind") != "first_comment" and POST_URN.fullmatch(oid) and r.get("author") in AUTHORS:
            out[oid] = r["author"]
    for r in _rows(ig / "board" / "postiz_log.csv"):
        if r.get("mode") != "published":
            continue
        for urn in POST_URN.findall(r.get("note", "")):
            try:
                g = post_check.slot_group((ig / r.get("file", "")).read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
            if g in AUTHORS:
                out.setdefault(urn, g)
    for r in _rows(ig / "community" / "items_seen.csv"):
        if r.get("via") == "api" and r.get("author") == "page" and POST_URN.fullmatch(r.get("thread", "")):
            out.setdefault(r["thread"], "page")
    for r in _rows(ig / "data" / "LI_posts.csv"):
        if r.get("source") == "handin" and r.get("author") in AUTHORS:
            for urn in POST_URN.findall(f"{r.get('post_id', '')} {r.get('link', '')}"):
                out.setdefault(urn, r["author"])
    return out


def ours(ig: Path, post_urn: str, author: str = "", known: dict | None = None) -> bool:
    k = our_posts(ig) if known is None else known
    return post_urn in k and (not author or k[post_urn] == author)


def check_source(d: dict, src: dict | None, known: dict | None = None) -> list[str]:
    """The draft must name the collected item's real comment, post author and time (an agent cannot redirect a reply)."""
    if not src:
        return [f"item {d.get('item')} is not a comment the collector or the hand-in gave: not sendable"]
    p = []
    if d.get("target") != src["target"]:
        p.append(f"target {d.get('target')} is not the collected comment {src['target']}")
    if d.get("author") != src.get("author"):
        p.append(f"author {d.get('author', '?').upper()} is not the author of the post ({src.get('author', '?').upper()}): never the other profile (LD-01)")
    if d.get("kind") == "comment_reply" and not (str(src["target"]).startswith("urn:li:comment:") and str(src.get("thread", "")).startswith("urn:li:")):
        p.append("a comment_reply needs the comment's URN and its post's URN: use hand_reply (the owner pastes it)")
    elif d.get("kind") == "comment_reply":
        thread = str(src.get("thread", ""))
        m = COMMENT_PARENT.match(str(src["target"]))
        if src.get("via") == "handin" and m and m.group(1) != thread:
            p.append("the handed-in comment URN belongs to another post than the one handed in: never sent by API")
        mine = known.get(thread, "") if known is not None else src.get("ours", "")
        if not mine or mine != src.get("author"):
            p.append(f"post {thread} is not one of our {str(src.get('author', '?')).upper()} posts: a reply under someone else's "
                     "post is never sent by API (the host writes it himself: LI-27, V3 LI-M1)")
    a, b = _time(d.get("received", "")), _time(src.get("received", ""))
    if not a or not b or abs((a - b).total_seconds()) > 60:
        p.append("received time differs from the collected comment time")
    return p


def recipient(src: dict | None, d: dict, snippet: bool = True) -> str:
    if not src:
        return f"UNKNOWN recipient (item {d.get('item')})"
    text = " ".join((src.get("text") or "").split())[:80]
    how = "the owner pastes it by hand" if d.get("kind") == "hand_reply" else "sent by API"
    who = (src.get("author") or "?").upper()
    return f"{who} reply under comment {src['target']} ({how})" + (f" (comment: \"{text}\")" if snippet else "")


def window_closed_src(d: dict, src: dict | None, now: datetime) -> str:
    return "" if src else "not a collected item"


def check_file(path: Path, niche: str | None = None) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    ds = parse_drafts(text)
    if not ds and "## item" not in text:
        return ["no '## item <id>' blocks (format: 06_LinkedIn/src/li/community.py)"]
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
    ids = set()
    cut = fileio.utcnow().timestamp() - HANDLED_DAYS * 86400
    for f in Path(ig).glob("community/LI_*-drafts_*.md"):
        if f.stat().st_mtime < cut:
            continue
        ids |= {d["item"] for d in parse_drafts(f.read_text(encoding="utf-8", errors="ignore"))}
    for r in _rows(Path(ig) / "community" / "sent.csv"):
        ids.add(r.get("item", ""))
    return ids


def _rows(p: Path) -> list[dict]:
    return fileio.read_rows(p)


TAKEN = ("sending", "sent", "unsure", "checking", "held", "by_hand")


def _last_status(ig: Path, key: str) -> dict:
    out: dict = {}
    for r in _rows(Path(ig) / "community" / "sent.csv"):
        k, st = r.get(key, ""), r.get("status", "")
        if out.get(k) in ("sent", "by_hand"):
            continue
        out[k] = st
    return out


def sent_shas(ig: Path) -> set[str]:
    return {k for k, st in _last_status(ig, "sha256").items() if st in TAKEN}


def replied_items(ig: Path) -> set[str]:
    """'<item>' of every reply that went out or may have: one reply per comment (a second needs a new comment)."""
    ls = _last_status(ig, "sha256")
    return {r.get("item", "") for r in _rows(Path(ig) / "community" / "sent.csv") if ls.get(r.get("sha256", "")) in TAKEN}


def refused_replies(ig: Path) -> list[str]:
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


def by_hand(ig: Path, days: int = 2) -> list[dict]:
    """Approved hand replies of the last days (CUE To do: the owner pastes them under the comment himself)."""
    cut = fileio.utcnow() - timedelta(days=days)
    return [r for r in _rows(Path(ig) / "community" / "sent.csv") if r.get("status") == "by_hand" and (_time(r.get("time", "")) or cut) >= cut]


def new_items(ig: Path) -> dict:
    done = handled_ids(ig)
    c = [r for r in _rows(Path(ig) / "community" / "comments_new.csv") if r["comment_id"] not in done]
    crisis = [r for r in c if CRISIS.search(r.get("text", ""))]
    return {"comments": len(c), "dms": 0, "crisis": len(crisis)}


def _write_rows(p: Path, fields: list[str], rows: list[dict]) -> None:
    fileio.write_rows(p, fields, rows)


def load_env(root: Path, account: str) -> dict:
    return api.load_env(root, account)


def add_comments(ig: Path, new: list[dict], now: datetime) -> int:
    """Add collected or handed-in comments (dicts with NEW_COMMENT_FIELDS) not seen or handled yet. Python only."""
    done = handled_ids(ig)
    comments = [r for r in _rows(ig / "community" / "comments_new.csv") if r["comment_id"] not in done]
    have = {r["comment_id"] for r in comments} | set(done)
    seen_rows = {r["item"]: r for r in _rows(ig / "community" / "items_seen.csv")}
    n = 0
    for c in new:
        if not c.get("comment_id") or c["comment_id"] in have or c["comment_id"] in seen_rows:
            continue
        have.add(c["comment_id"])
        comments.append({k: c.get(k, "") for k in NEW_COMMENT_FIELDS})
        n += 1
    _write_rows(ig / "community" / "comments_new.csv", NEW_COMMENT_FIELDS, comments)
    for c in comments:
        seen_rows.setdefault(c["comment_id"], {"item": c["comment_id"], "source": "comment", "target": c["comment_id"],
                                               "received": c["timestamp"], "thread": c["post_urn"], "author": c["author"],
                                               "via": c["via"], "text": c["text"][:300]})
    cut = now - timedelta(days=30)
    _write_rows(ig / "community" / "items_seen.csv", SEEN_FIELDS, [r for r in seen_rows.values() if (_time(r.get("received", "")) or now) >= cut])
    return n


def _ms(v) -> str:
    try:
        return datetime.fromtimestamp(int(v) / 1000, timezone.utc).isoformat(timespec="seconds")
    except (TypeError, ValueError):
        return ""


def collect(root: Path, account: str, post_days: int = 30, now: datetime | None = None) -> dict:
    """New comments on the Page's posts of the last `post_days` days (Page token only). The Page's own comments are never
    collected. A rate limit (429) stops the run and keeps what was read."""
    env0 = load_env(root, account)
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    ig = Path(root) / "accounts" / account / DATA
    if not api.ready(env0, "page"):
        return {"new_comments": 0, "notes": [NEED_TOKEN + " (HOST comments come by the owner's hand-in: tools/li_handin.py)"], "need": True}
    env = api.author_env(env0, "page")
    me = env["URN"]
    notes, new = [], []
    since = t - timedelta(days=post_days)
    posts, start = [], 0
    for _ in range(POST_PAGES):
        r = api.get(env, "posts", {"q": "author", "author": me, "count": 50, "start": start, "sortBy": "CREATED"})
        if "error" in r:
            if api.token_dead(r["error"]):
                raise SystemExit(f"BLOCKED token_expired: {r['error'][:150]}")
            notes.append(f"Page posts not read: {r['error'][:150]}")
            break
        els = r.get("elements") or []
        old = False
        for x in els:
            ct = _time(_ms(x.get("createdAt")))
            if ct and ct < since:
                old = True
                break
            posts.append(x)
        if old or len(els) < 50:
            break
        start += 50
    for x in posts:
        urn = str(x.get("id", ""))
        start = 0
        for _ in range(COMMENT_PAGES):
            r = api.get(env, f"socialActions/{api.urn_q(urn)}/comments", {"count": 100, "start": start})
            if "error" in r:
                notes.append(f"comments of {urn} not read: {r['error'][:100]}")
                if r.get("rate_limited"):
                    notes.append("LinkedIn rate limit reached: stopped early, the next run goes on")
                    return {"new_comments": add_comments(ig, new, t), "notes": notes}
                break
            els = r.get("elements") or []
            for c in els:
                if c.get("actor") == me:
                    continue
                cid = str(c.get("$URN") or c.get("commentUrn") or (f"urn:li:comment:({urn},{c.get('id')})" if c.get("id") else ""))
                msg = (c.get("message") or {}).get("text", "") if isinstance(c.get("message"), dict) else str(c.get("message") or "")
                new.append({"comment_id": cid, "post_urn": urn, "author": "page", "via": "api", "text": " ".join(msg.split())[:1000],
                            "timestamp": _ms((c.get("created") or {}).get("time"))})
            if len(els) < 100:
                break
            start += 100
    return {"new_comments": add_comments(ig, new, t), "notes": notes}


def _log_sent(ig: Path, row: dict, dry: bool) -> None:
    fileio.append_row(ig / "community" / ("sent_dryrun.csv" if dry else "sent.csv"), SENT_FIELDS, row)


def send(root: Path, account: str, dry_run: bool = False, now: datetime | None = None) -> dict:
    """Send each approved reply once, exactly as approved, as the author of the post it answers. Nothing else."""
    from smm_core import approval
    from smm_core import lost_answer as _la
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    ig = Path(root) / "accounts" / account / DATA
    if (ig / "board" / "PAUSE").exists():
        return {"sent": 0, "skipped": ["PAUSE: sending is stopped (D-06)"], "failed": []}
    if os.environ.get("SMM_AGENT_RUN"):
        return {"sent": 0, "skipped": ["REFUSED inside an agent run: only Python sends, after the owner's yes"], "failed": []}
    env0 = load_env(root, account)
    already = sent_shas(ig) | ({r["sha256"] for r in _rows(ig / "community" / "sent_dryrun.csv")} if dry_run else set())
    ls = _last_status(ig, "sha256")
    done_items = replied_items(ig)
    sent, skipped, failed = 0, [], []
    srcs = sources(ig)
    known = our_posts(ig)
    tries: dict[str, int] = {}
    for r in _rows(ig / "community" / "sent.csv"):
        if r.get("status") == "failed":
            tries[r["sha256"]] = tries.get(r["sha256"], 0) + 1
    for row in approval.approved(ig, "reply", t):
        sha = row["sha256"]
        fpath, _, iid = row["path"].partition("#")
        if ls.get(sha) in ("unsure", "checking") and not dry_run:
            note = _resolve_unsure(env0, ig, row, fpath, iid, t)
            if note:
                skipped.append(note)
            continue
        if sha in already:
            continue
        led = _la.ledger_state(ig, "reply:" + sha)
        if led in ("sent", "dropped"):
            continue
        if led == "unknown" and not dry_run:
            _log_sent(ig, {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": "", "sha256": sha, "status": "held",
                           "result": "the attempt ledger has a send with no result in sent.csv: the owner checks"}, False)
            skipped.append(f"{row['id']}: HELD: a send attempt with no known result; never sent by itself")
            continue
        if tries.get(sha, 0) >= 3:
            skipped.append(f"{row['id']}: LinkedIn refused it 3 times; not retried (fix it, then a new yes)")
            continue
        f = ig / fpath
        d = next((x for x in parse_drafts(f.read_text(encoding="utf-8")) if x["item"] == iid and item_sha(x) == sha), None) if f.exists() else None
        if not d:
            skipped.append(f"{row['id']}: the draft changed after the yes; not sent")
            continue
        src = srcs.get(iid)
        bad = check_source(d, src, known)
        if bad:
            skipped.append(f"{row['id']}: {bad[0]}; not sent")
            continue
        if iid in done_items:
            skipped.append(f"{row['id']}: a reply already went out for {iid} (one reply per comment)")
            continue
        gate = host_gate(ig, d, sha, t)
        if gate:
            skipped.append(f"{row['id']}: waiting for {gate}")
            continue
        base = {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": d["kind"], "sha256": sha}
        if d["kind"] == "hand_reply":
            _log_sent(ig, dict(base, status="dry-run" if dry_run else "by_hand", result="the owner pastes it"), dry_run)
            done_items.add(iid)
            continue
        env = api.author_env(env0, d["author"])
        if not dry_run and not api.ready(env0, d["author"]):
            skipped.append(f"{row['id']}: NEED the {d['author'].upper()} token (LI_{'MEMBER' if d['author'] == 'host' else 'ORG'}_TOKEN); not sent")
            continue
        if dry_run:
            _log_sent(ig, dict(base, status="dry-run", result=""), True)
            sent += 1
            done_items.add(iid)
            continue
        _log_sent(ig, dict(base, status="sending", result=""), False)
        _la.record(ig, "reply:" + sha, "li-reply", "start", d["kind"], t)
        post_urn = src["thread"]
        r = api.call(env, "POST", f"socialActions/{api.urn_q(post_urn)}/comments",
                     body={"actor": env["URN"], "object": post_urn, "parentComment": src["target"], "message": {"text": d["draft"]}})
        if "error" in r and api.unsure(r):
            _la.record(ig, "reply:" + sha, "li-reply", "lost", r["error"][:100], t)
            _log_sent(ig, dict(base, status="unsure", result=r["error"][:120]), False)
            failed.append(f"{row['id']}: no clear answer ({r['error'][:80]}): never resent blindly")
            done_items.add(iid)
            continue
        if "error" in r:
            _la.record(ig, "reply:" + sha, "li-reply", "refused", r["error"][:100], t)
            _log_sent(ig, dict(base, status="failed", result=r["error"][:120]), False)
            failed.append(f"{row['id']}: {r['error'][:120]}")
            if api.token_dead(r["error"]):
                raise SystemExit(f"BLOCKED token_expired: {r['error'][:150]}")
            continue
        _la.record(ig, "reply:" + sha, "li-reply", "sent", "", t)
        _log_sent(ig, dict(base, status="sent", result=str(r.get("id") or "")), False)
        sent += 1
        done_items.add(iid)
    return {"sent": sent, "skipped": skipped, "failed": failed}


def host_gate(ig: Path, d: dict, sha: str, now: datetime) -> str:
    """A HOST reply is in the host's voice: his own yes too when the host is not the owner (LD-03)."""
    from li import permissions
    if d.get("author") == "host" and permissions.host_approves() == "host" and not permissions.host_yes(Path(ig), sha, now):
        return f"the host's own yes (LQ-host-{sha[:8]})"
    return ""


def _resolve_unsure(env0: dict, ig: Path, row: dict, fpath: str, iid: str, t) -> str:
    """A reply whose answer was lost: a PAGE reply is looked up under its post (ours, same text); a HOST reply cannot be
    read back (LF-09) and is held for the owner at once. Never sent again by itself (D-35)."""
    from smm_core import lost_answer
    f = ig / fpath
    d = next((x for x in parse_drafts(f.read_text(encoding="utf-8")) if x["item"] == iid and item_sha(x) == row["sha256"]), None) if f.exists() else None
    base = {"time": t.isoformat(timespec="seconds"), "item": iid, "kind": (d or {}).get("kind", ""), "sha256": row["sha256"]}
    src = sources(ig).get(iid) or {}
    if not d or d.get("author") != "page" or not api.ready(env0, "page"):
        _log_sent(ig, dict(base, status="held", result="cannot be looked up (a HOST reply): the owner checks"), False)
        return f"{row['id']}: HELD for the owner: the last send got no clear answer and cannot be looked up (never resent)"
    hist = [x for x in _rows(ig / "community" / "sent.csv") if x.get("sha256") == row["sha256"]]
    due, done, _first = lost_answer.state(hist, t)
    if not due:
        return ""
    env = api.author_env(env0, "page")
    r = api.get(env, f"socialActions/{api.urn_q(src.get('thread', ''))}/comments", {"count": 100})
    mine = [c for c in (r.get("elements") or []) if c.get("actor") == env["URN"]
            and " ".join(((c.get("message") or {}).get("text") or "").split()) == " ".join(d["draft"].split())]
    if mine:
        lost_answer.record(ig, "reply:" + row["sha256"], "lookup", "sent", "found", t)
        _log_sent(ig, dict(base, status="sent", result=str(mine[0].get("id", ""))), False)
        return f"{row['id']}: found on LinkedIn after a lost answer: recorded as sent, not sent again"
    st = lost_answer.after_unclear(done)
    why = r["error"][:60] if "error" in r else "not found under the post (no proof: never resent by itself)"
    _log_sent(ig, dict(base, status=st, result=f"lookup unclear: {why}"[:120]), False)
    if st == "held":
        return f"{row['id']}: HELD for the owner: no clear answer and no clear lookup ({why}); never resent by itself"
    return f"{row['id']}: unknown, checking ({why}); lookup {done + 1} of {lost_answer.CAP}, never resent meanwhile"


def check_audience(path: Path) -> list[str]:
    """research/LI_audience_questions_<date>.md (li-community for LI-06, V3 R4-8) must be de-identified: no collected id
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
    print(f"DONE: {r['new_comments']} new Page comment(s)")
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
