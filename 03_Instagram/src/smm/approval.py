"""The approval ledger: the one record of the owner's yes and no (constitution C1, decision D-17).

One file, one format, used by every sender: the publisher (schedules posts in Postiz, D-20), tools/postiz_publish.py and
tools/community_send.py (comment and DM replies).

    accounts/<a>/instagram/board/approvals.csv
    columns: at, id, kind, path, sha256, media_sha256, decision, by, expires_at, why

- kind: post (pack/<week>/post_<n>.md), plan (plans/IG_plan_<date>.md), pillars (plans/IG_pillars_<date>.md),
  reply (one draft block in community/IG_*-drafts_*.md; path is "<file>#<item id>").
- path is relative to accounts/<a>/instagram (so the ledger works on any machine).
- sha256 is the hash of the exact version the owner saw: the file for post/plan/pillars, "<kind>|<target>|<text>" for a reply.
- media_sha256: for a post, the hashes of its media files in the edited inbox (D-16), joined with ";". The publisher
  refuses a post whose media changed after the yes.
- decision: yes or no. A later "no" for the same sha revokes an earlier yes.
- expires_at: a yes for a post or reply is valid for 48 h; a weekly plan yes lasts until the next Sunday 10:00 IST and
  counts only for that plan file (plan_pass); pillars 35 days.

Only Python writes this file, and only from the owner's own decision (smm.approve, run by CUE after the owner's words
in chat, or later a Telegram bot through decide()). The runner reverts any change an AI job makes to it.

Channel hook (D-17): pending(ig) lists everything waiting; decide(ig, item_id, decision, by=...) records the answer.
Any channel (chat with CUE today, a Telegram bot later) calls these two functions; see docs/ARCHITECTURE.md.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm import journal

FIELDS = ["at", "id", "kind", "path", "sha256", "media_sha256", "decision", "by", "expires_at", "why"]
VALID_FOR = {"post": timedelta(hours=48), "reply": timedelta(hours=48), "plan": timedelta(days=7), "pillars": timedelta(days=35)}
PENDING_EXPIRES = timedelta(hours=48)          # an item nobody answered for 48 h expires (APPROVALS.md, D-06)
PREFIX = {"post": "P", "plan": "W", "pillars": "M", "reply": "R"}
REVIEW_FAIL = re.compile(r"PREDICTED BAD|^\s*\**verdict\**\s*:\s*\**\s*(fail|reject)|:\s*\**REJECT\b", re.I | re.M)


def _now(now: datetime | None) -> datetime:
    return (now or datetime.now(timezone.utc)).astimezone(timezone.utc)


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ledger_path(ig: Path) -> Path:
    return Path(ig) / "board" / "approvals.csv"


def rows(ig: Path) -> list[dict]:
    p = ledger_path(ig)
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("sha256")]


def _write(ig: Path, row: dict) -> None:
    p = ledger_path(ig)
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in FIELDS})
    journal.note(Path(ig).parent, p)


def _rel(ig: Path, path: Path | str) -> str:
    p = Path(path)
    try:
        return p.resolve().relative_to(Path(ig).resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def latest(ig: Path, sha: str) -> dict | None:
    """The newest decision row for this exact version, or None."""
    hits = [r for r in rows(ig) if r["sha256"] == sha]
    return hits[-1] if hits else None


def valid_yes(ig: Path, sha: str, now: datetime | None = None) -> dict | None:
    """The yes row for this exact version if it is the newest decision and not expired."""
    r = latest(ig, sha)
    if not r or r["decision"] != "yes":
        return None
    if r.get("expires_at") and datetime.fromisoformat(r["expires_at"]) <= _now(now):
        return None
    return r


# ---------- old API (kept: tests and tools call it) ----------

def record(ledger: Path, post: Path, approved_by: str, kind: str = "post", now: datetime | None = None,
           media_sha256: str = "") -> str:
    """Write a yes for one file. Called only from the owner's own decision, never by an agent."""
    ig = Path(ledger).parent.parent
    digest = file_hash(post)
    t = _now(now)
    _write(ig, {"at": t.isoformat(timespec="seconds"), "id": f"{PREFIX.get(kind, 'X')}-{digest[:6]}", "kind": kind,
                "path": _rel(ig, post), "sha256": digest, "media_sha256": media_sha256, "decision": "yes",
                "by": approved_by, "expires_at": (t + VALID_FOR.get(kind, VALID_FOR["post"])).isoformat(timespec="seconds")})
    return digest


