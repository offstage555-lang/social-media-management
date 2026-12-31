"""The owner's own signature on his decisions (full system round 3, FR3-M1).

Why: the ledgers' HMAC key must be readable by the owner-side Python that writes them, and CUE's Claude Code session runs
as the same user: a process there can read that key and write a "signed" row. So the HMAC key alone must not be enough
to GRANT anything. Every grant (a post / reply / plan yes, the owner's resend of a lost post, a guest's or Collab
permission) also carries the owner's Schnorr signature (smm_core.schnorr): his OWNER PIN, typed only in his own
terminal, derives the private key (never stored); ~/.config/smm/owner/<account>.json keeps only the public key.

Flow: CUE records his chat words as today (`smm.approve` / `smm.cue decide|done`). In owner mode that row is a REQUEST:
it grants nothing until the owner runs, in his own terminal,

    python3 -m smm.approve --account <a> sign

which lists every request (platform, id, file, decision), asks his PIN once and appends one owner-signed row per request
(by "owner-pin"). A "no" or a hold needs no PIN (the safe direction). `smm.approve yes|edit ...` typed in his own
terminal asks the PIN and signs at once.

Keys: `smm.approve --account <a> owner-pin` sets it (10+ characters, a letter and a non-letter; a passphrase is best).
A change with the old PIN is certified by the old key; a set without it is a RESET (loud). After either, the old key
is retired at the chain position of the new key's marker: approvals it signed before stay valid, but guest/Collab
grants and resends (other ledgers accept only the current key) must be signed again. Five wrong PINs lock it for an hour.

Migration: an account with no owner key works as before (HMAC chain only) and its report says, loudly, that the owner
PIN is not set. Once set, grants need his signature; earlier unsigned grants no longer count (re-approve what waits). A
marker row in every approvals ledger records the key, so a deleted owner key file BLOCKS decisions (never falls back).

Round 4: each signed decision carries its item's sequence number and the hash of that item's previous signed decision
(an old signature put back after a newer one, or after a later 'no', never counts); the key list is authenticated (each
key certified by the one before it, or a reset shown loudly) and confirmed by the current key; the fingerprint over all
accepted keys is in every report's To do.

Limit (documented in READINESS and DEPLOY_TODO 5a): a process of the same OS user that rewrites the key file, every
ledger, every anchor and the high-water marks consistently, and resets the PIN, can still fake decisions; it is loud
(OWNER KEY CHANGED for 7 days, sends held until owner-confirm). The real fix is a separate OS user for the runner."""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio, schnorr

LABEL = b"smm-owner-sign"
BY = "owner-pin"
PIN_MIN = 14                   # round 4 FR4-L3: a passphrase-length PIN (the public key allows offline guessing)
LOCK_TRIES, LOCK_FOR = 5, 3600
_UNLOCKED: dict = {}


class NeedPin(Exception):
    pass


def pin_strong(pin: str) -> str:
    if len(pin) < PIN_MIN or not any(c.isalpha() for c in pin) or all(c.isalpha() for c in pin):
        return f"the owner PIN needs {PIN_MIN} or more characters with at least one letter and one digit or symbol (a passphrase is best)"
    return ""


def odir() -> Path:
    from smm_core import host
    return host.config_dir() / "owner"


def key_path(name: str) -> Path:
    return odir() / f"{name}.json"


_KF: dict = {}


def _stat(p: Path):
    try:
        st = p.stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def keys(name: str) -> list[dict]:
    p = key_path(name)
    st = _stat(p)
    hit = _KF.get(str(p))
    if hit and hit[0] == st:
        return hit[1]
    d = fileio.load_json(p, {}) or {}
    ks = [k for k in (d.get("keys") or []) if isinstance(k, dict) and k.get("pub")]
    _KF[str(p)] = (st, ks)
    _ACC.pop(str(p), None)
    return ks


def is_on(name: str) -> bool:
    return bool(keys(name))


def _y(k: dict) -> tuple[int, bytes, int] | None:
    parts = str(k.get("pub", "")).split("$")
    if len(parts) != 4 or parts[0] != "schnorr2":
        return None
    try:
        n, salt, y = 2 ** int(parts[1]), bytes.fromhex(parts[2]), int(parts[3], 16)
    except ValueError:
        return None
    if not schnorr.in_group(y) or not schnorr.KDF_N <= n <= 2 ** 18 or schnorr.fingerprint(y) != k.get("fp"):
        return None                                   # round 4: never a cheaper KDF, and the fp must be this key's
    return y, salt, n


