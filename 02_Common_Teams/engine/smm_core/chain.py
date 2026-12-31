"""Hash-chained, signed ledgers (V3 final round 2, FR2-M1): every owner-decision ledger (board/approvals.csv, the guest and
Collab permissions, the owner's resend in the attempt ledger, the host's LinkedIn yes) is an append-only chain.

Each row carries seq (1, 2, 3 ...), prev (the mac of the row before it in the chain) and mac = HMAC-SHA256 under the
account's ledger key over a length-safe encoding (JSON list) of every other field, seq and prev included. The reader
walks the file and keeps only the rows that continue the chain (seq = last + 1, prev = last mac, mac valid); a forged,
copied, duplicated, re-appended (replayed) or out-of-order row is no decision (listed as bad, CUE's report). Decisions
are taken in chain order, so the latest signed row wins and an old "yes" appended again after a "no" counts for nothing.

The tip (last seq and mac) is also kept in the owner-only key folder (~/.config/smm/ledger/<account>.<name>.tip): a
ledger cut back, rewound or replaced by an older copy is detected (its chain ends before the stored tip, or the row at
the stored seq differs) and BLOCKS every decision of that ledger until the owner checks it and runs
`python3 -m smm.approve --account <a> ledger-confirm` (CUE's report says so, loudly). A missing ledger key with signed
rows present blocks the same way (`ledger-new-key` starts a new key: every earlier decision is void and re-asked).

Writers append under a lock file, so two owner-side processes (CUE's decide and the hourly tick) never write the same
seq. Standard library only."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from pathlib import Path

from smm_core import fileio

CHAIN_FIELDS = ["seq", "prev", "mac"]


def canon(fields: list[str], r: dict, ident: str = "") -> str:
    """The signed bytes: the ledger's identity first ("<account>/<platform>/<file>", round 3: a chain copied into
    another ledger never verifies), then every field but the mac, as a JSON list (length-safe)."""
    return json.dumps([ident] + [str(r.get(f, "") or "") for f in fields if f != "mac"], ensure_ascii=False,
                      separators=(",", ":"))


def mac(key: bytes, fields: list[str], r: dict, ident: str = "") -> str:
    return hmac.new(key, canon(fields, r, ident).encode("utf-8"), hashlib.sha256).hexdigest()


def verify(key: bytes, fields: list[str], rows: list[dict], select=None, ident: str = "") -> tuple[list[dict], list[dict], tuple[int, str]]:
    """(rows that continue the chain, rows that do not, (last seq, last mac)). select: which rows belong to the chain
    (others are ignored: e.g. the sender's own unsigned rows in the attempt ledger)."""
    good, bad, last_seq, last_mac = [], [], 0, ""
    for r in rows:
        if select is not None and not select(r):
            continue
        try:
            sq = int(r.get("seq") or 0)
        except ValueError:
            sq = -1
        ok = bool(key) and sq == last_seq + 1 and str(r.get("prev", "") or "") == last_mac and \
            hmac.compare_digest(str(r.get("mac", "") or ""), mac(key, fields, r, ident))
        if ok:
            good.append(r)
            last_seq, last_mac = sq, str(r["mac"])
        else:
            bad.append(r)
    return good, bad, (last_seq, last_mac)


def keydir() -> Path:
    from smm_core import host
    return host.config_dir() / "ledger"


BASES: dict[str, Path] = {}          # account id -> anchor folder (cloud mode: inside the account tree, approval._acct)


def tip_path(account: str, name: str) -> Path:
    return BASES.get(account, keydir()) / f"{account}.{name}.tip"


def tip_read(account: str, name: str) -> dict:
    return fileio.load_json(tip_path(account, name), {}) or {}


def private_dir(d: Path) -> Path:
    """Make an owner-only folder 0700 (round 5 C5-5: the key and anchor folders were 0755 from the umask)."""
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(d, 0o700)
    except OSError:
        pass
    return d


def tip_write(account: str, name: str, seq: int, mac_: str) -> None:
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return
    p = tip_path(account, name)
    private_dir(p.parent)
    fileio.atomic_write_json(p, {"seq": seq, "mac": mac_, "at": fileio.utcnow().isoformat(timespec="seconds")})
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def rewound(account: str, name: str, good: list[dict]) -> str:
    """'' or why this ledger is shorter than, or different from, the tip the owner side last wrote."""
    t = tip_read(account, name)
    try:
        want = int(t.get("seq") or 0)
    except ValueError:
        want = 0
    if not want:
        from smm_core import host
        if good and not host.is_cloud():          # a cloud task starts on a fresh machine every run, so no anchor
            return ("the ledger has signed rows but its anchor (the last row's seq and mac in the owner-only key folder) "
                    "is missing (deleted, a new machine, or the account folder moved)")
        return ""                                 # survives there (DEPLOY_TODO 5a); the chain still stops replays
    if len(good) < want:
        return f"the ledger's signed chain ends at row {len(good)} but row {want} was written (rows were removed or an older copy put back)"
    if str(good[want - 1].get("mac", "")) != str(t.get("mac", "")):
        return f"row {want} of the ledger is not the row that was written (the file was replaced)"
    return ""


_HELD: dict = {}                     # (lock path, thread) -> depth held by this process


class _Lock:
    """An exclusive lock on <ledger>.lock (round 4 C4-2/C4-7). Where the OS has advisory file locks (fcntl on Linux and
    macOS, msvcrt on Windows) the lock is held on an open handle: the system releases it when a writer dies, so no
    staleness guess and no race when two waiters break it. Elsewhere: an O_EXCL file holding pid and start time, broken
    only when host.pid_alive says that writer is gone (never a signal on Windows), and re-read just before it is moved."""

    def __init__(self, path: Path):
        self.p = Path(str(path) + ".lock")
        self.fd = None
        self.mode = ""

    def _k(self):
        import threading
        return (os.path.abspath(str(self.p)), threading.get_ident())

    def __enter__(self):
        k = self._k()                                    # round 7 C7-2: re-entrant in one thread (compact holds the
        if _HELD.get(k):                                 # lock and its ledger load may append a notice row): a second
            _HELD[k] += 1                                # flock on a new handle used to block itself for 60 s
            self.mode = "nested"
            return self
        got = self._enter()
        _HELD[k] = 1
        return got

    def _enter(self):
        deadline = time.time() + 60
        self.p.parent.mkdir(parents=True, exist_ok=True)
        try:
            import fcntl
            self.fd = os.open(str(self.p), os.O_RDWR | os.O_CREAT, 0o600)
            while True:
                try:
                    fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.mode = "fcntl"
                    return self
                except BlockingIOError:
                    if time.time() > deadline:
                        os.close(self.fd)
                        self.fd = None
                        raise TimeoutError(f"ledger lock {self.p.name} held for 60 s") from None
                    time.sleep(0.05)
        except ImportError:
            pass
        try:
            import msvcrt
            self.fd = os.open(str(self.p), os.O_RDWR | os.O_CREAT, 0o600)
            while True:
                try:
                    os.lseek(self.fd, 0, 0)
                    msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
                    self.mode = "msvcrt"
                    return self
                except OSError:
                    if time.time() > deadline:
                        os.close(self.fd)
                        self.fd = None
                        raise TimeoutError(f"ledger lock {self.p.name} held for 60 s") from None
                    time.sleep(0.05)
        except ImportError:
            pass
        return self._excl(deadline)

    def _excl(self, deadline: float):
        from smm_core import host
        me = f"{os.getpid()} {time.time()}"
        while True:
            try:
                fd = os.open(str(self.p), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                os.write(fd, me.encode())
                os.close(fd)
                self.mode = "excl"
                return self
            except FileExistsError:
                try:
                    seen = self.p.read_text()
                    pid = int((seen.split() or ["0"])[0])
                except (OSError, ValueError):
                    seen, pid = "", 0
                if seen and pid and pid != os.getpid() and not host.pid_alive(pid):
                    try:
                        if self.p.read_text() == seen:                   # still the dead writer's lock, not a new one
                            self.p.unlink()
                    except OSError:
                        pass
                    continue
                if time.time() > deadline:
                    raise TimeoutError(f"ledger lock {self.p.name} held for 60 s") from None
                time.sleep(0.05)

    def __exit__(self, *a):
        k = self._k()
        if self.mode == "nested":
            _HELD[k] -= 1
            return
        _HELD.pop(k, None)
        if self.mode in ("fcntl", "msvcrt") and self.fd is not None:
            try:
                if self.mode == "fcntl":
                    import fcntl
                    fcntl.flock(self.fd, fcntl.LOCK_UN)
                else:
                    import msvcrt
                    os.lseek(self.fd, 0, 0)
                    msvcrt.locking(self.fd, msvcrt.LK_UNLCK, 1)
            finally:
                os.close(self.fd)
                self.fd = None
        elif self.mode == "excl":
            self.p.unlink(missing_ok=True)


def append(path: Path, fields: list[str], row: dict, key: bytes, account: str, name: str, select=None, finish=None,
           ident: str = "") -> dict:
    """Append one row to the chain (under the lock): seq and prev from the last chained row, finish(row) for any field
    signed elsewhere (the host's signature), then the mac; the owner-only tip follows."""
    if os.environ.get("SMM_AGENT_RUN") == "1":
        raise PermissionError("an agent run never writes a signed ledger (round 3 C3-4)")
    if not key:
        raise PermissionError("no ledger key: nothing recorded (NEED LEDGER_KEY)")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _Lock(path):
        good, _, (sq, last) = verify(key, fields, fileio.read_rows(path), select, ident)
        why = rewound(account, name, good)
        if why:
            raise PermissionError(f"ledger blocked: {why}; the owner checks it and runs ledger-confirm")
        r = {k: row.get(k, "") for k in fields}
        r["seq"], r["prev"] = str(sq + 1), last
        if finish is not None:
            finish(r)
        r["mac"] = mac(key, fields, r, ident)
        fileio.append_row(path, fields, r)
        tip_write(account, name, sq + 1, r["mac"])
    return r


def header(path: Path) -> list[str]:
    import csv
    try:
        with open(path, newline="", encoding="utf-8") as f:
            return next(csv.reader(f), [])
    except OSError:
        return []


def is_chained(path: Path) -> bool:
    h = header(path)
    return "seq" in h and "prev" in h and "mac" in h


def confirm(path: Path, fields: list[str] | None, key: bytes, account: str, name: str, select=None, ident: str = "") -> int:
    """The owner checked the ledger: its current signed chain becomes the tip (returns its length). fields None: the
    file's own header (rows with no mac are never chain links, so no select is needed)."""
    _, _, (sq, last) = verify(key, fields or header(Path(path)), fileio.read_rows(Path(path)), select, ident)
    tip_write(account, name, sq, last)
    return sq