def is_approved(ledger_or_ig: Path, post: Path, now: datetime | None = None) -> bool:
    p = Path(ledger_or_ig)
    ig = p.parent.parent if p.suffix == ".csv" else p
    return valid_yes(ig, file_hash(post), now) is not None


# ---------- items waiting for the owner ----------

def _cfg(ig: Path) -> dict:
    p = Path(ig) / "config.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except json.JSONDecodeError:
        return {}


def media_names(text: str) -> list[str]:
    """Media files a post pack names in its header: 'Media: a.mp4' (comma separated for carousels) and 'Cover: x.jpg'."""
    out = []
    for key in ("Media", "Cover"):
        m = re.search(rf"^\s*{key}\s*:\s*(.+?)\s*$", text, re.M | re.I)
        if m and m.group(1).strip().lower() not in ("", "none", "-", "<file>"):
            out += [x.strip() for x in m.group(1).split(",") if x.strip()]
    return out


MEDIA_TYPES = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png"}


def media_file(inbox: Path | str, name: str) -> tuple[Path | None, str]:
    """(path, "") for a media file that may be sent, else (None, why). It must be a plain name of an allowed type, a
    regular readable file directly inside the edited inbox, and not a symlink (D-16: nothing from outside the inbox)."""
    from smm.checker import safe_name
    if not inbox or not Path(inbox).is_dir():
        return None, "no edited inbox"
    if not safe_name(name):
        return None, "not a plain file name"
    if Path(name).suffix.lower() not in MEDIA_TYPES:
        return None, f"type {Path(name).suffix or '?'} not allowed (mp4, mov, m4v, jpg, jpeg, png)"
    f = Path(inbox) / name
    if f.is_symlink():
        return None, "a symlink (refused)"
    if not f.is_file():
        return None, "missing"
    if f.resolve().parent != Path(inbox).resolve():
        return None, "outside the edited inbox"
    if not os.access(f, os.R_OK):
        return None, "not readable"
    return f, ""


def media_state(ig: Path, text: str) -> tuple[list[str], str]:
    """(missing or refused file names, joined sha256 of the good ones) for a post's media in the edited inbox (D-16)."""
    names = media_names(text)
    inbox = _cfg(ig).get("edited_inbox", "")
    missing, shas = [], []
    for n in names:
        f, why = media_file(inbox, n)
        if f is None:
            missing.append(n if why == "missing" else f"{n} ({why})")
        else:
            shas.append(f"{n}:{file_hash(f)}")
    return missing, ";".join(shas)


WITHDRAW_FIELDS = ["time", "path", "sha256", "why", "status", "note"]


def _in_postiz(ig: Path, sha: str) -> bool:
    """True when this version is (or may be) waiting in Postiz: its last board/postiz_log.csv row is queue or sending."""
    log = Path(ig) / "board" / "postiz_log.csv"
    last = ""
    if log.exists():
        with log.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("sha256") == sha:
                    last = r.get("mode", "")
    return last in ("queue", "sending")


def request_withdraw(ig: Path, path: str, sha: str, why: str, t: datetime) -> bool:
    """The owner said no to, or edited, a version that is already in Postiz: list it in board/postiz_withdraw.csv.
    tools/postiz_publish.py withdraw deletes it from Postiz (smm.approve runs it at once; every tick retries). Returns True
    when a withdraw was listed."""
    if not _in_postiz(ig, sha):
        return False
    p = Path(ig) / "board" / "postiz_withdraw.csv"
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=WITHDRAW_FIELDS)
        if new:
            w.writeheader()
        w.writerow({"time": t.isoformat(timespec="seconds"), "path": path, "sha256": sha, "why": why, "status": "pending", "note": ""})
    journal.note(Path(ig).parent, p)
    return True


