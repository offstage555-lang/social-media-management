"""Collab invites to a guest's Page (FC-10, D-10; skill fb-12-collab-partners, job collab-invite).

A Collab invite (POST /{video-id}/collaborators with target_id = the guest's Page id; Reels and Page videos; at most
10 invites per Page per 24 h, FF-11) goes out only when ALL of these hold:
  1. the post file says 'Collab invite: yes', 'Guest consent: yes' and 'Collab page: <id>' (post_check);
  2. the owner said yes to that exact version (the approval ledger) and the post is live (published.csv with its
     Facebook link, or the Graph API fallback's log with the object id);
  3. the guest's permission is RECORDED here: board/fb_collab_permissions.csv, written only by Python from the owner's own
     exact answer (smm.cue done <FQ-id> yes|no, jobs hook answer_question; any other text records nothing). No record =
     an owner question, never a guess; his "no", or no answer yet = never sent.
Sent once per post and Page (board/fb_collab_log.csv); refused under PAUSE and inside an agent run.
"""
from __future__ import annotations

import hashlib
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import approval, checker, fileio

PERM = "board/fb_collab_permissions.csv"        # platform.json "protected": an agent's write is reverted (V3 M3)
PERM_FIELDS = ["page_id", "guest", "status", "by", "at", "words", "okey", "osig", "seq", "prev", "mac"]
LOG = "board/fb_collab_log.csv"
SENT_COPY = "board/fb_collab_sent.csv"            # a second record, protected too (VERIFY_FB M4, V3 M3)
OLD_SENT = "inputs/collab_sent.csv"               # older builds: still read, so an old invite is never sent again
LOG_FIELDS = ["time", "post", "sha256", "video_id", "page_id", "status", "note"]
DAY_MAX = 10
ID_IN_URL = re.compile(r"(?:/reel/|/videos/(?:[^/]+/)?|[?&]v=|/posts/|story_fbid=)(\d{6,25})")


def qid(page_id: str, guest: str) -> str:
    return "FQ-" + hashlib.sha256(f"collab|{page_id}|{guest.lower()}".encode()).hexdigest()[:10]


def permissions(fb: Path) -> dict[str, dict]:
    """{page id: latest row}."""
    from smm_core import approval
    out = {}
    from smm_core import owner
    seq = owner.Seq()                                                    # round 4: each page's own signed sequence
    for r in approval.chain_rows(Path(fb), Path(fb) / PERM, PERM_FIELDS):   # links of the signed chain only, in
        if not approval.grant_ok(Path(fb), "fb_collab_permissions", PERM_FIELDS, r, r.get("status") == "granted", seq,
                                 r.get("page_id", "")):
            continue                                                     # round 3: waits for the owner's PIN
        out[r.get("page_id", "")] = r                                    # chain order: the latest word wins (round 2)
    return out


def record(fb: Path, page_id: str, guest: str, status: str, by: str, words: str, now: datetime | None = None) -> dict:
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot record a guest's permission (only the owner's own words, D-10)")
    row = {"page_id": page_id, "guest": guest, "status": status, "by": by, "at": (now or fileio.utcnow()).isoformat(timespec="seconds"),
           "words": " ".join((words or "").split())[:300]}
    from smm_core import approval
    return approval.signed_append(Path(fb), Path(fb) / PERM, PERM_FIELDS,
                                  approval.grant_sign(Path(fb), "fb_collab_permissions", PERM_FIELDS, row, status == "granted",
                                                      "page_id"))


def _video_id(fb: Path, rel: str, sha: str) -> str:
    for r in reversed(fileio.read_rows(Path(fb) / "board" / "fb_api_log.csv")):
        if r.get("sha256") == sha and r.get("status") == "sent" and r.get("object_id"):
            return r["object_id"]
    for r in reversed(fileio.read_rows(Path(fb) / "board" / "published.csv")):
        if r.get("sha256") == sha and r.get("mode") == "published":
            m = ID_IN_URL.search(r.get("note", "") or "")
            if m:
                return m.group(1)
    return ""


