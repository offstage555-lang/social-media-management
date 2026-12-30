"""The two LinkedIn second yeses (LD-03, LD-05; constitution LC-03, LC-10), recorded only from the owner's (or the host's)
exact words through CUE (`smm.cue done <id> yes|no`, D-33/D-35), in protected files only Python writes:

  board/li_host_yes.csv          the HOST's own yes for one exact HOST post version (sha256), needed when the host is not
                                 the owner (profile platforms.linkedin.host_approves: host). Question LQ-host-<sha8>.
                                 Valid 48 h, like the owner's yes (C1).
  board/li_guest_permissions.csv a guest's permission to be tagged (their company Page mention in our copy, a person
                                 @mention or a Collaborative Post invite by the owner by hand). Question LQ-guest-<hash>.
                                 Also each company Page that is not ours and is @mentioned in a post, keyed by its
                                 organization id ("org:<id>"), whatever the post's agent-written 'Guest:' line says (V3 LI-M2).
                                 Question LQ-org-<id>.
  LI_HOST_PIN_VERIFIER (.env)    the host's PIN verifier (salted scrypt), only in the account's local secrets store:
                                 when the host is not the owner, only tools/li_host_yes.py, with the PIN the host types
                                 himself, records his yes; CUE's chat cannot (V3 LI-L2). Sets, resets and wrong tries:
                                 board/li_host_pin_events.csv (append-only, Python only).

Anything but the exact word records nothing (V3). Agents cannot write these files (platform.json "protected": the
sandbox reverts a change) and answer_question refuses inside an agent run.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timedelta
from pathlib import Path

from smm_core import checker, fileio, profile

ORG_MENTION = re.compile(r"@\[([^\]]{1,100})\]\((urn:li:organization:(\d{1,20}))\)")
HOST_BY = "host-pin"                      # the only 'by' that counts as the host's own yes when the host is not the owner

HOST_YES = "board/li_host_yes.csv"
GUESTS = "board/li_guest_permissions.csv"
HOST_FIELDS = ["time", "sha256", "path", "word", "by"]
GUEST_FIELDS = ["time", "guest", "status", "by", "words"]
VALID = timedelta(hours=48)


def host_approves() -> str:
    v = str(profile.get(profile.current(), "platforms.linkedin.host_approves", "owner") or "owner").strip().lower()
    return "host" if v == "host" else "owner"


def host_rows(li: Path) -> list[dict]:
    """The recorded host answers. When the host is not the owner only those from his own PIN path count: an owner answer
    can never stand in for the host's own yes (V3 LI-L2)."""
    rows = fileio.read_rows(Path(li) / HOST_YES)
    return [r for r in rows if r.get("by") == HOST_BY] if host_approves() == "host" else rows


def host_yes(li: Path, sha: str, now: datetime | None = None) -> dict | None:
    now = now or fileio.utcnow()
    last = None
    for r in host_rows(li):
        if r.get("sha256") == sha:
            last = r
    if not last or last.get("word") != "yes":
        return None
    t = fileio.parse_time(last.get("time", ""))
    return last if t and now - t <= VALID else None


def host_state(li: Path, sha: str, now: datetime | None = None) -> str:
    """'' (never asked), 'yes' (a valid yes), 'expired' (his yes ran out before the post went: ask again, V3 LI-1) or 'no'."""
    last = None
    for r in host_rows(li):
        if r.get("sha256") == sha:
            last = r
    if not last:
        return ""
    if last.get("word") != "yes":
        return "no"
    return "yes" if host_yes(li, sha, now) else "expired"


def host_answered(li: Path, sha: str, now: datetime | None = None) -> bool:
    """True when the host's latest answer still stands (a valid yes, or a no). An expired yes is asked again."""
    return host_state(li, sha, now) in ("yes", "no")


def record_host(li: Path, sha: str, path: str, word: str, by: str, now: datetime | None = None) -> None:
    if by == HOST_BY:
        raise PermissionError("the host's own yes is recorded only with his PIN (record_host_pin)")
    _record_host(li, sha, path, word, by, now)


def record_host_pin(li: Path, sha: str, path: str, word: str, pin: str, now: datetime | None = None) -> None:
    """The host's own answer, through tools/li_host_yes.py with the PIN he types himself (V3 LI-L2)."""
    import os
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot answer for the host")
    if word not in ("yes", "no"):
        raise ValueError("exactly yes or no")
    if locked(li, now):
        raise PermissionError(f"the host PIN is locked for an hour after {LOCK_TRIES} wrong tries: nothing recorded")
    if not pin_ok(li, pin, now):
        raise PermissionError("wrong host PIN: nothing recorded")
    _record_host(li, sha, path, word, HOST_BY, now)