def _cert_msg(name: str, old_fp: str, new_fp: str) -> str:
    return f"owner-key-change|{name}|{old_fp}|{new_fp}"


_ACC: dict = {}
_OK: dict = {}


def accepted(name: str) -> tuple[list[dict], str]:
    """Remembered per process until the key file changes (round 4 B perf)."""
    p = key_path(name)
    st = _stat(p)
    hit = _ACC.get(str(p))
    if hit and hit[0] == st:
        return hit[1]
    v = _accepted(name)
    _ACC[str(p)] = (st, v)
    return v


def _accepted(name: str) -> tuple[list[dict], str]:
    """(the keys that count, '' or why the key file is not accepted). Round 4 FR4-M2: the first key is a 'set'; every
    later key is either certified by the key before it (a change with the old PIN) or a 'reset' (shown loudly). Any other
    entry (an extra key someone wrote into the file) makes the whole file invalid: no grant counts, and it is reported."""
    ks = keys(name)
    if not ks:
        return [], ""
    for i, k in enumerate(ks):
        v = _y(k)
        if v is None:
            return [], f"key {i + 1} ({k.get('fp', '?')}) is not a valid owner key"
        if i == 0:
            if k.get("how") != "set":
                return [], f"the first key ({k.get('fp')}) is not a 'set'"
            continue
        if k.get("how") == "changed":
            pv = _y(ks[i - 1])
            if not pv or not schnorr.verify(pv[0], _cert_msg(name, ks[i - 1]["fp"], k["fp"]), str(k.get("cert", ""))):
                return [], f"key {i + 1} ({k.get('fp')}) claims a PIN change but the key before it did not sign it"
        elif k.get("how") != "reset":
            return [], f"key {i + 1} ({k.get('fp')}) was added without the old key's signature or a reset (an extra key)"
    return ks, ""


def combined_fp(name: str) -> str:
    """One fingerprint over EVERY accepted key, in order (round 4: an inserted key changes it)."""
    import hashlib
    ks, why = accepted(name)
    if why or not ks:
        return ""
    return hashlib.sha256("|".join(k["fp"] for k in ks).encode()).hexdigest()[:16]


def _confirm_msg(name: str, cfp: str) -> str:
    return f"owner-keys-confirmed|{name}|{cfp}"


_CONF: dict = {}


def confirmed(name: str) -> bool:
    st = _stat(key_path(name))
    hit = _CONF.get(name)
    if hit and hit[0] == st:
        return hit[1]
    v = _confirmed(name)
    _CONF[name] = (st, v)
    return v


def _confirmed(name: str) -> bool:
    d = fileio.load_json(key_path(name), {}) or {}
    c = d.get("confirm") or {}
    k = current(name)
    v = _y(k) if k else None
    cfp = combined_fp(name)
    return bool(v and cfp and c.get("cfp") == cfp and schnorr.verify(v[0], _confirm_msg(name, cfp), str(c.get("sig", ""))))


def problem(name: str) -> str:
    """'' or why no grant counts now (blocks every decision, first in To do)."""
    if not keys(name):
        return ""
    ks, why = accepted(name)
    if why:
        return (f"OWNER KEY FILE REJECTED: {why}. No yes counts. If you did not change your owner PIN, someone wrote to "
                f"{key_path(name)}: restore it from your backup")
    if not confirmed(name):
        return (f"OWNER KEY CHANGED (keys {combined_fp(name)}): nothing is sent until you confirm with your current PIN in your "
                f"own terminal: python3 -m smm.approve --account {name} owner-confirm")
    return ""


def current(name: str) -> dict | None:
    ks = keys(name)
    return ks[-1] if ks else None


def fp(name: str) -> str:
    k = current(name)
    return (k or {}).get("fp", "")


def _guard(what: str) -> None:
    from smm_core import sendguard
    w = sendguard.why_refused()
    if w:
        raise PermissionError(f"{what}: only the owner, in his own terminal (not {w})")


def _tries(name: str) -> Path:
    return odir() / f"{name}.tries.json"


def locked(name: str) -> bool:
    t = [x for x in (fileio.load_json(_tries(name), []) or []) if isinstance(x, (int, float)) and time.time() - x < LOCK_FOR]
    return len(t) >= LOCK_TRIES


def _wrong(name: str) -> None:
    t = [x for x in (fileio.load_json(_tries(name), []) or []) if isinstance(x, (int, float)) and time.time() - x < LOCK_FOR]
    from smm_core import chain
    chain.private_dir(odir())
    fileio.atomic_write_json(_tries(name), t + [time.time()], indent=None)


