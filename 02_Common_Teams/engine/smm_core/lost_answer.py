"""One rule for every sender (VERIFY_FB R2-H1): after a send whose answer was lost (network, timeout, HTTP 5xx, or a
run that stopped mid-call), only the LOOKUP ("is it already there?") is ever retried, with backoff. A lookup that
fails, is refused or is unclear never counts as "not there" (fail closed), and neither does a clean, empty lookup (a new
post or video can take time to appear, or Meta/Google may change its text): the item stays "checking", and after CAP
lookups it is "held" for the owner (CUE To do), who decides with one exact word. Once an answer was lost, the system
NEVER sends that item again by itself (V3 R4-H1); only his exact "resend" allows exactly one more attempt. Used by the Facebook sender, the IG/FB reply senders and the YouTube API upload."""
from __future__ import annotations

from datetime import datetime, timedelta

from smm_core import fileio

WAIT = timedelta(minutes=10)      # backoff between lookups: 10, 20, 40, 80 min
CAP = 5                           # lookups before the item is held for the owner
OPEN = ("sending", "unsure", "checking")


def since_open(rows: list[dict], key: str = "status") -> list[dict]:
    """The rows of one version since its last try began (the last 'sending' row; else all)."""
    start = max((i for i, r in enumerate(rows) if r.get(key) == "sending"), default=0)
    return rows[start:]


def state(rows: list[dict], now: datetime, key: str = "status") -> tuple[bool, int, datetime]:
    """(lookup due now?, lookups done so far, time of the first try) for the rows of one version ('key' names the
    status column: 'status', or 'mode' in the YouTube API log)."""
    hist = since_open(rows, key)
    checks = [r for r in hist if r.get(key) == "checking"]
    first = (fileio.parse_time(hist[0].get("time", "")) if hist else None) or now - timedelta(days=1)
    if checks:
        last = fileio.parse_time(checks[-1].get("time", "")) or first
        if now < last + WAIT * (2 ** (len(checks) - 1)):
            return False, len(checks), first
    return True, len(checks), first


def after_unclear(done: int) -> str:
    """The status to log after one more failed, refused or unclear lookup."""
    return "held" if done + 1 >= CAP else "checking"


LOST = ("unsure", "checking", "held")


def auto_blocked(rows: list[dict], key: str = "status", resend_note: str = "resend") -> bool:
    """The hard cap (V3 R4) on the sender's own log: True when, since the owner's last 'resend', an answer was lost
    (a row unsure, checking or held). A stale 'sending' row always goes to 'checking' first (the sender's resolve
    step), so it is covered too. The attempt ledger below is the second, independent record."""
    start = 0
    for i, r in enumerate(rows):
        if resend_note in str(r.get("note", "")) and "owner" in str(r.get("note", "")):
            start = i + 1
    return any(r.get(key) in LOST for r in rows[start:])


# ---------- the attempt ledger (V3 R5-M1): a second, append-only record of every automatic send attempt ----------
# board/send_attempts.csv in the platform's data folder (engine PROTECTED: an agent's write is reverted). Every sender
# writes 'start' BEFORE the call and 'sent' / 'refused' (a clean no: nothing was made) / 'lost' after it; the owner's
# exact words add 'owner_resend' / 'owner_posted' / 'owner_drop'; 'taken_back' = the system itself deleted it from Postiz
# (D-24 missed slot, pause/cancel), which opens one new create. A sender log that is missing, short or rewritten can
# then never look like "not sent": the ledger still has the start.
LEDGER = "board/send_attempts.csv"
LEDGER_COPY = "board/send_attempts_copy.csv"   # V3 R6: a second copy, so two records deleted together still mean "held"
LEDGER_FIELDS = ["time", "key", "sender", "event", "note"]


def post_key(sha: str) -> str:
    """ONE key per approved post version for every sender (Postiz, the FB Graph fallback, the YT Data API): switching
    the sender never resets a lost answer (V3 R6-M1)."""
    return "post:" + sha
RESULTS = ("sent", "refused", "lost", "owner_posted", "owner_drop")


def record(data_dir, key: str, sender: str, event: str, note: str = "", now: datetime | None = None) -> None:
    from pathlib import Path
    row = {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"), "key": key, "sender": sender, "event": event,
           "note": note[:150]}
    for f in (LEDGER, LEDGER_COPY):
        fileio.append_row(Path(data_dir) / f, LEDGER_FIELDS, row)


def ledger(data_dir, key: str) -> list[dict]:
    """The key's rows from both copies (union, in order): one copy deleted, cut or rewritten loses nothing."""
    from pathlib import Path
    a, b = ([r for r in fileio.read_rows(Path(data_dir) / f) if r.get("key") == key and r.get("event")] for f in (LEDGER, LEDGER_COPY))
    base, other = (a, b) if len(a) >= len(b) else (b, a)          # the fuller copy, in its own (write) order, plus
    seen = {(r.get("time"), r.get("event"), r.get("sender"), r.get("note")) for r in base}   # any row only the other has
    return base + [r for r in other if (r.get("time"), r.get("event"), r.get("sender"), r.get("note")) not in seen]


def decided(data_dir, key: str) -> bool:
    """True when the owner's word or a found/sent result came after the item was held (its question is answered)."""
    rows = ledger(data_dir, key)
    return bool(rows) and rows[-1].get("event") in ("owner_resend", "owner_posted", "owner_drop", "sent")


def ledger_state(data_dir, key: str) -> str:
    """'' (no automatic attempt since the owner's last resend), 'sent', 'dropped', 'refused' (the last try was a clean
    no: it may be tried again within the sender's own limit), or 'unknown' (a start with no result, or a lost answer:
    the item is held for the owner, never sent again by itself). Each owner resend allows exactly one more attempt."""
    rows = ledger(data_dir, key)
    start = max((i + 1 for i, r in enumerate(rows) if r.get("event") in ("owner_resend", "taken_back")), default=0)
    state = ""
    for r in rows[start:]:
        ev = r.get("event")
        if ev == "start":
            state = "unknown"                     # until its result is written
        elif ev in ("sent", "owner_posted"):
            state = "sent"
        elif ev == "owner_drop":
            state = "dropped"
        elif ev == "refused" and state == "unknown":
            state = "refused"
        elif ev == "lost":
            state = "unknown"
    if any(r.get("event") == "lost" for r in rows[start:]) and state == "refused":
        state = "unknown"                         # a lost answer since the owner's resend: still his decision
    return state


def may_send(data_dir, key: str) -> bool:
    """True only when no attempt is open or lost since the owner's last resend (clean refusals may be retried)."""
    return ledger_state(data_dir, key) in ("", "refused")