def pending_withdraws(ig: Path) -> list[dict]:
    """Latest row per sha in board/postiz_withdraw.csv whose status is pending."""
    p = Path(ig) / "board" / "postiz_withdraw.csv"
    last: dict[str, dict] = {}
    if p.exists():
        with p.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last[r["sha256"]] = r
    return [r for r in last.values() if r.get("status") == "pending"]


def _review_says_pass(ig: Path, glob: str, needle: str, newer_than: float) -> str:
    """'pass', 'fail' or '' (no review yet) from the newest review file newer than the item."""
    files = sorted((Path(ig) / "checks").glob(glob), key=lambda f: f.stat().st_mtime)
    for f in reversed(files):
        if f.stat().st_mtime + 1 < newer_than:
            break
        t = f.read_text(encoding="utf-8", errors="ignore")
        if needle:
            line = next((l for l in t.splitlines() if needle in l), "")
            if not line:
                continue
            return "fail" if re.search(r"\b(REJECT|FAIL)\b", line, re.I) else "pass" if re.search(r"\bPASS\b", line, re.I) else ""
        return "fail" if REVIEW_FAIL.search(t) else "pass" if re.search(r"verdict\**\s*:\s*\**\s*pass", t, re.I) else ""
    return ""


def items(ig: Path, niche: str | None = None) -> list[dict]:
    """Every item the owner could answer now (posts, plan, pillars, reply drafts) at its current version."""
    from smm import checker, community
    ig = Path(ig)
    out: list[dict] = []
    for post in sorted(ig.glob("pack/*/post_*.md")):
        text = post.read_text(encoding="utf-8")
        sha = file_hash(post)
        rel = _rel(ig, post)
        problems = checker.check(text, regulated=niche)
        week_rel = "/".join(post.parts[-2:])
        review = _review_says_pass(ig, "IG_pack_*.md", week_rel, post.stat().st_mtime)
        missing, _ = media_state(ig, text)
        title = (text.splitlines() or [""])[0].lstrip("# ").strip()
        out.append({"id": f"P-{sha[:6]}", "kind": "post", "path": rel, "sha256": sha, "title": title, "text": text,
                    "problems": problems, "review": review, "missing_media": missing,
                    "ready": not problems and review == "pass"})
    plans = sorted(ig.glob("plans/IG_plan_*.md"))
    if plans:
        plan = plans[-1]
        sha = file_hash(plan)
        review = _review_says_pass(ig, "IG_plan_review_*.md", "", plan.stat().st_mtime)
        out.append({"id": f"W-{sha[:6]}", "kind": "plan", "path": _rel(ig, plan), "sha256": sha,
                    "title": f"Weekly plan {plan.stem[8:]}", "text": plan.read_text(encoding="utf-8"),
                    "problems": [], "review": review, "missing_media": [], "ready": review == "pass"})
    pillars = sorted(ig.glob("plans/IG_pillars_*.md"))
    if pillars:
        p = pillars[-1]
        sha = file_hash(p)
        out.append({"id": f"M-{sha[:6]}", "kind": "pillars", "path": _rel(ig, p), "sha256": sha, "title": f"Monthly pillars {p.stem[11:]}",
                    "text": p.read_text(encoding="utf-8"), "problems": [], "review": "", "missing_media": [], "ready": True})
    srcs = community.sources(ig)
    for f in sorted(ig.glob("community/IG_*-drafts_*.md")):
        for d in community.parse_drafts(f.read_text(encoding="utf-8")):
            if not d.get("draft"):
                continue
            sha = community.item_sha(d)
            src = srcs.get(d["item"])
            problems = community.check_item(d, niche=niche) + community.check_source(d, src)
            out.append({"id": f"R-{sha[:6]}", "kind": "reply", "path": f"{_rel(ig, f)}#{d['item']}", "sha256": sha,
                        "title": f"{d.get('kind')}: {community.recipient(src, d, snippet=False)} ({d.get('label', '')})", "text": d["draft"], "draft": d,
                        "source": src, "recipient": community.recipient(src, d),
                        "recipient_short": community.recipient(src, d, snippet=False),
                        "problems": problems, "review": "", "missing_media": [], "ready": not problems})
    return out