def _x_for(name: str, pin: str) -> tuple[int, dict] | None:
    k = current(name)
    v = _y(k) if k else None
    if v is None:
        return None
    y, salt, n = v
    try:
        x = schnorr.derive(pin, salt, LABEL, n)
    except (ValueError, MemoryError):                    # round 4 C4-5: a key file asking for a KDF this machine cannot run
        return None
    return (x, k) if schnorr.public(x) == y else None


def unlock(name: str, pin: str) -> bool:
    """Check the PIN against the public key (no verifier is kept) and hold the private key in THIS process only."""
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run never signs for the owner")
    if locked(name):
        raise PermissionError(f"the owner PIN is locked for an hour after {LOCK_TRIES} wrong tries")
    got = _x_for(name, pin)
    if got is None:
        _wrong(name)
        return False
    _UNLOCKED[name] = got
    _tries(name).unlink(missing_ok=True)
    return True


def lock(name: str | None = None) -> None:
    if name is None:
        _UNLOCKED.clear()
    else:
        _UNLOCKED.pop(name, None)


def unlocked(name: str) -> bool:
    got = _UNLOCKED.get(name)
    return bool(got) and got[1].get("fp") == fp(name)


def set_pin(acc_dir: Path, pin: str, old_pin: str | None = None, by: str = "owner-terminal", now: datetime | None = None) -> str:
    """acc_dir: accounts/<a>. 'set' (first key), 'changed' (the old PIN given: the old key certifies the new one) or 'reset' (a key existed and
    the old PIN was not given: logged and reported for 14 days). Owner's own terminal only."""
    _guard("setting the owner PIN")
    name = Path(acc_dir).name
    weak = pin_strong(pin)
    if weak:
        raise ValueError(weak)
    ks = keys(name)
    cert, how = "", "set"
    seals = {}
    if not ks:                                         # round 7 FR7-L1: the migration seals, read under their old bind
        from smm_core import approval
        seals = approval.migration_seals(Path(acc_dir))
    if ks:
        if old_pin is not None:
            got = _x_for(name, old_pin)
            if got is None:
                _wrong(name)
                raise PermissionError("wrong current owner PIN: not changed")
            how = "changed"
        else:
            how = "reset"
    salt = os.urandom(16)
    x = schnorr.derive(pin, salt, LABEL)
    y = schnorr.public(x)
    f = schnorr.fingerprint(y)
    if how == "changed":
        cert = schnorr.sign(got[0], _cert_msg(name, ks[-1]["fp"], f))
    t = (now or fileio.utcnow()).astimezone(timezone.utc).isoformat(timespec="seconds")
    k = {"pub": f"schnorr2${schnorr.KDF_N.bit_length() - 1}${salt.hex()}${y:x}", "fp": f, "at": t, "how": how, "by": by[:40],
         "cert": cert}
    from smm_core import chain
    chain.private_dir(odir())                          # 0700 (round 5 C5-5)
    p = key_path(name)
    fileio.atomic_write_json(p, {"keys": ks + [k]})
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    _UNLOCKED[name] = (x, k)
    if how != "reset":                                 # set / change with the old PIN: confirmed at once; a reset waits
        confirm(name)                                  # for a separate owner-confirm (round 4: loud, sends held)
    _mark(Path(acc_dir), k)
    if how == "set":                                   # the switch to owner mode is a recognised, owner-signed step:
        from smm_core import approval                  # each seal moves to the new bind as it was (holds kept)
        approval.owner_transition(Path(acc_dir), seals, by)
    return how


def confirm(name: str) -> str:
    """Sign the current key list with the current key (owner-confirm, his own terminal, PIN unlocked)."""
    got = _UNLOCKED.get(name)
    if not got or got[1].get("fp") != fp(name):
        raise NeedPin("confirming the owner keys needs the current owner PIN")
    cfp = combined_fp(name)
    if not cfp:
        raise PermissionError(problem(name) or "no owner key")
    p = key_path(name)
    d = fileio.load_json(p, {}) or {}
    d["confirm"] = {"cfp": cfp, "sig": schnorr.sign(got[0], _confirm_msg(name, cfp)),
                    "at": fileio.utcnow().isoformat(timespec="seconds")}
    fileio.atomic_write_json(p, d)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    return cfp


