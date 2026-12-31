"""Posts the owner publishes by hand (route "hand", D-37; LD-04, LD-07): every newsletter edition (no API, LF-06), a poll
when no API sender is set (Postiz has no polls), and every Page post while the Page has no working sender (no Community
Management API approval yet and Postiz's linkedin-page provider not connected or refused, LD-04).

Job hand-due (hourly, Python, 0 tokens): an approved hand post gets its slot (publisher.prepare with sender "hand": every
guard, the author's one slot a day) and a row in board/li_hand_log.csv (mode queue: the slot is taken). The attempt ledger
gets a 'start' by the sender 'hand', so no other sender can ever send the same version later (D-35: a version the owner
may have posted is never sent by code). CUE's To do shows it with the exact file; the owner posts it and answers
LQ-hand-<sha8> with one exact word: posted or drop.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import approval, fileio, lost_answer, publisher

from li import post_check

LOG = "li_hand_log.csv"
FIELDS = ["time", "path", "sha256", "author", "kind", "scheduled_at", "mode", "note"]
DECISIONS = ("posted", "drop")
EARLY_POSTED = timedelta(hours=6)


def log(li: Path) -> Path:
    return Path(li) / "board" / LOG


def latest(li: Path) -> dict[str, dict]:
    out = {}
    for r in fileio.read_rows(log(li)):
        out[r.get("sha256", "")] = r
    return out


def due(root: Path, account: str, niche: str | None, now: datetime | None = None, dry: bool = False) -> list[str]:
    li = Path(root) / "accounts" / account / "linkedin"
    now = (now or fileio.utcnow()).astimezone(timezone.utc)
    if (li / "board" / "PAUSE").exists():
        return ["PAUSE: nothing new is listed for posting by hand (D-06)"]
    if os.environ.get("SMM_AGENT_RUN"):
        return ["REFUSED inside an agent run"]
    from li import cadence
    cadence.ensure_start(li, now.astimezone(cadence.profile.TZ).date())     # LD-02: the cadence's week 1 (stored once)
    have = latest(li)
    if dry:                                                   # a dry run lists each version once too
        have = {**have, **{r.get("sha256", ""): r for r in fileio.read_rows(li / "board" / "published_dryrun.csv")}}
    notes = []
    for row in approval.approved(li, "post", now):
        sha = row["sha256"]
        post = li / row["path"]
        if sha in have or not post.is_file():
            continue
        text = post.read_text(encoding="utf-8")
        if post_check.route(text) != "hand":
            continue
        if lost_answer.ledger_state(li, lost_answer.post_key(sha)) not in ("",):
            continue                                         # another sender already tried this version: never twice
        r = publisher.prepare(li, post, niche, now, check_sent=True, strict_media=not dry, dry=dry, jit=False, sender="hand")
        if not r.ok:
            if not r.reason.startswith(("already sent", publisher.ROUTED)):
                notes.append(f"{row['id']}: {r.reason[:160]}")
            continue
        f = r.payload["platform_fields"]
        rec = {"time": now.isoformat(timespec="seconds"), "path": row["path"], "sha256": sha, "author": f["author"], "kind": f["kind"],
               "scheduled_at": r.payload["scheduled_at"], "mode": "dry-run" if dry else "queue",
               "note": "the owner posts it by hand at the slot (LQ-hand)"}
        if dry:
            fileio.append_row(li / "board" / "published_dryrun.csv", ["time", "path", "sha256", "mode", "scheduled_at", "note"],
                              {k: rec[k] for k in ("time", "path", "sha256", "scheduled_at")} | {"mode": "dry-run", "note": "by hand"})
            notes.append(f"{row['id']}: dry run: by hand at {rec['scheduled_at']}")
            continue
        lost_answer.record(li, lost_answer.post_key(sha), "hand", "start", f"{f['author']} {f['kind']} by the owner", now)
        fileio.append_row(log(li), FIELDS, rec)
        _pub(li, rec, "queue", "by hand: the owner posts it at the slot")       # the slot and the media are taken
        notes.append(f"{row['id']}: by hand ({f['author'].upper()} {f['kind']}) at {rec['scheduled_at']}")
    return notes


def waiting(li: Path) -> list[dict]:
    """Hand posts listed and not answered yet: [{"qid", "path", "sha256", "author", "kind", "scheduled_at"}]."""
    return [{"qid": f"LQ-hand-{sha[:8]}", **{k: r.get(k, "") for k in ("path", "sha256", "author", "kind", "scheduled_at")}}
            for sha, r in latest(li).items() if r.get("mode") == "queue"]


def owner_decides(li: Path, sha: str, text: str, by: str, now: datetime | None = None) -> str:
    now = now or fileio.utcnow()
    last = latest(li).get(sha)
    if not last or last.get("mode") != "queue":
        raise KeyError(sha)
    word = (text or "").strip().lower()
    if word not in DECISIONS:
        raise ValueError(f"answer exactly one of: {' | '.join(DECISIONS)}")
    slot = fileio.parse_time(last.get("scheduled_at", ""))
    if word == "posted" and slot is not None and now < slot - EARLY_POSTED:
        raise ValueError(f"its slot is {slot.isoformat(timespec='minutes')}: 'posted' is taken from {EARLY_POSTED.seconds // 3600} h "
                         "before it (round 3 B R3-L4: an early 'posted' closes the edition by mistake); answer again then")
    lost_answer.record(li, lost_answer.post_key(sha), "owner", "owner_posted" if word == "posted" else "owner_drop", by, now)
    rec = {**{k: last.get(k, "") for k in FIELDS}, "time": now.isoformat(timespec="seconds"),
           "mode": "published" if word == "posted" else "owner_dropped", "note": f"owner ({by}): {word}"}
    fileio.append_row(log(li), FIELDS, rec)
    _pub(li, rec, rec["mode"], f"owner ({by}): {word} (by hand)")
    return word


PUB_FIELDS = ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"]


def _pub(li: Path, rec: dict, mode: str, note: str) -> None:
    fileio.append_row(Path(li) / "board" / "published.csv", PUB_FIELDS, {"time": rec["time"], "path": rec["path"], "sha256": rec["sha256"],
                                                                         "mode": mode, "scheduled_at": rec["scheduled_at"],
                                                                         "postiz_post_id": "", "note": note})