def wanted(fb: Path, now: datetime | None = None) -> list[dict]:
    """Posts that ask for a Collab invite and are approved: [{post, sha, page_id, guest, video_id, permission}]."""
    fb = Path(fb)
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    yes = {r["sha256"] for r in approval.rows(fb) if r.get("kind") == "post" and r.get("decision") == "yes"}
    perms = permissions(fb)
    out = []
    for p in approval.post_files(fb):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if checker.field(text, "Collab invite").lower() != "yes":
            continue
        sha = approval.file_hash(p)
        if sha not in yes:
            continue
        page = checker.field(text, "Collab page").strip()
        if not re.fullmatch(r"\d{5,25}", page):
            continue
        rel = p.relative_to(fb).as_posix()
        out.append({"post": rel, "sha": sha, "page_id": page, "guest": checker.field(text, "Guest").strip() or "the guest",
                    "consent": checker.field(text, "Guest consent").lower(), "video_id": _video_id(fb, rel, sha),
                    "permission": (perms.get(page) or {}).get("status", ""), "at": t.isoformat()})
    return out


def _latest(fb: Path) -> dict[tuple[str, str], dict]:
    out: dict = {}
    for r in fileio.read_rows(Path(fb) / LOG):
        out[(r.get("sha256", ""), r.get("page_id", ""))] = r
    return out


def sent(fb: Path) -> set[tuple[str, str]]:
    """Invites that went out or may have: the latest LOG row per (post, Page) is sent, sending or unsure, or the second
    record (SENT_COPY, only sent and unsure rows) has it, so clearing one log never re-invites (VERIFY_FB M4). A clean
    refusal ('failed') after 'sending' is not sent: it is retried within the limit (V3 C-2)."""
    out = {k for k, r in _latest(fb).items() if r.get("status") in ("sent", "sending", "unsure")}
    for f in (SENT_COPY, OLD_SENT):
        out |= {(r["sha256"], r["page_id"]) for r in fileio.read_rows(Path(fb) / f) if r.get("status") in ("sent", "unsure")}
    return out


def _log(fb: Path, row: dict) -> None:
    fileio.append_row(Path(fb) / LOG, LOG_FIELDS, row)
    if row.get("status") in ("sent", "unsure"):          # 'sending' only in LOG: a refusal after it can still be retried
        fileio.append_row(Path(fb) / SENT_COPY, LOG_FIELDS, row)


def sent_24h(fb: Path, t: datetime) -> int:
    """Invites (post, Page) that went out or may have in the 24 h before t, each counted once, from LOG (FF-11's 10)."""
    keys = {(r.get("sha256"), r.get("page_id")) for r in fileio.read_rows(Path(fb) / LOG)
            if r.get("status") in ("sent", "sending", "unsure") and (fileio.parse_time(r.get("time", "")) or t) > t - timedelta(hours=24)}
    return len(keys)


def failures(fb: Path) -> dict[tuple[str, str], int]:
    out: dict = {}
    for r in fileio.read_rows(Path(fb) / LOG):
        if r.get("status") == "failed":
            k = (r["sha256"], r["page_id"])
            out[k] = out.get(k, 0) + 1
    return out


def due(fb: Path, now: datetime | None = None) -> list[dict]:
    """Invites to send now: permission granted, the post live, not sent before, refused fewer than 3 times."""
    s, bad = sent(fb), failures(fb)
    return [w for w in wanted(fb, now) if (w["sha"], w["page_id"]) not in s and w["video_id"] and w["permission"] == "granted"
            and w["consent"] == "yes" and bad.get((w["sha"], w["page_id"]), 0) < 3]


def stuck(fb: Path, now: datetime | None = None) -> list[str]:
    """Owner-facing problems: invites Facebook refused 3 times, and Collab posts live for 24 h without a video id."""
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    s, bad, last = sent(fb), failures(fb), _latest(fb)
    out = []
    for k, r in last.items():
        n = bad.get(k, 0)
        if k in s and r.get("status") in ("sending", "unsure"):
            out.append(f"{r.get('post', k[0][:8])} -> Page {k[1]}: the invite got no clear answer: check it in Meta Business Suite (never resent)")
        elif k not in s and r.get("status") == "failed":
            out.append(f"{r.get('post', k[0][:8])} -> Page {k[1]}: Facebook refused the invite {n} time(s)"
                       + (" (no more tries: fix it, then send by hand)" if n >= 3 else " (tried again next run)") + f": {r.get('note', '')[:80]}")
    for w in wanted(fb, now):
        pub = [r for r in fileio.read_rows(Path(fb) / "board" / "published.csv") if r.get("sha256") == w["sha"] and r.get("mode") == "published"]
        if pub and not w["video_id"] and (fileio.parse_time(pub[-1].get("time", "")) or t) < t - timedelta(hours=24):
            out.append(f"{w['post']}: live, but its Facebook video id is unknown: send the Collab invite by hand in Meta Business Suite")
    return out


