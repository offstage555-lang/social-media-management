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
  LI_HOST_PIN_VERIFIER (.env)    the host's PIN verifier (salted scrypt) and LI_HOST_PIN_PUBKEY (the public half of a
                                 signing key his PIN derives; the private half is never stored): every host row is signed,
                                 and an unsigned or badly signed row is no yes (bad_host_rows, CUE's report). Both only in
                                 the account's local secrets store:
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
HOST_FIELDS = ["time", "sha256", "path", "word", "by", "key", "sig", "seq", "prev", "mac"]
GUEST_FIELDS = ["time", "guest", "status", "by", "words", "okey", "osig", "seq", "prev", "mac"]   # okey/osig: round 3
# seq/prev/mac (round 2): every row of these ledgers is a link of the account's signed hash chain (smm_core.chain):
# a row appended again (replay), out of order, forged or left after the file was cut back is no answer.
VALID = timedelta(hours=48)


def host_approves() -> str:
    v = str(profile.get(profile.current(), "platforms.linkedin.host_approves", "owner") or "owner").strip().lower()
    return "host" if v == "host" else "owner"


def host_rows(li: Path) -> list[dict]:
    """The recorded host answers. When the host is not the owner only those from his own PIN path count, and only when
    the row carries a valid signature made with the key his typed PIN derives (V3 final F-M1): a row any shell appends
    (CUE's session too) without his PIN is no yes (bad_host_rows lists it for CUE's report)."""
    from smm_core import approval
    rows = approval.chain_rows(Path(li), Path(li) / HOST_YES, HOST_FIELDS)      # links of the signed chain, in order
    if host_approves() != "host":
        return rows
    pub = _pubkey(li)
    return [r for r in rows if r.get("by") == HOST_BY and pub is not None and row_signed(r, pub)]


def bad_host_rows(li: Path) -> list[dict]:
    """Rows that claim the host's PIN path but carry no valid signature for the current key: never a yes; reported."""
    if host_approves() != "host":
        return []
    from smm_core import approval
    pub = _pubkey(li)
    rows = fileio.read_rows(Path(li) / HOST_YES)
    good = {id(r) for r in approval.chain_verify(Path(li), Path(li) / HOST_YES, HOST_FIELDS, rows)}
    out = []
    for r in rows:
        if r.get("by") != HOST_BY:
            continue
        if id(r) not in good:
            out.append(r)                              # forged, replayed, out of order or after a cut-back: reported
        elif pub is None or (r.get("key") == pub["fp"] and not row_signed(r, pub)):
            out.append(r)                              # a link with a bad host signature (a row signed under an earlier
    return out                                         # PIN's key is superseded by the PIN change, not forged)


def host_yes(li: Path, sha: str, now: datetime | None = None) -> dict | None:
    now = now or fileio.utcnow()
    last = None
    for r in host_rows(li):
        if r.get("sha256") == sha:
            last = r
    if not last or last.get("word") != "yes":
        return None
    t = fileio.parse_time(last.get("time", ""))
    if not t:
        return None
    until = t + VALID
    from smm_core import approval                     # V3 final B: like the owner's yes that stood when he answered, it lasts
    oy = None                                         # until the post's planned slot (+1 h): a 3-a-week slot past 48 h never
    for r in approval.rows(Path(li)):                 # expires unsent. A LATER owner yes never extends it; the SYSTEM
        rt = fileio.parse_time(r.get("at", ""))         # carrying that same yes to a later slot does (round 2 B)
        if r.get("sha256") != sha or rt is None:
            continue
        if rt <= t or (oy is not None and oy.get("decision") == "yes" and r.get("by") == approval.SYSTEM_BY
                       and approval.owner_yes_at(r) == approval.owner_yes_at(oy)):
            oy = r
    oe = fileio.parse_time((oy or {}).get("expires_at", "")) if (oy or {}).get("decision") == "yes" else None
    if oe and oe > until:
        until = oe
    return last if now <= until else None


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
    pub = _pubkey(li)
    if pub is None:
        raise PermissionError("no signing key for the host PIN: the host sets his PIN again (set-pin)")
    x = _secret(pin, pub["salt"], pub["n"])
    if pow(G, x, P) != pub["y"]:
        raise PermissionError("the host PIN does not match its signing key: the host sets his PIN again (set-pin)")
    row = {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"), "sha256": sha, "path": path, "word": word,
           "by": HOST_BY, "key": pub["fp"]}
    from smm_core import approval                  # the chain sets seq/prev; the host's signature covers them too

    def finish(r: dict) -> None:
        r["sig"] = _sign(x, _msg(r))
    approval.signed_append(Path(li), Path(li) / HOST_YES, HOST_FIELDS, row, finish=finish)


def _record_host(li: Path, sha: str, path: str, word: str, by: str, now: datetime | None = None) -> None:
    if by == HOST_BY:
        raise PermissionError("the host's own yes is recorded only with his PIN (record_host_pin)")
    from smm_core import approval
    approval.signed_append(Path(li), Path(li) / HOST_YES, HOST_FIELDS, {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"),
                                                                       "sha256": sha, "path": path, "word": word, "by": by[:80]})


# ---------- the host's signature (V3 final F-M1): Schnorr over RFC 3526 group 14, standard library only ----------
# An HMAC cannot be checked without keeping its key, and a kept key is a key any shell on the machine can read. So the
# PIN derives (scrypt, with its own salt) a private number x that is never stored; only the public y = g^x mod p is kept
# (.env LI_HOST_PIN_PUBKEY). The host's answer is signed with x over (question id, version sha256, path, word, time);
# the gate checks it with y. Without his PIN nobody can make a valid row; changing y is a PIN reset, logged and reported.
from smm_core.schnorr import G, P, Q, in_group  # noqa: E402,F401  (shared with the owner's signature, round 3)
from smm_core import schnorr as _sch  # noqa: E402

PUB_KEY = "LI_HOST_PIN_PUBKEY"


def _secret(pin: str, salt: bytes, n: int | None = None) -> int:
    return _sch.derive(pin, salt, b"li-host-sign", n or KDF_N)


def _msg(row: dict) -> str:
    import json                                   # length-safe (round 2): no field can shift into its neighbour
    return json.dumps(["LQ-host-" + str(row.get("sha256", ""))[:8], str(row.get("sha256", "")), str(row.get("path", "")),
                       str(row.get("word", "")), str(row.get("time", "")), str(row.get("key", "")),
                       str(row.get("seq", "")), str(row.get("prev", ""))], separators=(",", ":"))


def _sign(x: int, msg: str) -> str:
    return _sch.sign(x, msg)


def _verify(y: int, msg: str, sig: str) -> bool:
    return _sch.verify(y, msg, sig)


_VERIFIED: dict = {}


def row_signed(row: dict, pub: dict) -> bool:
    k = (row.get("sig", ""), _msg(row), pub["y"])
    if k not in _VERIFIED:
        _VERIFIED[k] = row.get("key") == pub["fp"] and _verify(pub["y"], _msg(row), row.get("sig", ""))
    return _VERIFIED[k]


def _pubkey(li: Path) -> dict | None:
    v = fileio.read_env(_env(li)).get(PUB_KEY, "")
    parts = v.split("$")
    if len(parts) == 3 and parts[0] == "schnorr1":           # round 1 keys: scrypt N = 2^15
        parts = ["schnorr2", "15", parts[1], parts[2]]
    if len(parts) != 4 or parts[0] != "schnorr2":
        return None
    try:
        n = 2 ** int(parts[1])
        y = int(parts[3], 16)
        fp = hashlib.sha256(parts[3].encode()).hexdigest()[:16]
        salt = bytes.fromhex(parts[2])
    except ValueError:
        return None
    if not in_group(y) or not 2 ** 14 <= n <= 2 ** 18:          # round 4 C4-5: never a KDF this machine cannot run
        return None
    # the key must be the one the last PIN set logged in the SIGNED chain of PIN events: a key swapped in .env, or a
    # forged/replayed 'set' event, is no key
    keyed = [r for r in pin_events(li, signed=True) if r.get("event") in ("set", "changed", "reset") and str(r.get("note", "")).startswith("key ")]
    if not keyed or keyed[-1]["note"][4:].strip() != fp:
        return None
    return {"salt": salt, "y": y, "fp": fp, "n": n}


def key_problem(li: Path) -> str:
    """'' when the host's signing key is fine, else why no host yes counts now (CUE's To do)."""
    if host_approves() != "host" or not pin_set(li):
        return ""
    if fileio.read_env(_env(li)).get(PUB_KEY, "") and _pubkey(li) is None:
        return "the host's signing key in .env is not the one his last PIN set logged (changed outside li_host_yes.py)"
    if not fileio.read_env(_env(li)).get(PUB_KEY, ""):
        return "no signing key for the host PIN (set before the signed yes): the host runs set-pin once more"
    return ""


def guest_key(name: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", (name or "").lower()).split())


def guest_qid(name: str) -> str:
    return "LQ-guest-" + hashlib.sha256(guest_key(name).encode()).hexdigest()[:8]


def guests(li: Path) -> dict[str, dict]:
    """Latest recorded answer per guest (normalised name): {"guest", "status": granted|declined, ...}."""
    from smm_core import approval
    out: dict[str, dict] = {}
    from smm_core import owner
    seq = owner.Seq()                                   # round 4: each guest's own signed sequence (no replay)
    for r in approval.chain_rows(Path(li), Path(li) / GUESTS, GUEST_FIELDS):   # signed chain links only, in order (round 2)
        if not approval.grant_ok(Path(li), "li_guest_permissions", GUEST_FIELDS, r, r.get("status") == "granted", seq,
                                 r.get("guest", "")):
            continue                                       # round 3: a grant without the owner's PIN waits (smm.approve sign)
        k = guest_key(r.get("guest", ""))
        if k:
            out[k] = r
    return out


def guest_granted(li: Path, name: str) -> bool:
    r = guests(li).get(guest_key(name))
    return bool(r) and r.get("status") == "granted"


def record_guest(li: Path, name: str, status: str, by: str, words: str, now: datetime | None = None) -> None:
    from smm_core import approval
    row = {"time": (now or fileio.utcnow()).isoformat(timespec="seconds"), "guest": name.strip()[:80], "status": status,
           "by": by[:80], "words": words[:40]}
    approval.signed_append(Path(li), Path(li) / GUESTS, GUEST_FIELDS,
                           approval.grant_sign(Path(li), "li_guest_permissions", GUEST_FIELDS, row, status == "granted", "guest"))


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
PIN_EVENT_FIELDS = ["time", "event", "by", "note", "seq", "prev", "mac"]   # a signed chain too (round 2)
PIN_MIN = 10                              # round 2 C: 10+ characters with a letter and a non-letter (a passphrase is best)
KDF_N, KDF_R, KDF_P = 2 ** 17, 8, 1       # round 2 C: new verifiers 4x slower to guess offline (old ones still read)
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


def pin_events(li: Path, signed: bool = False) -> list[dict]:
    """Every row (signed=False: wrong tries count even unsigned, so adding rows only locks harder) or only the links of
    the signed chain (signed=True: what decides the key and the resets shown)."""
    if not signed:
        return fileio.read_rows(Path(li) / PIN_EVENTS)
    from smm_core import approval
    return approval.chain_rows(Path(li), Path(li) / PIN_EVENTS, PIN_EVENT_FIELDS)


def _event(li: Path, event: str, by: str = "", note: str = "") -> None:
    from smm_core import approval
    approval.signed_append(Path(li), Path(li) / PIN_EVENTS, PIN_EVENT_FIELDS, {"time": fileio.utcnow().isoformat(timespec="seconds"),
                                                                             "event": event, "by": by[:40], "note": note[:120]})


def pin_strong(pin: str) -> str:
    """'' or why the PIN is too weak (round 2 C)."""
    if len(pin) < PIN_MIN or not any(c.isalpha() for c in pin) or all(c.isalpha() for c in pin):
        return f"the host PIN needs {PIN_MIN} or more characters with at least one letter and one digit or symbol (a passphrase is best)"
    return ""


def pin_set(li: Path) -> bool:
    return _verifier(li) is not None


def locked(li: Path, now: datetime | None = None) -> bool:
    """LOCK_TRIES wrong PINs within LOCK_FOR lock the PIN for LOCK_FOR after the last one (no offline speed online)."""
    now = now or fileio.utcnow()
    wrong = [fileio.parse_time(r["time"]) for r in pin_events(li) if r.get("event") == "wrong_pin"]
    wrong = [t for t in wrong if t and now - t < LOCK_FOR]
    return len(wrong) >= LOCK_TRIES


def set_pin(li: Path, pin: str, old_pin: str | None = None, by: str = "host") -> str:
    """Store a new verifier. Returns the event: 'set' (first PIN), 'changed' (the right old PIN was given: checked here,
    never taken on the caller's word) or 'reset' (a PIN existed before, by the event file or earlier host answers, and
    the old one was not given). Every one is a signed row of the PIN-event chain and is shown in CUE's To do for 14 days."""
    import os
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot set the host PIN")
    weak = pin_strong(pin)
    if weak:
        raise ValueError(weak)
    from smm_core import approval
    stuck = [x for x in approval.ledger_problems(Path(li).parent) if "li_host_pin_events" in x]
    if stuck:                                     # never a PIN change the event chain cannot record (fails closed)
        raise PermissionError(f"the host PIN events are blocked: {stuck[0]}")
    had = pin_set(li) or any(r.get("event") in ("set", "changed", "reset") for r in pin_events(li)) \
        or any(r.get("by") == HOST_BY for r in fileio.read_rows(Path(li) / HOST_YES))
    if old_pin is not None and had and not pin_ok(li, old_pin):
        raise PermissionError("wrong current host PIN (or locked): not changed")
    event = "changed" if (had and old_pin is not None) else ("reset" if had else "set")
    salt = os.urandom(16)
    fileio.set_env_key(_env(li), PIN_KEY, f"scrypt${KDF_N.bit_length() - 1}${KDF_R}${KDF_P}${salt.hex()}${_kdf(pin, salt)}")
    ssalt = os.urandom(16)
    y = pow(G, _secret(pin, ssalt), P)
    fileio.set_env_key(_env(li), PUB_KEY, f"schnorr2${KDF_N.bit_length() - 1}${ssalt.hex()}${y:x}")
    (Path(li) / "board" / "li_host_pin.json").unlink(missing_ok=True)       # round 1's file, synced in cloud mode: gone
    _event(li, event, by, note="key " + hashlib.sha256(f"{y:x}".encode()).hexdigest()[:16])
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


def recent_changes(li: Path, days: int = 14) -> list[dict]:
    """Every PIN set, change and reset of the last `days` (signed or not: shown either way, round 2 A-LOW)."""
    cut = fileio.utcnow() - timedelta(days=days)
    return [r for r in pin_events(li) if r.get("event") in ("set", "changed", "reset")
            and (fileio.parse_time(r.get("time", "")) or cut) > cut]


def reset_since_last_answer(li: Path) -> dict | None:
    """A reset after the host's last own answer: shown to the host at his next answer."""
    r = last_reset(li)
    if not r:
        return None
    answers = [x.get("time", "") for x in fileio.read_rows(Path(li) / HOST_YES) if x.get("by") == HOST_BY]
    return r if not answers or max(answers) < r.get("time", "") else None