def _record_host(li: Path, sha: str, path: str, word: str, by: str, now: datetime | None = None) -> None:
    fileio.append_row(Path(li) / HOST_YES, HOST_FIELDS, {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"),
                                                         "sha256": sha, "path": path, "word": word, "by": by[:80]})


def guest_key(name: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", (name or "").lower()).split())


def guest_qid(name: str) -> str:
    return "LQ-guest-" + hashlib.sha256(guest_key(name).encode()).hexdigest()[:8]


def guests(li: Path) -> dict[str, dict]:
    """Latest recorded answer per guest (normalised name): {"guest", "status": granted|declined, ...}."""
    out: dict[str, dict] = {}
    for r in fileio.read_rows(Path(li) / GUESTS):
        k = guest_key(r.get("guest", ""))
        if k:
            out[k] = r
    return out


def guest_granted(li: Path, name: str) -> bool:
    r = guests(li).get(guest_key(name))
    return bool(r) and r.get("status") == "granted"


def record_guest(li: Path, name: str, status: str, by: str, words: str, now: datetime | None = None) -> None:
    fileio.append_row(Path(li) / GUESTS, GUEST_FIELDS, {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"),
                                                        "guest": name.strip()[:80], "status": status, "by": by[:80], "words": words[:40]})


def pending_guests(li: Path) -> list[str]:
    """Guests named in current pack posts with 'Guest consent: pending' and no recorded answer yet."""
    from smm_core import approval
    seen = guests(li)
    out = []
    for f in approval.post_files(Path(li)):
        try:
            t = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        g = checker.field(t, "Guest").strip()
        if g and g.lower() not in ("none", "-", "n/a") and checker.field(t, "Guest consent").strip().lower() == "pending" \
                and guest_key(g) not in seen and g not in out:
            out.append(g)
    return out


# -- company Pages we mention (V3 LI-M2) -------------------------------------------------------------------------------

def own_orgs(li: Path) -> set[str]:
    """Our own company Page ids: config platforms.linkedin.page_id and the .env's LI_ORG_URN (an id, not a secret)."""
    acc = Path(li).parent
    out = set()
    cfg = fileio.load_json(acc / "config.json", {}) or {}
    v = str(((cfg.get("platforms") or {}).get("linkedin") or {}).get("page_id") or "").strip()
    if v.isdigit():
        out.add(v)
    try:
        for line in (acc / ".env").read_text(encoding="utf-8", errors="ignore").splitlines():
            k, _, val = line.partition("=")
            m = re.fullmatch(r"urn:li:organization:(\d{1,20})", val.strip().strip('"'))
            if k.strip() == "LI_ORG_URN" and m:
                out.add(m.group(1))
    except OSError:
        pass
    return out


def foreign_orgs(li: Path, text: str) -> list[tuple[str, str]]:
    """(name, organization id) of every company Page @mentioned in the text that is not ours, read from the text itself
    (never from the 'Guest:' line an agent wrote)."""
    mine = own_orgs(li)
    out = []
    for name, _urn, oid in ORG_MENTION.findall(text or ""):
        if oid not in mine and (name, oid) not in out:
            out.append((name, oid))
    return out


def org_key(oid: str) -> str:
    return f"org:{oid}"


def org_qid(oid: str) -> str:
    return f"LQ-org-{oid}"


def org_state(li: Path, oid: str) -> str:
    r = guests(li).get(guest_key(org_key(oid)))
    return (r or {}).get("status", "")


def org_granted(li: Path, oid: str) -> bool:
    return org_state(li, oid) == "granted"


def pending_orgs(li: Path) -> list[tuple[str, str]]:
    """Company Pages (not ours) mentioned in current pack or approved posts with no recorded answer yet."""
    from smm_core import approval
    out: list[tuple[str, str]] = []
    files = list(approval.post_files(Path(li)))
    for row in approval.approved(Path(li), "post", fileio.utcnow()):
        files.append(Path(li) / row["path"])
    for f in files:
        try:
            t = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for name, oid in foreign_orgs(li, t):
            if not org_state(li, oid) and oid not in [o for _, o in out]:
                out.append((name, oid))
    return out


# -- the host's PIN (V3 LI-L2, round 2 L2-1/L2-2) ------------------------------------------------------------------
# The verifier lives ONLY in the account's local secrets store (accounts/<a>/.env, mode 0600, the same place as the
# tokens): git-ignored, never in the private state repo (state_sync ignores .env*), never in cloud state, never
# readable by an agent (Read(**/.env) is denied). A salted scrypt (N=2^15, r=8, p=1): slow on purpose. Every set,
# change, reset and wrong try is in an append-only event file (board/li_host_pin_events.csv, Python only, protected),
# and CUE's report and the host's next answer say when the PIN was reset. Limit (D-37, LD-03): on the owner's own
# machine he can delete the verifier and set a new PIN; that cannot be prevented, only made visible.

PIN_KEY = "LI_HOST_PIN_VERIFIER"
PIN_EVENTS = "board/li_host_pin_events.csv"
PIN_EVENT_FIELDS = ["time", "event", "by", "note"]
PIN_MIN = 8
KDF_N, KDF_R, KDF_P = 2 ** 15, 8, 1
LOCK_TRIES, LOCK_FOR = 5, timedelta(hours=1)


def _env(li: Path) -> Path:
    return Path(li).parent / ".env"


def _kdf(pin: str, salt: bytes, n: int = KDF_N, r: int = KDF_R, p: int = KDF_P) -> str:
    return hashlib.scrypt(pin.encode(), salt=salt, n=n, r=r, p=p, dklen=32, maxmem=256 * 1024 * 1024).hex()


def _verifier(li: Path) -> dict | None:
    v = fileio.read_env(_env(li)).get(PIN_KEY, "")
    parts = v.split("$")
    if len(parts) != 6 or parts[0] != "scrypt":
        return None
    try:
        return {"n": 2 ** int(parts[1]), "r": int(parts[2]), "p": int(parts[3]), "salt": bytes.fromhex(parts[4]), "hash": parts[5]}
    except ValueError:
        return None


def pin_events(li: Path) -> list[dict]:
    return fileio.read_rows(Path(li) / PIN_EVENTS)


def _event(li: Path, event: str, by: str = "", note: str = "") -> None:
    fileio.append_row(Path(li) / PIN_EVENTS, PIN_EVENT_FIELDS, {"time": fileio.utcnow().isoformat(timespec="seconds"),
                                                                "event": event, "by": by[:40], "note": note[:120]})


def pin_set(li: Path) -> bool:
    return _verifier(li) is not None


def locked(li: Path, now: datetime | None = None) -> bool:
    """LOCK_TRIES wrong PINs within LOCK_FOR lock the PIN for LOCK_FOR after the last one (no offline speed online)."""
    now = now or fileio.utcnow()
    wrong = [fileio.parse_time(r["time"]) for r in pin_events(li) if r.get("event") == "wrong_pin"]
    wrong = [t for t in wrong if t and now - t < LOCK_FOR]
    return len(wrong) >= LOCK_TRIES


def set_pin(li: Path, pin: str, old_ok: bool = False, by: str = "host") -> str:
    """Store a new verifier. Returns the event: 'set' (first PIN), 'changed' (the old PIN was given) or 'reset' (a PIN
    existed before, by the event file or earlier host answers, and the old one was not given)."""
    import os
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot set the host PIN")
    if len(pin) < PIN_MIN:
        raise ValueError(f"the host PIN needs {PIN_MIN} or more characters (a passphrase is best)")
    had = pin_set(li) or any(r.get("event") in ("set", "changed", "reset") for r in pin_events(li)) \
        or any(r.get("by") == HOST_BY for r in fileio.read_rows(Path(li) / HOST_YES))
    event = "changed" if (had and old_ok) else ("reset" if had else "set")
    salt = os.urandom(16)
    fileio.set_env_key(_env(li), PIN_KEY, f"scrypt${KDF_N.bit_length() - 1}${KDF_R}${KDF_P}${salt.hex()}${_kdf(pin, salt)}")
    (Path(li) / "board" / "li_host_pin.json").unlink(missing_ok=True)       # round 1's file, synced in cloud mode: gone
    _event(li, event, by)
    from smm_core import journal
    journal.note(Path(li).parent, Path(li) / PIN_EVENTS)
    return event


def pin_ok(li: Path, pin: str, now: datetime | None = None) -> bool:
    import hmac
    v = _verifier(li)
    if v is None or locked(li, now):
        return False
    try:
        good = hmac.compare_digest(_kdf(pin, v["salt"], v["n"], v["r"], v["p"]), v["hash"])
    except (ValueError, MemoryError):
        good = False
    if not good:
        _event(li, "wrong_pin")
    return good


def last_reset(li: Path) -> dict | None:
    """The newest PIN reset (set without the old PIN after a PIN existed), or None."""
    rs = [r for r in pin_events(li) if r.get("event") == "reset"]
    return rs[-1] if rs else None


def reset_since_last_answer(li: Path) -> dict | None:
    """A reset after the host's last own answer: shown to the host at his next answer."""
    r = last_reset(li)
    if not r:
        return None
    answers = [x.get("time", "") for x in fileio.read_rows(Path(li) / HOST_YES) if x.get("by") == HOST_BY]
    return r if not answers or max(answers) < r.get("time", "") else None