def _queue_file(ig: Path) -> Path:
    return Path(ig) / "board" / "approval_queue.json"


def _first_seen(ig: Path, ids: list[str], now: datetime) -> dict:
    p = _queue_file(ig)
    try:
        seen = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except json.JSONDecodeError:
        seen = {}
    changed = False
    for i in ids:
        if i not in seen:
            seen[i] = now.isoformat(timespec="seconds")
            changed = True
    if changed:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(seen, indent=1), encoding="utf-8")
        journal.note(Path(ig).parent, p)
    return seen


def pending(ig: Path, niche: str | None = None, now: datetime | None = None) -> list[dict]:
    """Items ready for the owner and not yet answered, oldest first, each with 'expired' (True after 48 h unanswered)."""
    from smm import community
    t = _now(now)
    sent = community.sent_shas(ig)
    ready = [i for i in items(ig, niche) if i["ready"] and not latest(ig, i["sha256"]) and i["sha256"] not in sent]
    seen = _first_seen(ig, [i["id"] for i in ready], t)
    for i in ready:
        i["first_seen"] = seen.get(i["id"], t.isoformat())
        age = t - datetime.fromisoformat(i["first_seen"])
        i["expired"] = i["kind"] in ("post", "reply") and age > PENDING_EXPIRES
        i["expired_why"] = "48h" if i["expired"] else ""
        if i["kind"] == "reply" and community.window_closed_src(i["draft"], i.get("source"), t):
            i["expired"], i["expired_why"] = True, "window"
    return sorted(ready, key=lambda i: i["first_seen"])


def find(ig: Path, item_id: str, niche: str | None = None) -> dict | None:
    item_id = item_id.strip().upper()
    hits = [i for i in items(ig, niche) if i["id"].upper() == item_id]
    return hits[0] if hits else None


def relist(ig: Path, item_id: str, now: datetime | None = None) -> None:
    """Restart the 48 h clock of an expired item (the IG Manager lists it again in the next pack)."""
    p = _queue_file(ig)
    seen = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    hit = next((k for k in seen if k.upper() == item_id.strip().upper()), item_id.strip())
    seen[hit] = _now(now).isoformat(timespec="seconds")
    p.write_text(json.dumps(seen, indent=1), encoding="utf-8")
    journal.note(Path(ig).parent, p)


class Refused(Exception):
    pass