def open_questions(fb: Path, now: datetime | None = None) -> list[dict]:
    """A Collab the post asks for whose permission is not recorded: one question per Page (FC-10)."""
    seen, out = set(), []
    for w in wanted(fb, now):
        if w["permission"] or w["page_id"] in seen:
            continue
        seen.add(w["page_id"])
        out.append({"id": qid(w["page_id"], w["guest"]), "page_id": w["page_id"], "guest": w["guest"], "post": w["post"]})
    return out


def send_due(root: Path, account: str, dry_run: bool = False, now: datetime | None = None) -> dict:
    from fb import api
    fb = Path(root) / "accounts" / account / "facebook"
    if (fb / "board" / "PAUSE").exists():
        return {"sent": 0, "skipped": ["PAUSE: nothing is sent (D-06)"]}
    if os.environ.get("SMM_AGENT_RUN"):
        return {"sent": 0, "skipped": ["REFUSED inside an agent run"]}
    t = (now or fileio.utcnow()).astimezone(timezone.utc)
    env = api.load_env(root, account)
    if not dry_run and not api.ready(env):
        raise SystemExit("NEED FB_TOKEN: no Facebook Page token in .env (FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN)")
    today = sent_24h(fb, t)
    n, skipped = 0, []
    for w in due(fb, t):
        if today + n >= DAY_MAX:
            skipped.append(f"{w['post']}: {DAY_MAX} Collab invites in 24 h (FF-11): next run")
            break
        base = {"time": t.isoformat(timespec="seconds"), "post": w["post"], "sha256": w["sha"], "video_id": w["video_id"], "page_id": w["page_id"]}
        if dry_run:
            fileio.append_row(fb / "board" / "fb_collab_dryrun.csv", LOG_FIELDS, dict(base, status="dry-run", note=""))
            n += 1
            continue
        from smm_core import lost_answer
        ck = f"collab:{w['sha']}:{w['page_id']}"
        if not lost_answer.may_send(fb, ck):          # V3 R5-M1: the attempt ledger, if the Collab logs were lost
            if lost_answer.ledger_state(fb, ck) == "unknown":
                _log(fb, dict(base, status="unsure", note="the attempt ledger has an invite with no result: check it in Meta Business Suite"))
            continue
        _log(fb, dict(base, status="sending", note=""))
        lost_answer.record(fb, ck, "fb-collab", "start", w["page_id"], t)
        r = api.call(env, "POST", f"{w['video_id']}/collaborators", {"target_id": w["page_id"]})
        if "error" in r and api.unsure(r):            # maybe done: never invited again automatically (H1)
            lost_answer.record(fb, ck, "fb-collab", "lost", r["error"][:100], t)
            _log(fb, dict(base, status="unsure", note=r["error"][:150]))
            skipped.append(f"{w['post']}: no clear answer: check the invite in Meta Business Suite (never resent)")
            continue
        if "error" in r:
            lost_answer.record(fb, ck, "fb-collab", "refused", r["error"][:100], t)
            _log(fb, dict(base, status="failed", note=r["error"][:150]))
            skipped.append(f"{w['post']}: {r['error'][:120]}")
            if api.token_dead(r["error"]):
                raise SystemExit(f"BLOCKED token_expired: {r['error'][:150]}")
            continue
        lost_answer.record(fb, ck, "fb-collab", "sent", "", t)
        _log(fb, dict(base, status="sent", note="invite sent; the guest's Page accepts it in Facebook"))
        n += 1
    return {"sent": n, "skipped": skipped}