def _mark(acc: Path, k: dict) -> None:
    """A marker row in every approvals ledger of the account (owner mode is on: a deleted key file then blocks)."""
    from smm_core import approval
    if not acc.is_dir():
        return
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and (d / "board").is_dir()):
        try:
            approval._write(ig, {"at": k["at"], "id": "OK-" + k["fp"][:12], "kind": "owner_key", "path": "",
                                 "sha256": "owner_key:" + k["fp"], "media_sha256": "", "decision": k["how"], "by": k["by"],
                                 "expires_at": "", "why": f"owner key {k['fp']}"})
        except Exception:          # a blocked ledger is said by its own report line
            pass


def msg(name: str, ig: Path, ledger: str, fields: list[str], row: dict) -> str:
    skip = {"seq", "prev", "mac", "osig"}
    return json.dumps([name, Path(ig).name, ledger] + [str(row.get(f, "") or "") for f in fields if f not in skip],
                      ensure_ascii=False, separators=(",", ":"))


def sign_row(name: str, ig: Path, ledger: str, fields: list[str], row: dict, oseq: int = 1, oprev: str = "") -> dict:
    """Round 4 FR4-M1: the signature also covers this item's owner sequence number and the hash of its previous signed
    decision (okey = "<fp>:<seq>:<prev>"), so an old signed row put back after a newer one never counts again."""
    got = _UNLOCKED.get(name)
    if not got or got[1].get("fp") != fp(name):
        raise NeedPin("this grant needs the owner's PIN")
    row = dict(row, okey=f"{got[1]['fp']}:{int(oseq)}:{oprev}")
    row["osig"] = schnorr.sign(got[0], msg(name, ig, ledger, fields, row))
    return row


def parse_okey(okey: str) -> tuple[str, int, str]:
    f, _, rest = str(okey or "").partition(":")
    sq, _, prev = rest.partition(":")
    try:
        return f, int(sq or 0), prev
    except ValueError:
        return f, 0, prev


def sig_hash(row: dict) -> str:
    import hashlib
    return hashlib.sha256(str(row.get("osig", "")).encode()).hexdigest()[:16]


def row_ok(name: str, ig: Path, ledger: str, fields: list[str], row: dict, retired: set | None = None) -> bool:
    """A valid owner signature by an ACCEPTED key (round 4: an inserted key never counts), with a sequence number.

    Round 5 C5-2: key validity never depends on the signer-chosen `at`. retired: the fingerprints already superseded at
    this row's CHAIN POSITION (the approvals ledger passes them, from its key marker rows); None = only the current key
    counts (the other signed ledgers: after any PIN change or reset their earlier grants are simply asked again)."""
    ks, why = accepted(name)
    if why:
        return False
    f, sq, _ = parse_okey(row.get("okey", ""))
    i = next((i for i, k in enumerate(ks) if k.get("fp") == f), None)
    if i is None:
        return False
    if retired is None:
        if i != len(ks) - 1:
            return False
    elif f in retired:
        return False
    v = _y(ks[i])
    if not v or sq < 1:
        return False
    m = msg(name, ig, ledger, fields, row)
    ck = (f, m, str(row.get("osig", "")))
    ok = _OK.get(ck)
    if ok is None:                                       # each signature checked once per process (round 4 B perf)
        ok = schnorr.verify(v[0], m, ck[2])
        _OK[ck] = ok
    return ok


class Seq:
    """Per-item owner sequence (round 4 FR4-M1): walk rows in chain order; ok(item, row) is True only for a signed row
    that continues that item's own signed sequence (seq = last + 1 and prev = hash of the last one)."""

    def __init__(self):
        self.last: dict[str, tuple[int, str]] = {}

    def ok(self, item: str, row: dict) -> bool:
        _, sq, prev = parse_okey(row.get("okey", ""))
        lsq, lh = self.last.get(item, (0, ""))
        if sq != lsq + 1 or prev != lh:
            return False
        self.last[item] = (sq, sig_hash(row))
        return True

    def next(self, item: str) -> tuple[int, str]:
        lsq, lh = self.last.get(item, (0, ""))
        return lsq + 1, lh


def recent_resets(name: str, days: int = 14) -> list[dict]:
    """Resets of the last `days` (shown loudly); a reset key also needs owner-confirm before anything is sent."""
    cut = fileio.utcnow() - timedelta(days=days)
    return [k for k in keys(name) if k.get("how") == "reset" and (fileio.parse_time(k.get("at", "")) or cut) > cut]


def key_line(name: str) -> str:
    """Round 9 (B R9-L2): THE fingerprint line, the same name and format at PIN set-up, in To do, daily updates and pack
    lists: the current key's fingerprint (what he writes down) and the key set's."""
    from smm_core.messages import M
    return M("owner.key_fp", p0=fp(name) or "-", p1=combined_fp(name) or "-")