def decide(ig: Path, item_id: str, decision: str, by: str, why: str = "", new_text: str | None = None,
           niche: str | None = None, now: datetime | None = None) -> dict:
    """Record the owner's answer for one item. decision: yes | no | edit (edit = his own new text, approved as given).

    Channel-agnostic: chat (smm.approve CLI, run by CUE) today, a Telegram bot later. Returns the ledger row written.
    Raises Refused with a plain reason when the item cannot be approved as asked.
    """
    from smm import checker, community
    ig = Path(ig)
    t = _now(now)
    item = find(ig, item_id, niche)
    if not item:
        raise Refused(f"no item {item_id} at its current version (it may have changed: run list again)")
    if decision not in ("yes", "no", "edit"):
        raise Refused("decision must be yes, no or edit")
    if decision == "no":
        row = {"at": t.isoformat(timespec="seconds"), "id": item["id"], "kind": item["kind"], "path": item["path"],
               "sha256": item["sha256"], "decision": "no", "by": by, "why": why[:300]}
        _write(ig, row)
        if item["kind"] == "post":
            row["withdraw"] = request_withdraw(ig, item["path"], item["sha256"], "owner said no", t)
        return row
    old_post = (item["path"], item["sha256"]) if item["kind"] == "post" and decision == "edit" else None
    if decision == "edit":
        if new_text is None:
            raise Refused("edit needs the new text (--file)")
        backup = ig / "board" / "edits"
        backup.mkdir(parents=True, exist_ok=True)
        stamp = t.strftime("%Y%m%dT%H%M%S")
        if item["kind"] == "reply":
            fpath, _, iid = item["path"].partition("#")
            f = ig / fpath
            shutil.copy(f, backup / f"{stamp}_{Path(fpath).name}")
            journal.note(ig.parent, backup / f"{stamp}_{Path(fpath).name}")
            community.replace_draft(f, iid, new_text.strip(), old_text=item["draft"].get("draft"))
            d = dict(item["draft"], draft=new_text.strip())
            item = dict(item, sha256=community.item_sha(d), draft=d, text=d["draft"],
                        problems=community.check_item(d, niche=niche) + community.check_source(d, item.get("source")))
        else:
            f = ig / item["path"]
            shutil.copy(f, backup / f"{stamp}_{f.name}")
            journal.note(ig.parent, backup / f"{stamp}_{f.name}")
            f.write_text(new_text, encoding="utf-8")
            probs = checker.check(new_text, regulated=niche) if item["kind"] == "post" else []
            item = dict(item, sha256=file_hash(f), text=new_text, problems=probs)
        item["id"] = f"{PREFIX[item['kind']]}-{item['sha256'][:6]}"
    if item["problems"]:
        raise Refused("checks fail, fix first: " + "; ".join(item["problems"][:5]))
    if decision == "yes" and item["kind"] in ("post", "plan") and item.get("review") != "pass":
        raise Refused("not reviewed yet, or the review rejected this version (only reviewed items can be approved; "
                      "an owner edit is his own version and needs no review)")
    if decision == "yes":
        seen = json.loads(_queue_file(ig).read_text(encoding="utf-8")) if _queue_file(ig).exists() else {}
        first = next((v for k, v in seen.items() if k.upper() == item["id"].upper()), None)
        if item["kind"] in ("post", "reply") and first and t - datetime.fromisoformat(first) > PENDING_EXPIRES:
            raise Refused("expired: waited more than 48 h. Ask the IG Manager to list it again (smm.approve relist)")
        if item["kind"] == "reply" and community.window_closed_src(item["draft"], item.get("source"), t):
            raise Refused("Instagram's reply window has closed for this message (F16); it cannot be sent")
    media = ""
    if item["kind"] == "post":
        missing, media = media_state(ig, item["text"])
        if missing:
            raise Refused("media not in the edited inbox yet (INPUT/02_EDITED): " + ", ".join(missing))
    row = {"at": t.isoformat(timespec="seconds"), "id": item["id"], "kind": item["kind"], "path": item["path"],
           "sha256": item["sha256"], "media_sha256": media, "decision": "yes", "by": by,
           "expires_at": (plan_expiry(t) if item["kind"] == "plan" else t + VALID_FOR[item["kind"]]).isoformat(timespec="seconds"),
           "why": why[:300]}
    _write(ig, row)
    if old_post and old_post[1] != row["sha256"]:
        row["withdraw"] = request_withdraw(ig, old_post[0], old_post[1], f"owner edited it (new version {row['id']})", t)
    return row


def approved(ig: Path, kind: str, now: datetime | None = None) -> list[dict]:
    """Valid yes rows of one kind (newest decision per sha, not expired)."""
    out, seen = [], set()
    for r in reversed(rows(ig)):
        if r["kind"] != kind or r["sha256"] in seen:
            continue
        seen.add(r["sha256"])
        if valid_yes(ig, r["sha256"], now):
            out.append(r)
    return list(reversed(out))


def plan_pass(ig: Path, now: datetime | None = None) -> dict | None:
    """The yes for THIS week's plan: the newest plans/IG_plan_*.md at its current sha, still valid. An older plan's yes
    never counts for a newer plan (the Sunday pass is tied to that plan file)."""
    plans = sorted(Path(ig).glob("plans/IG_plan_*.md"))
    if not plans:
        return None
    return valid_yes(ig, file_hash(plans[-1]), now)


def plan_expiry(t: datetime) -> datetime:
    """A plan yes lasts until the next Sunday 10:00 IST, when the next plan is written (at most 7 days)."""
    from zoneinfo import ZoneInfo
    ist = t.astimezone(ZoneInfo("Asia/Kolkata"))
    days = (6 - ist.weekday()) % 7
    end = (ist + timedelta(days=days)).replace(hour=10, minute=0, second=0, microsecond=0)
    if end <= ist:
        end += timedelta(days=7)
    return end.astimezone(timezone.utc)
