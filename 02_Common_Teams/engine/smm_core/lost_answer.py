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
LEDGER_FIELDS = ["time", "key", "sender", "event", "note", "okey", "osig", "seq", "prev", "mac"]
SIGNED_EVENTS = ("owner_resend", "taken_back")  # the rows that open one more create: they must be chain links
# Round 3 (FR3-M1): EVERY row is now a link of the chain (a start or lost row cut away is caught by the anchor), and in
# owner mode an owner_resend counts only with the owner's own signature (smm_core.owner; CUE's chat word is a request
# until `smm.approve sign`). Rows of older builds with no mac at all still count when they only HOLD (start, lost, ...).


def _signed_event(r: dict) -> bool:
    return r.get("event") in SIGNED_EVENTS


def post_key(sha: str) -> str:
    """ONE key per approved post version for every sender (Postiz, the FB Graph fallback, the YT Data API): switching
    the sender never resets a lost answer (V3 R6-M1)."""
    return "post:" + sha
RESULTS = ("sent", "refused", "lost", "owner_posted", "owner_drop")


def record(data_dir, key: str, sender: str, event: str, note: str = "", now: datetime | None = None) -> None:
    from pathlib import Path
    row = {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"), "key": key, "sender": sender, "event": event,
           "note": note[:150]}
    from smm_core import approval, owner
    name = Path(data_dir).parent.name
    if event == "owner_resend":                      # round 4: single use, bound to the attempt it answers
        row["note"] = (row["note"][:110] + f" attempt:{attempt_id(Path(data_dir), key)}")[:150]
    if event == "owner_resend" and owner.is_on(name) and owner.unlocked(name):
        nxt = _resend_seq(Path(data_dir)).next(key)      # and to this key's next signed sequence number
        row = owner.sign_row(name, Path(data_dir), "send_attempts", LEDGER_FIELDS, {k: row.get(k, "") for k in LEDGER_FIELDS}, *nxt)
    for f in (LEDGER, LEDGER_COPY):                 # each copy its own chain
        try:
            approval.signed_append(Path(data_dir), Path(data_dir) / f, LEDGER_FIELDS, dict(row))
        except PermissionError:
            if _signed_event(row):
                raise                               # a grant is never recorded on a blocked chain
            fileio.append_row(Path(data_dir) / f, LEDGER_FIELDS, row)   # a holding row is never lost (blocked chain:
            # kept unchained; may_send is False until the owner checks the ledger, round 3)


def _verified(data_dir, f: str) -> list[dict]:
    """The rows of one copy with every resend / taken-back row that is no link of its signed chain left out (forged,
    re-appended old row = replay, out of order, or the whole chain when the copy was cut back: round 2)."""
    from smm_core import approval, owner
    rows = fileio.read_rows(data_dir / f)
    ok = {id(r) for r in approval.chain_verify(data_dir, data_dir / f, LEDGER_FIELDS, rows)}
    name = data_dir.parent.name
    strict = owner.is_on(name)
    seq = owner.Seq()
    out = []
    for r in rows:
        if id(r) in ok:
            if r.get("event") == "owner_resend" and strict and not (
                    owner.row_ok(name, data_dir, "send_attempts", LEDGER_FIELDS, r) and seq.ok(r.get("key", ""), r)):
                continue                                   # his chat word waiting for his PIN, or a replayed signature
            out.append(r)
        elif not r.get("mac") and not r.get("seq") and not _signed_event(r):
            out.append(r)                                  # an older build's row that only holds the post: kept
    return out


def _single_use(rows: list[dict]) -> list[dict]:
    """Round 4: a resend counts once, for the attempt it answered (its signed note names that attempt): put back after a
    newer attempt, it is out of date and left out."""
    import re as _re
    out, last = [], None
    for r in rows:
        if r.get("event") == "owner_resend":
            m = _re.search(r"attempt:([0-9a-f]{12}|none)", str(r.get("note", "")))
            if m and m.group(1) != (_attempt_id_of(last) if last else "none"):
                continue
        elif r.get("event") not in ("owner_posted", "owner_drop"):
            last = r
        out.append(r)
    return out


def _attempt_id_of(r: dict) -> str:
    import hashlib
    return hashlib.sha256(f"{r.get('time')}|{r.get('event')}|{r.get('sender')}|{r.get('note')}".encode()).hexdigest()[:12]


def attempt_id(data_dir, key: str) -> str:
    """The id of the newest automatic attempt row (start / lost / refused / sent / taken_back) of this key: a resend
    answers exactly that attempt."""
    rows = [r for r in ledger(data_dir, key) if r.get("event") not in ("owner_resend", "owner_posted", "owner_drop")]
    return _attempt_id_of(rows[-1]) if rows else "none"


def _resend_seq(d):
    from smm_core import approval, owner
    seq = owner.Seq()
    name = d.parent.name
    for r in approval.chain_rows(d, d / LEDGER, LEDGER_FIELDS):
        if r.get("event") == "owner_resend" and owner.row_ok(name, d, "send_attempts", LEDGER_FIELDS, r):
            seq.ok(r.get("key", ""), r)
    return seq


def resend_requests(data_dir) -> list[dict]:
    """owner_resend rows CUE recorded that wait for the owner's PIN (owner mode), newest per key, not yet superseded."""
    from pathlib import Path
    from smm_core import approval, owner
    d = Path(data_dir)
    name = d.parent.name
    if not owner.is_on(name):
        return []
    rows = approval.chain_rows(d, d / LEDGER, LEDGER_FIELDS)
    out = {}
    for r in rows:
        k = r.get("key", "")
        if r.get("event") == "owner_resend" and not owner.row_ok(name, d, "send_attempts", LEDGER_FIELDS, r):
            out[k] = r
        elif k in out and r.get("event") in ("owner_resend", "owner_posted", "owner_drop", "sent", "taken_back"):
            out.pop(k, None)                               # signed, or answered otherwise since
    return list(out.values())


def ledger(data_dir, key: str) -> list[dict]:
    """The key's rows from both copies (union, in order): one copy deleted, cut or rewritten loses nothing."""
    from pathlib import Path
    a, b = ([r for r in _verified(Path(data_dir), f) if r.get("key") == key and r.get("event")] for f in (LEDGER, LEDGER_COPY))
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
    rows = _single_use(ledger(data_dir, key))          # forged / replayed resend rows already left out (round 2/4)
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
    from pathlib import Path
    if blocked(Path(data_dir)):
        return False                                # a cut-back or keyless attempt ledger: held (STOP in To do)
    return ledger_state(data_dir, key) in ("", "refused")


def blocked(data_dir) -> bool:
    from pathlib import Path
    from smm_core import approval
    d = Path(data_dir)
    rel = {f"{d.name}/board/{Path(f).name}" for f in (LEDGER, LEDGER_COPY)}
    return any(x.split(":", 1)[0] in rel for x in approval.ledger_problems(d.parent))
