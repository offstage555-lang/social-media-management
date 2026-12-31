"""The approval ledger: the one record of the owner's yes and no (constitution C1, decision D-17).

One file, one format, used by every sender: the publisher (schedules posts in Postiz, D-20), tools/postiz_publish.py and
tools/community_send.py (comment and DM replies).

    accounts/<a>/<platform data_dir>/board/approvals.csv (<P> = the platform prefix: IG, YT)
    columns: at, id, kind, path, sha256, media_sha256, decision, by, expires_at, why, seq, prev, mac (the hash chain)

- kind: post (pack/<week>/post_<n>.md or pack/<week>/<date>/post_<n>.md), plan (plans/<P>_plan_<date>.md),
  pillars (plans/<P>_pillars_<date>.md), reply (one draft block in community/<P>_*-drafts_*.md; path "<file>#<item id>").
- id: <P|W|M|R>-<first 12 hex of the sha256>. 12 hex digits: no collision in millions of items; a short id that matches
  two live items is refused as ambiguous (never "the other one").
- path is relative to accounts/<a>/<data_dir> (so the ledger works on any machine).
- sha256 is the hash of the exact version the owner saw: the file for post/plan/pillars, "<kind>|<target>|<text>" for a reply.
- media_sha256: for a post, the hashes of its media files in the edited inbox (D-16), joined with ";".
- decision: yes or no. A later "no" for the same sha revokes an earlier yes.
- expires_at: a yes for a post or reply is valid for 48 h; a weekly plan yes lasts until the next Sunday 10:00 account time (at
  least 24 h) and counts only for that plan file (plan_pass); pillars 35 days. Times are stored in UTC with the offset.

Scale: the ledger is read once and indexed by sha256 (Ledger, cached by file size and mtime), so 10,000+ rows stay
fast. It is append-only; compact() moves decisions older than 60 days into board/approvals_archive/approvals_YYYYMM.csv.

Packs (volume, 15-17 posts a day): `pack_items(ig, key)` lists every ready item of a day (posts whose `Publish at:` is that
date, or pack/<week>/<date>/) or a week (pack/<week>/), with a pack id that carries the digest of exactly those versions
(PK-<key>-<8 hex>). decide_pack(ig, pack_id, ...) records one yes PER ITEM, each with its own sha256; it is refused when
any item changed since the owner saw the list. Single items can still get their own yes, no or edit.

Only Python writes this file, and only from the owner's own decision (smm.approve, run by CUE after the owner's words
in chat, or later a Telegram bot through decide()). The runner reverts any change an AI job makes to it.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

from smm_core import fileio, journal


def _pfx() -> str:
    """The active platform's file prefix (IG, YT, ...): plans/<P>_plan_*, checks/<P>_pack_*, community/<P>_*-drafts_* (D-27)."""
    from smm_core import platforms
    return platforms.active().prefix

FIELDS = ["at", "id", "kind", "path", "sha256", "media_sha256", "decision", "by", "expires_at", "why", "okey", "osig",
          "seq", "prev", "mac"]
# okey/osig (round 3): the owner's own Schnorr signature on a grant (smm_core.owner), in owner mode the only thing that
# makes a yes count; the HMAC chain alone (a key any same-user process can read) never grants anything there.
# seq/prev/mac (V3 final, rounds 1-2): every row is a link of a hash chain signed with the account's ledger key
# (smm_core.chain): HMAC-SHA256 over a length-safe encoding of the row, its seq and the mac of the row before it. The key
# lives OUTSIDE the repo and the account tree (~/.config/smm/ledger/<account>.key, %APPDATA%\smm on Windows; 0600):
# agents cannot read it (file tools confined to the repo, ~/.config/smm/** denied, no .env value in any agent env) and
# CUE's Claude Code session is denied Read/cat on it. Only the owner commands (smm.approve / smm.cue: _write) append; a
# row written any other way, or an old row appended again (a replay), is no decision (unsigned_rows, CUE's report). A
# chain shorter than the owner-side tip, or a missing key with signed rows present, BLOCKS every decision of the ledger
# until the owner runs ledger-confirm / ledger-new-key. A process the owner's own user runs deliberately can still read
# his own key: the owner's machine is the trust root. Cloud task: SMM_LEDGER_KEY in its environment becomes the key file.
LEDGER_KEY = "SMM_LEDGER_KEY"
_KEYS: dict = {}


def key_file(ig: Path) -> Path:
    from smm_core import chain
    return chain.keydir() / f"{Path(ig).parent.name}.key"


def _has_signed_rows(ig: Path) -> bool:
    """Any signed ledger of this account already holds signed rows (so a missing key is a LOST key, never a fresh one).
    Every chained file counts (round 3 C3-3: the attempt ledger and the host's PIN events too)."""
    return any(r.get("mac") for f in chained_files(Path(ig).parent) for r in fileio.read_rows(f))


def key_state(ig: Path) -> str:
    """'ok', 'missing' or 'corrupt' (an empty or non-hex key file, e.g. after a crash while it was made: round 3 C3-2)."""
    kf = key_file(ig)
    try:
        v = kf.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "corrupt"
    try:
        return "ok" if len(bytes.fromhex(v)) >= 16 else "corrupt"
    except ValueError:
        return "corrupt"


def _make_key_file(kf: Path, value: str) -> None:
    """Write the key to a temp file, fsync it, then link it into place only if no key exists (atomic and complete: a
    reader never sees an empty or half-written key)."""
    import secrets
    from smm_core import chain as _c
    _c.private_dir(kf.parent)                              # 0700 (round 5 C5-5)
    tmp = kf.parent / f".{kf.name}.{os.getpid()}.{secrets.token_hex(4)}"
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, (value + "\n").encode())
        os.fsync(fd)
    finally:
        os.close(fd)
    try:
        os.link(tmp, kf)                                   # fails if a key is already there: the other writer won
    except FileExistsError:
        pass
    except OSError:                                        # no hard links (some file systems): rename if still absent
        if not kf.exists():
            os.replace(tmp, kf)
    finally:
        tmp.unlink(missing_ok=True)


def _key(ig: Path, create: bool = False) -> bytes:
    """The account's ledger key. create=True only on an owner WRITE path, and only when no signed row exists yet (a
    missing key with signed rows is a lost key: NEED LEDGER_KEY, decisions blocked; ledger-new-key starts again). Two
    first writers at once: the key is complete before it is visible, the loser reads the winner's. An agent run never
    gets it (round 3 C3-4)."""
    import secrets
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return b""
    kf = key_file(ig)
    k = str(kf)
    if k in _KEYS:
        return _KEYS[k]
    env = Path(ig).parent / ".env"
    moved = ((fileio.read_env(env).get(LEDGER_KEY, "") if env.exists() else "") or os.environ.get(LEDGER_KEY, "")).strip()
    st = key_state(ig)
    if st == "missing" and (moved or (create and not _has_signed_rows(ig))):
        _make_key_file(kf, moved or secrets.token_hex(32))
        st = key_state(ig)
    if moved and env.exists():
        fileio.set_env_key(env, LEDGER_KEY, "")             # never left in the account tree
    if st != "ok":
        return b""
    key = bytes.fromhex(kf.read_text(encoding="utf-8").strip())
    _KEYS[k] = key
    return key


def new_key(ig: Path, by: str) -> Path:
    """The owner's own command after a lost or corrupt key (ledger-new-key): a new key; every earlier decision is void
    (re-asked). An empty or unreadable key file is moved aside to <name>.bad-<time> first (round 3 C3-2: recovery)."""
    import secrets
    _owner_gate(ig, "a new ledger key")
    kf = key_file(ig)
    st = key_state(ig)
    if st == "ok":
        raise Refused("the ledger key exists and is readable; nothing to do (restore your backup only if it is the wrong one)")
    if st == "corrupt":
        os.replace(kf, kf.with_name(kf.name + f".bad-{int(datetime.now().timestamp())}"))
    _make_key_file(kf, secrets.token_hex(32))
    _KEYS.clear()
    _CACHE.clear()
    from smm_core import chain
    for t in chain.keydir().glob(f"{_acct(ig)}.*.tip"):
        t.unlink(missing_ok=True)
    _hwm_path(ig).unlink(missing_ok=True)                 # sealed with the lost key: void with every earlier decision
    from smm_core import registry
    registry.log(Path(ig) / "board" / "errors.csv", "ledger", "new_key", f"a new ledger key by {by}: earlier decisions are void", 1)
    return kf


def _owner_gate(ig: Path, what: str) -> None:
    """Re-anchoring a ledger or a new key (round 3 FR3-M1): in owner mode only with the owner's PIN unlocked in this
    process (typed in his terminal); otherwise at least never from an agent run or CUE's session."""
    from smm_core import owner, sendguard
    name = Path(ig).parent.name
    if owner.is_on(name):
        if not owner.unlocked(name):
            raise Refused(f"{what} needs the owner's PIN, typed in his own terminal (`python3 -m smm.approve --account {name} "
                          "ledger-confirm` / `ledger-new-key`)")
        return
    w = sendguard.why_refused()
    if w:
        raise Refused(f"{what}: only the owner, in his own terminal (not {w})")


def _chain_name(path: Path) -> str:
    return f"{Path(path).parent.parent.name}.{Path(path).stem}"


def _acct(ig: Path) -> str:
    """The tip's account id: its name plus a digest of where it lives (two checkouts never share an anchor). In cloud
    mode the anchors live in the account tree (accounts/<a>/.ledger_tips/, synced with the state): a cut-back ledger
    is then caught there too, unless the anchors were put back with it (round 3 FR3-L3)."""
    from smm_core import chain, host
    acc = Path(ig).parent
    a = f"{acc.name}-{hashlib.sha256(str(acc.resolve()).encode()).hexdigest()[:8]}"
    if host.is_cloud():
        a = f"{acc.name}-cloud"
        chain.BASES[a] = acc / ".ledger_tips"
    return a


def _ident(path: Path) -> str:
    """The ledger's identity, signed into every row (round 3 FR3-L3): a chain copied to another platform's or account's
    file never verifies."""
    p = Path(path)
    return f"{p.parent.parent.parent.name}/{p.parent.parent.name}/{p.stem}"


def chained_files(acc: Path) -> list[Path]:
    from smm_core import chain
    return sorted(f for f in Path(acc).glob("*/board/*.csv") if chain.is_chained(f))


def ledger_problems(acc: Path) -> list[str]:
    """Every signed ledger of the account that decides nothing now: a lost key, or a chain cut back / replaced. For the
    runner's and CUE's To do (loud: decisions stay blocked until the owner acts)."""
    from smm_core import chain
    out = []
    for f in chained_files(acc):
        ig = f.parent.parent
        rows = fileio.read_rows(f)
        key = _key(ig)
        rel = f"{ig.name}/board/{f.name}"
        if not key:
            if any(r.get("mac") for r in rows):
                st = key_state(ig)
                out.append(f"{rel}: NEED LEDGER_KEY ({key_file(ig)} is {'missing' if st == 'missing' else 'empty or unreadable'}"
                           "): restore it from your backup, or run `python3 -m smm.approve --account <a> ledger-new-key` "
                           "(every earlier decision is then asked again)")
            continue
        good, _, _ = chain.verify(key, chain.header(f), rows, None, _ident(f))
        why = chain.rewound(_acct(ig), _chain_name(f), good)
        if why:
            out.append(f"{rel}: LEDGER BLOCKED: {why}. Check the file, then run `python3 -m smm.approve --account <a> ledger-confirm`")
    for rel in missing_ledgers(acc):
        out.append(f"{rel}: LEDGER BLOCKED: the signed ledger file is gone (deleted or moved). Put it back from a backup, or "
                   "check and run `python3 -m smm.approve --account <a> ledger-confirm` (its decisions are then lost)")
    why = owner_key_problem(acc)
    if why:
        out.append(why)
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and ledger_path(d).exists()) if acc.is_dir() else []:
        b = ledger(ig).blocked                             # round 6: a missing or foreign seal is a STOP line too
        if b.startswith("HIGH-WATER"):
            out.append(f"{ig.name}/board/approvals.csv: {b}")
    return out


_MARK: dict = {}


def _markers(f: Path) -> list[dict]:
    """The owner_key marker rows of a ledger, remembered per file size and mtime (round 4 B perf)."""
    st = _stat_key(f)
    hit = _MARK.get(str(f))
    if hit and hit[0] == st:
        return hit[1]
    v = [r for r in fileio.read_rows(f) if r.get("kind") == "owner_key"]
    _MARK[str(f)] = (st, v)
    return v


def owner_key_problem(acc: Path) -> str:
    """Owner mode was switched on (a marker row in a ledger) but the owner key file is gone or unreadable: every grant
    is blocked, never a fall-back to the unsigned mode (round 3). Round 4: a key file with an extra (unsigned) key, or a
    key list not confirmed by the current key (after a reset), blocks too."""
    from smm_core import owner
    acc = Path(acc)
    if owner.is_on(acc.name):
        why = owner.problem(acc.name)
        if why:
            return why
        fps = {k["fp"] for k in owner.accepted(acc.name)[0]}
        for f in acc.glob("*/board/approvals.csv"):              # round 4 C4-3c: every key the ledgers recorded must be
            for r in _markers(f):                                  # on file (a swapped key file is caught)
                if r.get("sha256", "")[10:] not in fps:
                    return (f"OWNER KEY SWAPPED: {f.parent.parent.name}/board/approvals.csv records owner key "
                            f"{r.get('sha256', '')[10:]}, which is not in {owner.key_path(acc.name)}: no yes counts; "
                            "restore the key file from your backup")
        return ""
    for f in acc.glob("*/board/approvals.csv"):
        if _markers(f):
            return (f"OWNER KEY MISSING: {owner.key_path(acc.name)} is gone but {f.parent.parent.name}/board/approvals.csv "
                    "says the owner PIN was set: no yes counts. Restore it from your backup, or set the owner PIN again in "
                    "your own terminal (`python3 -m smm.approve --account <a> owner-pin`; earlier yeses are asked again)")
    return ""


PARTLY_SIGNED: tuple = ()        # round 3: every row of the attempt ledger is a chain link too


def foreign_rows(acc: Path) -> dict[str, int]:
    """{ledger: rows that are no link of its chain} for the signed ledgers other than approvals.csv and li_host_yes.csv
    (those two have their own report lines): a forged, copied, re-appended or out-of-order row decides nothing; it is
    told in the report (round 2)."""
    from smm_core import chain
    out = {}
    for f in chained_files(acc):
        if f.name in ("approvals.csv", "li_host_yes.csv"):
            continue
        rows = fileio.read_rows(f)
        part = f.name in PARTLY_SIGNED
        cand = [r for r in rows if (r.get("mac") or r.get("seq")) or not part]
        good, _, _ = chain.verify(_key(f.parent.parent), chain.header(f), cand, None, _ident(f))
        n = len(cand) - len(good)
        if n:
            out[f"{f.parent.parent.name}/board/{f.name}"] = n
    return out


def missing_ledgers(acc: Path) -> list[str]:
    """Signed ledgers whose anchor says rows were written but whose file is gone."""
    from smm_core import chain
    acc = Path(acc)
    out = []
    for t in sorted(chain.keydir().glob(f"{_acct(acc / 'x')}.*.tip")):
        plat, _, stem = t.name[len(_acct(acc / 'x')) + 1:-len(".tip")].partition(".")
        f = acc / plat / "board" / f"{stem}.csv"
        if stem and not f.exists() and int((fileio.load_json(t, {}) or {}).get("seq") or 0) > 0:
            out.append(f"{plat}/board/{stem}.csv")
    return out


def signed_append(ig: Path, path: Path, fields: list[str], row: dict, select=None, finish=None) -> dict:
    """Append one owner-decision row to its chain (guest/Collab permissions, the owner's resend)."""
    from smm_core import chain
    try:
        return chain.append(path, fields, row, _key(ig, create=True), _acct(ig), _chain_name(path), select, finish, _ident(path))
    except TimeoutError as e:
        raise PermissionError(str(e)) from None


def chain_verify(ig: Path, path: Path, fields: list[str], rows: list[dict], select=None) -> list[dict]:
    """The given rows (the same objects) that continue the chain; [] when the ledger is rewound or keyless."""
    from smm_core import chain
    good, _, _ = chain.verify(_key(ig), fields, rows, select, _ident(path))
    if chain.rewound(_acct(ig), _chain_name(path), good):
        return []
    return good


def chain_rows(ig: Path, path: Path, fields: list[str], select=None) -> list[dict]:
    """The rows of a signed ledger that continue its chain (in chain order); [] when the ledger is rewound or keyless."""
    return chain_verify(ig, path, fields, fileio.read_rows(path), select)


def resign_rows(ig: Path, rows: list[dict], write_tip: bool = True) -> list[dict]:
    """Chain and sign rows as the owner commands would (tests and fixtures write ledgers in bulk; compact). write_tip
    False: the caller writes the file first and the anchor after it (round 3 C3-5)."""
    from smm_core import chain
    key, last, out = _key(ig, create=True), "", []
    ident = _ident(ledger_path(ig))
    for n, r in enumerate(rows, 1):
        r = {k: r.get(k, "") for k in FIELDS}
        r["seq"], r["prev"] = str(n), last
        r["mac"] = chain.mac(key, FIELDS, r, ident)
        last = r["mac"]
        out.append(r)
    if write_tip:
        chain.tip_write(_acct(ig), _chain_name(ledger_path(ig)), len(out), last)
    return out


VALID_FOR = {"post": timedelta(hours=48), "reply": timedelta(hours=48), "pillars": timedelta(days=35)}
PENDING_EXPIRES = timedelta(hours=48)          # an item nobody answered for 48 h expires (APPROVALS.md, D-06)
PREFIX = {"post": "P", "plan": "W", "pillars": "M", "reply": "R"}
ID_HEX = 12
PACK_WEEKS = 3                                 # pack weeks listed as items (older posts are history)
DRAFT_DAYS = 8                                 # reply draft files listed (Meta's windows close after 7 days)
KEEP_DAYS = 60                                 # compact(): older decisions go to the archive
QUEUE_KEEP = timedelta(days=14)
REVIEW_FAIL = re.compile(r"PREDICTED BAD|^\s*\**verdict\**\s*:\s*\**\s*(fail|reject)|:\s*\**REJECT\b", re.I | re.M)


def _now(now: datetime | None) -> datetime:
    return (now or fileio.utcnow()).astimezone(timezone.utc)


def _t(v: str) -> datetime | None:
    return fileio.parse_time(v, timezone.utc)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_id(kind: str, sha: str) -> str:
    return f"{PREFIX.get(kind, 'X')}-{sha[:ID_HEX]}"


def ledger_path(ig: Path) -> Path:
    return Path(ig) / "board" / "approvals.csv"


# ---------- the indexed ledger ----------

class Ledger:
    """All signed rows of approvals.csv read once, with the newest row per sha256 and the rows per path; rows without a
    valid mac are kept apart (unsigned) and never decide anything. In owner mode (round 3) a yes counts only with the
    owner's own signature; a yes CUE recorded without it is a REQUEST (self.requests) until `smm.approve sign`. A
    system-move row counts only on top of the valid owner yes it carries."""

    def __init__(self, rows: list[dict], key: bytes = b"", blocked: str = "", ig: Path | None = None, cp: dict | None = None,
                 pre: tuple | None = None):
        from smm_core import chain, owner
        ident = _ident(ledger_path(ig)) if ig is not None else ""
        good, self.unsigned, self.tip = pre or chain.verify(key, FIELDS, rows, None, ident)
        self.chained = good
        self.blocked = blocked
        self.requests: list[dict] = []
        self.rows: list[dict] = []
        self.last: dict[str, dict] = {}
        self.by_path: dict[str, list[int]] = {}
        name = Path(ig).parent.name if ig is not None else ""
        self.owner_on = bool(name) and owner.is_on(name)
        self.oseq = owner.Seq()                          # round 4 FR4-M1: each item's own signed sequence
        self.no_at: dict[str, str] = {}                  # the newest 'no' time per item (signed times win over replays)
        self.rollback: set = set()
        self.sig_bad: list = []                          # macs of chained rows whose owner signature failed
        upto = int((cp or {}).get("n") or 0)             # round 4 B perf: rows up to the verified-prefix checkpoint had
        cp_bad = set((cp or {}).get("bad") or [])        # their signatures checked already (and these failed)
        self.verified_new = 0
        order = [k["fp"] for k in owner.accepted(name)[0]] if self.owner_on else []
        marked = {r.get("sha256", "")[10:] for r in good if r.get("kind") == "owner_key"}
        # round 5 C5-2: a key is retired at the chain position of the marker row of any later key; when the CURRENT key
        # has no marker in this ledger, every earlier key is retired from the start (never by a signer-chosen time)
        self.retired: set = set(order[:-1]) if order and order[-1] not in marked else set()
        self.tombs: dict[str, dict] = {}                 # round 10 FR10-M1: items compaction archived (their last state)
        self.tomb_rejected: list[dict] = []              # rows for a tombstoned item that are not a fresh owner decision
        self.carry_rejected: list[dict] = []             # round 10 FR10-L1: carry rows that try to revive or stretch
        self.root: dict[str, tuple[int, dict]] = {}      # sha -> (chain index, the owner's own yes row under its yes)
        for idx, r in enumerate(good):
            if r.get("kind") in META_KINDS:
                if r.get("kind") == "owner_key":
                    f_ = r.get("sha256", "")[10:]
                    if f_ in order:
                        self.retired |= set(order[:order.index(f_)])
                if r.get("kind") == "owner_key":
                    self.add(r)                          # (round 3/4 behaviour kept for the key markers)
                if r.get("kind") == TOMB_KIND:
                    self._tomb(r, idx)
                continue                                 # seal / notice rows: chain links, never decisions or rows
            sha = r["sha256"]
            tomb = self.tombs.get(sha)
            signed = bool(r.get("osig")) and r.get("by") != SYSTEM_BY
            seq_ok = False
            if signed and self.owner_on:
                if idx < upto:
                    sig_ok = r.get("mac") not in cp_bad
                else:
                    sig_ok = owner.row_ok(name, ig, "approvals", FIELDS, r, self.retired)
                    self.verified_new += 1
                if sig_ok and owner.parse_okey(r.get("okey", ""))[0] in self.retired:
                    sig_ok = False                       # a retired key, even inside the checkpoint
                if not sig_ok:
                    self.sig_bad.append(r.get("mac"))
                seq_ok = bool(sig_ok and self.oseq.ok(sha, r))
                if not seq_ok:
                    if tomb is not None:
                        self._tomb_reject(r)             # e.g. the archived signed yes appended again: loud, nothing
                        continue
                    if r.get("decision") == "yes":
                        self.requests.append(r)          # a signature out of its item's sequence (a replay): nothing
                        continue
            if tomb is not None and not self._after_tomb_ok(r, tomb, signed, seq_ok):
                self._tomb_reject(r)                     # round 10: only a fresh owner decision follows a tombstone
                continue
            if r.get("decision") == "yes":
                base_at = owner_yes_at(r)
                if base_at is not None and self.no_at.get(sha, "") and (_t(self.no_at[sha]) or base_at) >= base_at:
                    self.requests.append(r)              # an older yes after a later 'no' never counts (round 4)
                    continue
                if r.get("by") == SYSTEM_BY:
                    base = self.last.get(sha)
                    why = carry_problem(r, base, self.root.get(sha, (0, None))[1])
                    if why:
                        self.requests.append(r)          # a carry with no live owner yes under it: nothing
                        if base and base.get("decision") == "yes":
                            self.carry_rejected.append(r)   # it tried to revive or stretch his yes: reported
                        continue
                elif self.owner_on and not signed:
                    self.requests.append(r)              # his chat words, waiting for his PIN (smm.approve sign)
                    continue
                else:
                    self.root[sha] = (idx, r)            # the owner's own yes (signed in owner mode): a carry's base
            elif r.get("decision") == "no":
                if r.get("at", "") > self.no_at.get(sha, ""):
                    self.no_at[sha] = r.get("at", "")
                self.root.pop(sha, None)
            self.add(r)
        self.cp_forged: list[str] = []
        self._sx = (good, key, ig, upto)
        self._strict: dict[str, bool] = {}
        if self.owner_on and upto:
            self._strict_live(good, key, ig)

    def _tomb(self, r: dict, idx: int) -> None:
        """Round 10 FR10-M1: a tombstone compaction wrote when it archived an item: its last owner sequence (and that
        row's hash), its newest 'no' and its final state. The item's signed sequence and 'no' continue from it, so a row
        archived earlier can never be appended again as if new. Several tombstones of one item: the highest wins."""
        sha = r.get("path", "")
        if not sha:
            return
        sq_s, _, rest = str(r.get("media_sha256", "")).partition("|")
        h, _, no = rest.partition("|")
        try:
            sq = int(sq_s or 0)
        except ValueError:
            sq = 0
        old = self.tombs.get(sha, {})
        t = {"i": idx, "at": max(old.get("at", ""), r.get("at", "")), "seq": max(old.get("seq", 0), sq),
             "no": max(old.get("no", ""), no), "final": (_FINAL.search(r.get("why", "") or "") or [None, old.get("final", "")])[1]}
        self.tombs[sha] = t
        lsq, _ = self.oseq.last.get(sha, (0, ""))
        if sq > lsq:
            self.oseq.last[sha] = (sq, h)
        if no > self.no_at.get(sha, ""):
            self.no_at[sha] = no
        self.root.pop(sha, None)                         # nothing from before the tombstone is a carry's base

    def _after_tomb_ok(self, r: dict, tomb: dict, signed: bool, seq_ok: bool) -> bool:
        """A row after an item's tombstone counts only as a FRESH decision: an owner-signed row that continues the item's
        signed sequence from the tombstone (owner mode), or a new request / chat 'no' dated after the tombstone. A carry
        counts only on top of a new owner yes given after the tombstone. Everything else is rejected and reported."""
        if r.get("by") == SYSTEM_BY:
            root = self.root.get(r["sha256"])
            return root is not None and root[0] > tomb["i"]
        if signed and self.owner_on:
            return seq_ok
        return r.get("at", "") >= tomb["at"]

    def _tomb_reject(self, r: dict) -> None:
        self.tomb_rejected.append(r)
        if r.get("decision") == "no" and r.get("at", "") > self.no_at.get(r["sha256"], ""):
            self.no_at[r["sha256"]] = r.get("at", "")    # a 'no' still only ever takes away

    def _strict_live(self, good: list[dict], key: bytes, ig: Path) -> None:
        """Round 5 FR5-M1: the checkpoint may only speed up history. Every item whose current decision is a yes that is
        live by the wall clock is decided again at load (so the report names a forged one at once). Round 8 FR8-M1: that
        is only the early report; the rule itself is in valid_yes, which re-decides ANY yes it is asked about from all
        its rows with every owner signature checked, whatever the clock, `now` or the checkpoint say."""
        now = fileio.utcnow()
        live = {sha for sha, r in self.last.items() if r.get("decision") == "yes" and r.get("kind") not in META_KINDS
                and (_t(r.get("expires_at", "")) is None or _t(r.get("expires_at", "")) > now)}
        self._strict_check(live)

    def _strict_check(self, shas) -> None:
        good, key, ig, upto = self._sx
        todo = sorted(x for x in shas if x not in self._strict)
        if not todo:
            return
        if not (self.owner_on and upto):
            for sha in todo:
                self._strict[sha] = True                 # every row of this load had its signature checked already
            return
        want = set(todo)
        mine: dict[str, list[dict]] = {}
        for r in good:
            if r.get("kind") == "owner_key":
                for sha in want:                         # the key markers keep their places (C5-2 in the strict pass too)
                    mine.setdefault(sha, []).append(r)
            elif r.get("kind") == TOMB_KIND:
                if r.get("path") in want:                # round 10: an item's tombstones in the strict pass too
                    mine.setdefault(r["path"], []).append(r)
            elif r["sha256"] in want:
                mine.setdefault(r["sha256"], []).append(r)
        for sha in todo:
            strict = Ledger([], key, ig=ig, pre=(mine.get(sha, []), [], self.tip))
            s_last, c_last = strict.last.get(sha), self.last.get(sha)
            ok = bool(s_last) and s_last.get("decision") == (c_last or {}).get("decision") and \
                s_last.get("mac") == (c_last or {}).get("mac")
            self._strict[sha] = ok
            if not ok:
                self.rollback.add(sha)
                self.cp_forged.append(sha)
                _report_forged(ig, sha)

    def _index(self, i: int, r: dict) -> None:
        self.last[r["sha256"]] = r
        self.by_path.setdefault(r.get("path", ""), []).append(i)

    def add(self, r: dict) -> None:
        self.rows.append(r)
        self._index(len(self.rows) - 1, r)

    def latest(self, sha: str) -> dict | None:
        return self.last.get(sha)

    def open_requests(self, now: datetime | None = None) -> list[dict]:
        """Requests still worth signing: the newest word for their version (no later decision) and not expired."""
        t = _now(now)
        out, seen = [], set()
        for r in reversed(self.requests):
            if r.get("by") == SYSTEM_BY or r["sha256"] in seen:
                continue
            seen.add(r["sha256"])
            cur = self.last.get(r["sha256"])
            if cur is not None and self.chained.index(cur) > self.chained.index(r):
                continue                                   # decided again after this request
            exp = _t(r.get("expires_at", ""))
            if exp and exp <= t:
                continue
            out.append(r)
        return list(reversed(out))

    def valid_yes(self, sha: str, now: datetime | None = None) -> dict | None:
        if self.blocked or sha in self.rollback:
            return None                                   # a rewound/keyless ledger decides nothing until the owner checks
        r = self.last.get(sha)
        if not r or r["decision"] != "yes":
            return None
        exp = _t(r.get("expires_at", ""))
        if exp and exp <= _now(now):
            return None
        if time_problem(r, now):
            return None                                   # round 9 (C9-3): future-dated or over-long: never valid
        root = self.root.get(sha, (0, None))[1]
        if root is None or yes_until(r, root) <= _now(now):
            return None                                   # round 10 FR10-L1: his own signed yes bounds every carry
        if self._strict.get(sha) is None:
            self._strict_check([sha])                     # round 8 FR8-M1: a yes counts only with its owner signature
        if not self._strict.get(sha, False) or sha in self.rollback:
            return None
        return r


AT_SKEW = timedelta(hours=3)                 # round 9 (C9-3): a decision dated further ahead than this never counts
MAX_YES_LIFE = timedelta(days=36)           # the longest a yes may last (pillars: 35 days; a post's slot: 14 days)


def yes_until(r: dict, root: dict) -> datetime:
    """Round 10 FR10-L1: when a yes runs out. Its own expires_at, never later than MAX_YES_LIFE after the owner's own
    yes row under it (root, its signed `at`), and for a system-move carry never later than CARRY_MAX + HANDOFF after it.
    No carry row and no checkpoint can move these: they are counted from the signed row."""
    from smm_core import publisher
    exp = _t(r.get("expires_at", "")) or datetime.max.replace(tzinfo=timezone.utc)
    at = _t(root.get("at", ""))
    if at is None:
        return datetime.min.replace(tzinfo=timezone.utc)
    lim = at + MAX_YES_LIFE
    if r.get("by") == SYSTEM_BY:
        lim = min(lim, at + CARRY_MAX + publisher.HANDOFF)
    return min(exp, lim)


def carry_problem(r: dict, base: dict | None, root: dict | None) -> str:
    """'' or why a system-move carry row restates nothing (round 10 FR10-L1). A carry is never a source of approval: it
    may only restate a yes already proven by the owner's own row in this chain (root, after any tombstone), written
    while that yes was still live (base: the item's current row), to a slot within CARRY_MAX of his yes."""
    if not base or base.get("decision") != "yes":
        return "no yes under it"
    if root is None:
        return "no owner yes under it in this chain"
    oat, rat = owner_yes_at(r), _t(root.get("at", ""))
    if oat is None or rat is None or oat != rat or owner_yes_at(base) != oat:
        return "it names another owner yes"
    at, exp = _t(r.get("at", "")), _t(r.get("expires_at", ""))
    if at is None or exp is None or at < rat:
        return "no time, or dated before his yes"
    if yes_until(base, root) <= at:
        return "written after his yes had run out (a carry never revives a yes)"
    if exp > yes_until(r, root):
        return "carried beyond CARRY_MAX of his yes (a carry never stretches a yes)"
    return ""


def time_problem(r: dict, now: datetime | None = None) -> str:
    """'' or why this decision row's times are impossible: dated in the future (beyond AT_SKEW), or a
    yes whose life (expires_at - at) is longer than MAX_YES_LIFE (it would outlive its slot window). "Future" is ahead of
    both the real clock and the time being judged (in real mode the two are the same)."""
    at, exp = _t(r.get("at", "")), _t(r.get("expires_at", ""))
    if at is not None and at > max(fileio.real_utc(), _now(now)) + AT_SKEW:
        return f"dated {r.get('at', '')[:16]}, in the future (a decision is never dated ahead)"
    if r.get("decision") == "yes" and at is not None and exp is not None and exp - at > MAX_YES_LIFE:
        return f"a yes lasting {(exp - at).days} days (at most {MAX_YES_LIFE.days}): past any slot window"
    return ""


_REPORTED: set = set()


def _report_forged(ig, sha: str) -> None:
    """A yes the checkpoint vouched for that fails its owner signature: held and reported once per process."""
    if ig is None or (str(ig), sha) in _REPORTED or os.environ.get("SMM_AGENT_RUN") == "1":
        return
    _REPORTED.add((str(ig), sha))
    try:
        from smm_core import registry
        registry.log(Path(ig) / "board" / "errors.csv", "ledger", "unsigned_yes_held",
                     f"a yes for {sha[:12]} has no valid owner signature (the speed checkpoint vouched for it): held, "
                     "never sent; someone with the ledger key wrote it", 1)
        _hold(Path(ig), [sha])
    except Exception:
        pass


_CACHE: dict[str, tuple[tuple[int, int], Ledger]] = {}


def _stat_key(p: Path) -> tuple[int, int]:
    try:
        st = p.stat()
        return st.st_mtime_ns, st.st_size
    except OSError:
        return 0, -1


def ledger(ig: Path) -> Ledger:
    """The ledger, read and indexed once; re-read only when the file changed (size or mtime)."""
    p = ledger_path(ig)
    k = str(p.resolve()) if p.exists() else str(p)
    sk = _stat_key(p)
    hit = _CACHE.get(k)
    if hit and hit[0] == sk:
        return hit[1]
    from smm_core import chain
    key = _key(ig)
    raw = fileio.read_rows(p, need="sha256")
    pre = chain.verify(key, FIELDS, raw, None, _ident(p))       # once per load (round 4 B perf)
    cp = _checkpoint_read(ig, key, pre[0])
    led = Ledger(raw, key, ig=ig, cp=cp, pre=pre)
    # the blocks first, on the chain as read (round 6: notices appended below must not look like a rewind)
    okp = owner_key_problem(Path(ig).parent)
    if okp:
        led.blocked = okp
    elif not key and any(r.get("mac") for r in raw):
        led.blocked = (f"NEED LEDGER_KEY: the ledger key {key_file(ig)} is missing or unreadable but the ledger has signed "
                       "decisions: restore it from your backup, or run `smm.approve ledger-new-key` (every earlier decision "
                       "is then void and asked again)")
    elif key:
        why = chain.rewound(_acct(ig), _chain_name(p), led.chained)
        if why:
            led.blocked = (f"LEDGER BLOCKED: {why}. No decision counts until the owner checks board/approvals.csv and runs "
                           "`smm.approve ledger-confirm`")
    if cp is None and _cp_path(ig).exists() and key and not _cp_keys_changed(ig, key):
        from smm_core import registry                        # a checkpoint that does not match: everything was verified
        registry.log(Path(ig) / "board" / "errors.csv", "ledger", "checkpoint_mismatch",   # again (reported once)
                     "the verified-prefix checkpoint did not match the ledger: every signature was checked again", 2)
    if led.cp_forged:                                         # round 5: a checkpoint that hid a bad grant: loud, and gone
        from smm_core import registry
        registry.log(Path(ig) / "board" / "errors.csv", "ledger", "checkpoint_forged",
                     f"the verified-prefix checkpoint vouched for {len(led.cp_forged)} yes without a valid owner signature "
                     f"({', '.join(x[:12] for x in led.cp_forged[:5])}): held; someone with the ledger key wrote it", 1)
        _hold(ig, led.cp_forged)
        _cp_path(ig).unlink(missing_ok=True)
    elif key and led.owner_on and (cp is None or led.verified_new):
        had_cp = any(r.get("kind") == "owner_cp" for r in led.chained)     # round 8 (B R7-M1): only a checkpoint that
        if not _cp_path(ig).exists() and had_cp and os.environ.get("SMM_AGENT_RUN") != "1":   # was ever written is "deleted"
            from smm_core import registry                    # C5-1b / FR6-L1: a checkpoint that existed and is gone;
            registry.log(Path(ig) / "board" / "errors.csv", "ledger", "checkpoint_missing",   # told from the ledger's
                         "the speed checkpoint was deleted (every signature was checked again)", 1)   # own notice row
            _notice_once(ig, led, f"{Path(ig).name}: the speed checkpoint was deleted")
        _checkpoint_write(ig, key, led)
        if not had_cp and _cp_path(ig).exists():
            _meta_append(ig, "owner_cp", f"{Path(ig).name}: speed checkpoint started")
    tampered = _report_after_tomb(ig, led)                    # round 10: loud, and held
    seal_problem = _seal_state(ig, led, key) if key else ""     # round 6: owner mode or not (C: a tampered mark never
                                                                  # resets and releases held items)
    if seal_problem and not led.blocked:
        led.blocked = seal_problem
        led.rollback = set(led.cp_forged) | tampered
    else:
        led.rollback = _hwm_check(ig, led) | set(led.cp_forged) | tampered
    _CACHE[k] = (sk, led)
    return led


_TOMB_REPORTED: set = set()


def _report_after_tomb(ig: Path, led: "Ledger") -> set:
    """Round 10 FR10-M1/L1: rows appended for an item compaction archived (its tombstone), and carry rows that tried to
    revive or stretch an owner yes: never a decision; reported once per process in errors.csv and as a ledger notice,
    and the item is HELD (STOP: TAMPERING) until the owner checks. Returns the shas."""
    shas = {r["sha256"] for r in led.tomb_rejected} | {r["sha256"] for r in led.carry_rejected}
    if not shas or os.environ.get("SMM_AGENT_RUN") == "1":
        return shas
    new = sorted(x for x in shas if (str(ig), x) not in _TOMB_REPORTED)
    if new:
        _TOMB_REPORTED.update((str(ig), x) for x in new)
        try:
            from smm_core import registry
            tomb = sorted({r["sha256"][:12] for r in led.tomb_rejected})
            carry = sorted({r["sha256"][:12] for r in led.carry_rejected})
            what = []
            if tomb:
                what.append(f"rows added after compaction archived item(s) {', '.join(tomb[:5])} (a replay of an "
                            "archived decision or a carry with no new owner yes)")
            if carry:
                what.append(f"carry rows that try to revive or stretch the owner's yes for {', '.join(carry[:5])}")
            msg = "; ".join(what) + ": rejected and held, never sent; someone with the ledger key wrote them"
            registry.log(Path(ig) / "board" / "errors.csv", "ledger", "tombstone_or_carry_forged", msg, 1)
            _notice_once(ig, led, f"{Path(ig).name}: {msg}"[:300])
            _hold(Path(ig), sorted(shas))
        except Exception:
            pass
    return shas


def _seal_state(ig: Path, led: "Ledger", key: bytes) -> str:
    """Round 6 FR6-M1: '' or why the decisions' high-water mark cannot be trusted. The ledger records, in its own chain,
    that a seal exists (an owner_seal row): a seal that is then MISSING, or one that does not fit this ledger (copied from
    another platform or account, or edited), is STOP: every send held until the owner re-seals with his PIN
    (`smm.approve reseal`). The first seal of a ledger is made here and recorded."""
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return ""
    h = hwm_load(ig)
    sealed = any(r.get("kind") == "owner_seal" for r in led.chained)
    a = Path(ig).parent.name
    how = (f"re-seal it with your PIN, in your own terminal: python3 -m smm.approve --account {a} reseal" if led.owner_on
           else f"run, in your own terminal: python3 -m smm.approve --account {a} ledger-confirm (set your owner PIN!)")
    if h.get("tampered"):
        _notice_once(ig, led, f"{Path(ig).name}: the high-water mark did not fit this ledger (copied or edited)")
        return ("HIGH-WATER MARK REJECTED: it does not fit this ledger (copied from another platform or account, or "
                f"edited). Held items stay held; nothing is sent until you check and {how}")
    if not h and not led.owner_on:
        return ""                                     # migration mode: no seal row is written (a new mark is made below)
    if not h:
        if sealed:
            _notice_once(ig, led, f"{Path(ig).name}: the high-water mark was deleted")
            return ("HIGH-WATER MARK MISSING: this ledger had one and it is gone (deleted, or files put back). Nothing is "
                    f"sent until you check and {how}")
        if os.environ.get("SMM_AGENT_RUN") != "1":
            _hwm_check(ig, led, force=True)
            _meta_append(ig, "owner_seal", f"{Path(ig).name}: high-water mark sealed")
        return ""
    if led.owner_on:                                  # round 7 (C): a seal that fits is not enough after a recorded
        n = _unresealed(ig, led)                      # problem: a process with the ledger key can write one; only the
        if n:                                         # owner's PIN signature on a reseal row clears the STOP
            return (f"HIGH-WATER MARK NOT RE-SEALED: a seal problem was recorded ({n.get('why', '')[:90]}, "
                    f"{n.get('at', '')[:16]}) and no re-seal signed with your PIN follows it (a seal that fits can be "
                    f"written by any process holding the ledger key; your signature cannot). Nothing is sent until you {how}")
    return ""


SEAL_PROBLEMS = (": the high-water mark was deleted", ": the high-water mark did not fit this ledger (copied or edited)")


def _signed_reseal(ig: Path, r: dict) -> bool:
    from smm_core import owner
    return r.get("kind") == "owner_reseal" and owner.row_ok(Path(ig).parent.name, ig, "approvals", FIELDS, r, set())


def _problem_ref(r: dict, i: int) -> str:
    """The exact problem record a reseal answers. Round 9 (C9-1): by what compaction keeps (the notice's own unique
    sha256 and its time), never its chain position or mac, which a compaction renumbers and re-MACs."""
    return f"notice:{r.get('sha256', '')}:{r.get('at', '')}"


_OLD_REF = re.compile(r"^notice:\d+:[0-9a-f]+$")


def _answers(r: dict, notice: dict, i: int, ref: str) -> bool:
    """Round 10 (C10-2): does reseal row r name this notice? The current form (its sha256 + time), or the form reseal
    rows had before round 9 (its chain position + mac, `notice:<i>:<mac>`), which still matches exactly as long as the
    rows up to that reseal were never renumbered: compaction keeps that prefix as it is (_old_reseal_pin)."""
    p = r.get("path", "")
    return p == ref or (bool(_OLD_REF.match(p)) and p == f"notice:{i}:{notice.get('mac', '')}")


def _old_reseal_pin(chained: list[dict]) -> int:
    """Index of the last reseal row that names its problem in the pre-round-9 form (-1 if none). Compaction never moves
    a row at or before it, so its chain position and mac reference stays exact (no false STOP after an upgrade)."""
    return max((i for i, r in enumerate(chained) if r.get("kind") == "owner_reseal" and _OLD_REF.match(r.get("path", ""))),
               default=-1)


def _unresealed(ig: Path, led: "Ledger") -> dict:
    """The newest seal-problem notice with no owner-signed reseal row ANSWERING IT after it, else {}. Round 8 FR8-L1: a
    reseal row names the exact problem it answers (its chain position and mac, signed with the row), so an old signed
    reseal re-chained after a new problem answers nothing; each problem needs its own."""
    last, ref, li = {}, "", -1
    for i, r in enumerate(led.chained):
        if r.get("kind") == "ledger_notice" and str(r.get("why", "")).endswith(SEAL_PROBLEMS):
            last, ref, li = r, _problem_ref(r, i), i
        elif last and _answers(r, last, li, ref) and _signed_reseal(ig, r):
            last, ref, li = {}, "", -1
    return last


def _open_problem_ref(ig: Path, led: "Ledger") -> str:
    last, ref, li = {}, "", -1
    for i, r in enumerate(led.chained):
        if r.get("kind") == "ledger_notice" and str(r.get("why", "")).endswith(SEAL_PROBLEMS):
            last, ref, li = r, _problem_ref(r, i), i
        elif last and _answers(r, last, li, ref) and _signed_reseal(ig, r):
            last, ref, li = {}, "", -1
    return ref


def reseal(acc: Path, by: str = "owner") -> list[str]:
    """The owner's re-seal (his PIN unlocked in this process): a fresh high-water mark from the ledgers as they are now,
    and an owner-signed reseal row in each ledger (shown in To do for 7 days)."""
    from smm_core import owner
    acc = Path(acc)
    owner._guard("re-sealing the high-water mark")       # round 7 (C): the owner's own terminal, never CUE or an agent
    if not owner.unlocked(acc.name):
        raise owner.NeedPin("re-sealing needs the owner's PIN")
    out = []
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and ledger_path(d).exists()):
        _hwm_path(ig).unlink(missing_ok=True)
        _CACHE.clear()
        led = Ledger(fileio.read_rows(ledger_path(ig), need="sha256"), _key(ig), ig=ig)
        _hwm_check(ig, led, force=True)
        sq, prev = led.oseq.next(f"reseal:{ig.name}")
        seal = hwm_load(ig)
        sfp = hashlib.sha256(json.dumps(seal, sort_keys=True, default=str).encode()).hexdigest()[:16]
        row = {"at": fileio.utcnow().isoformat(timespec="seconds"), "id": "reseal", "kind": "owner_reseal",
               "path": _open_problem_ref(ig, led), "sha256": f"reseal:{ig.name}", "media_sha256": sfp, "decision": "",
               "by": str(by)[:60], "expires_at": "", "why": f"high-water mark re-sealed by the owner (seal {sfp})"}
        # ^ round 8/9: path names the exact problem record answered (its sha256 + time), media_sha256 the new seal
        row = owner.sign_row(acc.name, ig, "approvals", FIELDS, {k: row.get(k, "") for k in FIELDS}, sq, prev)
        from smm_core import chain
        p = ledger_path(ig)
        chain.append(p, FIELDS, row, _key(ig), _acct(ig), _chain_name(p), None, None, _ident(p))
        _meta_append(ig, "ledger_notice", f"{ig.name}: high-water mark re-sealed by the owner")
        _CACHE.clear()
        out.append(ig.name)
    return out


def _cp_path(ig: Path) -> Path:
    from smm_core import chain
    return chain.tip_path(_acct(ig), _chain_name(ledger_path(ig))).with_suffix(".vcp")


def _cp_mac(key: bytes, d: dict) -> str:
    import hmac
    body = json.dumps([d.get("n"), d.get("mac"), d.get("cfp"), sorted(d.get("bad") or [])], separators=(",", ":"))
    return hmac.new(key, b"verified-prefix|" + body.encode(), hashlib.sha256).hexdigest()


def _checkpoint_read(ig: Path, key: bytes, good: list | None = None) -> dict | None:
    """The verified-prefix checkpoint (round 4 B perf): {n, mac, cfp, bad, h}, in the owner-only key folder, MAC'd with
    the ledger key. Valid only when its MAC is right, the owner key list is the same and row n of the chain is the row
    it names; otherwise None (every signature is checked again)."""
    import hmac
    if not key:
        return None
    d = fileio.load_json(_cp_path(ig), {}) or {}
    if not d or not hmac.compare_digest(str(d.get("h", "")), _cp_mac(key, d)):
        return None
    from smm_core import chain, owner
    if d.get("cfp") != owner.combined_fp(Path(ig).parent.name):
        return None
    n = int(d.get("n") or 0)
    if good is None:
        good, _, _ = chain.verify(key, FIELDS, fileio.read_rows(ledger_path(ig), need="sha256"), None, _ident(ledger_path(ig)))
    if n > len(good) or (n and good[n - 1].get("mac") != d.get("mac")):
        return None
    return d


def _cp_keys_changed(ig: Path, key: bytes) -> bool:
    """Round 9 (B R9-L1): a genuine checkpoint (its MAC is right) that differs only because the owner key set changed
    (the first PIN, a certified change): an expected rebuild, never logged as a mismatch."""
    import hmac
    d = fileio.load_json(_cp_path(ig), {}) or {}
    if not d or not hmac.compare_digest(str(d.get("h", "")), _cp_mac(key, d)):
        return False
    from smm_core import owner
    return d.get("cfp") != owner.combined_fp(Path(ig).parent.name)


def _checkpoint_write(ig: Path, key: bytes, led: "Ledger") -> None:
    from smm_core import owner
    if os.environ.get("SMM_AGENT_RUN") == "1" or not led.chained:
        return
    d = {"n": len(led.chained), "mac": led.chained[-1].get("mac"), "cfp": owner.combined_fp(Path(ig).parent.name),
         "bad": sorted(x for x in led.sig_bad if x)}
    d["h"] = _cp_mac(key, d)
    p = _cp_path(ig)
    from smm_core import chain
    chain.private_dir(p.parent)
    fileio.atomic_write_json(p, d, indent=None)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def full_verify(ig: Path) -> list[str]:
    """Daily (housekeeping): check EVERY signature again, ignoring the checkpoint. A row the checkpoint had as good that
    fails now means the checkpoint was written by someone else: tampering, held and reported (STOP)."""
    key = _key(ig)
    if not key:
        return []
    cp = _checkpoint_read(ig, key) or {}
    led = Ledger(fileio.read_rows(ledger_path(ig), need="sha256"), key, ig=ig)
    upto = int(cp.get("n") or 0)
    prefix = {r.get("mac") for r in led.chained[:upto]}
    forged = sorted(set(led.sig_bad) & prefix - set(cp.get("bad") or []))
    if forged:
        shas = sorted({r["sha256"] for r in led.chained if r.get("mac") in forged})
        _hold(ig, shas)
        from smm_core import registry
        registry.log(Path(ig) / "board" / "errors.csv", "ledger", "checkpoint_forged",
                     f"the daily full check found {len(shas)} item(s) the checkpoint vouched for wrongly: held", 1)
        _CACHE.clear()
    _checkpoint_write(ig, key, led)
    return forged


def _hold(ig: Path, shas: list[str]) -> None:
    """Put items on the hold list (board/ledger_hwm.json 'rollback': STOP: TAMPERING in To do, never valid)."""
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return
    h = hwm_load(ig)
    if h.get("tampered") or h.get("unverified"):
        return                                        # round 8: never re-seal a mark that did not verify (its STOP stays)
    h["rollback"] = sorted(set(h.get("rollback") or []) | set(shas))
    hwm_save(ig, h)


def _hwm_path(ig: Path) -> Path:
    """Round 5 C5-4: in the owner-only folder next to the anchors (cloud: the account tree), MAC'd with the ledger key."""
    from smm_core import chain
    return chain.tip_path(_acct(ig), _chain_name(ledger_path(ig))).with_suffix(".hwm")


def _seal_mac(key: bytes, what: str, d: dict) -> str:
    import hmac
    return hmac.new(key, f"{what}|".encode() + json.dumps(d, sort_keys=True, separators=(",", ":")).encode(),
                    hashlib.sha256).hexdigest()


def _sealed_load(p: Path, key: bytes, what: str) -> dict:
    """{} when absent; the data when its MAC is right; {'tampered': True} when it is not (reported, never trusted)."""
    import hmac
    raw = fileio.load_json(p, None)
    if not raw:
        return {}
    d, h = raw.get("d"), raw.get("h", "")
    if not key:
        return {"unverified": True}                      # no key here (an agent run): never judged, never written
    if not isinstance(d, dict) or not hmac.compare_digest(str(h), _seal_mac(key, what, d)):
        return {"tampered": True}
    return d


def _sealed_save(p: Path, key: bytes, what: str, d: dict) -> None:
    if os.environ.get("SMM_AGENT_RUN") == "1" or not key:
        return
    from smm_core import chain
    chain.private_dir(p.parent)
    d = {k: v for k, v in d.items() if k != "tampered"}
    fileio.atomic_write_json(p, {"d": d, "h": _seal_mac(key, what, d)}, indent=None)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def _hwm_bind(ig: Path) -> str:
    """Round 6 FR6-M1: the seal names THIS ledger (account / platform / file) and the account's first owner key, so a
    seal copied from another platform or account never fits."""
    from smm_core import owner
    ks = owner.keys(Path(ig).parent.name)
    return f"hwm|{_ident(ledger_path(ig))}|{Path(ig).parent.resolve()}|{ks[0]['fp'] if ks else ''}"


def migration_seals(acc: Path) -> dict:
    """{platform dir: seal data} of each ledger's high-water mark as sealed in migration mode (no owner key yet), read
    BEFORE the first owner PIN changes the bind. A seal that does not verify is left out (its STOP stays)."""
    out = {}
    acc = Path(acc)
    if not acc.is_dir():
        return out
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and ledger_path(d).exists()):
        key = _key(ig)
        if not key or not _hwm_path(ig).exists():
            continue
        d = _sealed_load(_hwm_path(ig), key, _hwm_bind(ig))
        if d and not d.get("tampered") and not d.get("unverified"):
            out[ig] = d
    return out


def owner_transition(acc: Path, seals: dict, by: str = "owner") -> list[str]:
    """Round 7 FR7-L1: the first owner PIN (migration -> owner mode). Each migration seal that verified under the old
    bind is sealed again, unchanged, under the new one (bound to the new owner key), with an owner-signed
    owner_reseal row and the owner_seal row, so the next load is not a false tampering STOP. A seal that was missing
    or did not verify is not touched: it is judged as before (real tampering still STOPs)."""
    from smm_core import chain, owner
    acc = Path(acc)
    out = []
    if not owner.unlocked(acc.name):
        return out
    for ig, d in seals.items():
        if not ledger_path(ig).exists():
            continue
        hwm_save(ig, d)
        _CACHE.clear()
        led = Ledger(fileio.read_rows(ledger_path(ig), need="sha256"), _key(ig), ig=ig)
        sq, prev = led.oseq.next(f"reseal:{ig.name}")
        row = {"at": fileio.utcnow().isoformat(timespec="seconds"), "id": "reseal", "kind": "owner_reseal",
               "path": "", "sha256": f"reseal:{ig.name}", "media_sha256": "", "decision": "", "by": str(by)[:60],
               "expires_at": "", "why": "owner mode on: the migration seal moved to the owner key"}
        row = owner.sign_row(acc.name, ig, "approvals", FIELDS, {k: row.get(k, "") for k in FIELDS}, sq, prev)
        p = ledger_path(ig)
        chain.append(p, FIELDS, row, _key(ig), _acct(ig), _chain_name(p), None, None, _ident(p))
        if not any(r.get("kind") == "owner_seal" for r in led.chained):
            _meta_append(ig, "owner_seal", f"{ig.name}: sealed (owner mode on)")
        _CACHE.clear()
        out.append(ig.name)
    return out


def hwm_load(ig: Path) -> dict:
    return _sealed_load(_hwm_path(ig), _key(ig), _hwm_bind(ig))


def hwm_save(ig: Path, d: dict) -> None:
    _sealed_save(_hwm_path(ig), _key(ig), _hwm_bind(ig), d)


TOMB_KIND = "owner_tomb"                     # round 10 FR10-M1: compaction's record of an archived item
_FINAL = re.compile(r"final=(\w+)")
META_KINDS = ("owner_key", "owner_seal", "owner_reseal", "ledger_notice", "owner_cp", TOMB_KIND)   # owner_cp: round 8, the
# first speed checkpoint of this ledger was written (only then can a missing one be "deleted")   # chain rows that are not decisions


def _meta_append(ig: Path, kind: str, why: str, extra: dict | None = None) -> None:
    """A chain row that is not a decision (round 6: the seal marker, notices that must survive the seal's deletion).
    Written straight to the chain (never through _write: no recursion into ledger())."""
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return
    from smm_core import chain
    key = _key(ig)
    if not key:
        return
    p = ledger_path(ig)
    t = fileio.utcnow().isoformat(timespec="seconds")
    row = {"at": t, "id": kind, "kind": kind, "path": "", "sha256": f"{kind}:{hashlib.sha256((why + t + os.urandom(8).hex()).encode()).hexdigest()[:16]}",
           "media_sha256": "", "decision": "", "by": "owner-side", "expires_at": "", "why": why[:300], **(extra or {})}
    try:
        chain.append(p, FIELDS, row, key, _acct(ig), _chain_name(p), None, None, _ident(p))
    except (PermissionError, TimeoutError):
        pass


def notices(ig: Path, days: int = 7) -> list[dict]:
    """The ledger's own notice rows of the last `days` (they live in the signed chain: deleting the seal or the
    checkpoint cannot erase them)."""
    cut = (fileio.utcnow() - timedelta(days=days)).isoformat()
    return [r for r in ledger(ig).chained if r.get("kind") == "ledger_notice" and r.get("at", "") > cut]


def _notice_once(ig: Path, led: "Ledger", why: str) -> None:
    """Once a day; a notice before the last reseal row never counts (round 7: a new problem after a reseal is recorded
    again, so it needs its own signed reseal)."""
    cut = (fileio.utcnow() - timedelta(hours=24)).isoformat()
    i0 = max((i for i, r in enumerate(led.chained) if r.get("kind") == "owner_reseal"), default=-1)
    if not any(r.get("kind") == "ledger_notice" and r.get("why") == why and r.get("at", "") > cut
               for r in led.chained[i0 + 1:]):
        _meta_append(ig, "ledger_notice", why)


def _hwm_check(ig: Path, led: "Ledger", force: bool = False) -> set:
    if os.environ.get("SMM_AGENT_RUN") == "1" or not _key(ig):
        raw = fileio.load_json(_hwm_path(ig), {}) or {}       # no key here: holds are read (only the safe direction),
        return set(((raw.get("d") or {}) if isinstance(raw, dict) else {}).get("rollback") or [])   # nothing written
    return _hwm_check_(ig, led, force)


def _hwm_check_(ig: Path, led: "Ledger", force: bool = False) -> set:
    """Round 4: the high-water mark of every item's owner decisions (its signed sequence and its newest 'no'), kept by
    the owner side in board/ledger_hwm.json (protected). A ledger that now shows less for an item that is still in it
    (a signed decision or a 'no' gone: a rewrite and re-chain) is tampering: the item is HELD and reported (STOP) until
    the owner checks and runs ledger-confirm."""
    h = hwm_load(ig)
    if h.get("tampered"):                                  # C5-4: a mark someone else wrote: told once, then a new mark
        from smm_core import registry
        registry.log(Path(ig) / "board" / "errors.csv", "ledger", "hwm_tampered",
                     "the decisions' high-water mark was changed outside the owner side (bad MAC): checked from scratch", 1)
        h = {"tampered_at": fileio.utcnow().isoformat(timespec="seconds")}
    items = h.get("items") or {}
    bad = set(h.get("rollback") or [])
    tombs = set(h.get("tombs") or [])                      # round 10: items archived with a tombstone in the chain
    cur = {}
    present = set(led.last) | {r["sha256"] for r in led.requests}
    for sha in present:
        cur[sha] = [led.oseq.last.get(sha, (0, ""))[0], led.no_at.get(sha, "")]
    changed = False
    for sha, (sq, no) in list(items.items()):
        if sha not in present:
            t = led.tombs.get(sha)
            if t is not None:                              # archived by compact: its tombstone keeps the mark (round 10)
                if t["seq"] < int(sq or 0) or (no and t["no"] < no):
                    if sha not in bad:
                        bad.add(sha)
                        changed = True
                continue
            if sha in tombs:                               # its tombstone row is gone from the chain: held
                if sha not in bad:
                    bad.add(sha)
                    changed = True
                continue
            items.pop(sha)                                 # archived before round 10 (no tombstone): no longer tracked
            changed = True
            continue
        c = cur[sha]
        if c[0] < sq or (no and c[1] < no):
            if sha not in bad:
                bad.add(sha)
                changed = True
    for sha, c in cur.items():
        old = items.get(sha, [0, ""])
        new = [max(int(old[0] or 0), c[0]), max(old[1] or "", c[1] or "")]
        if new != old:
            items[sha] = new
            changed = True
    for sha, t in led.tombs.items():
        if sha not in tombs:
            tombs.add(sha)
            changed = True
        if sha not in present and sha not in items:
            items[sha] = [t["seq"], t["no"]]
            changed = True
    if changed or "tampered_at" in h or force:
        hwm_save(ig, {"items": items, "rollback": sorted(bad), "tampered_at": h.get("tampered_at", ""),
                      "cp_seen": h.get("cp_seen") or _cp_path(ig).exists(), "tombs": sorted(tombs)})
    return bad


def unsigned_rows(ig: Path) -> list[dict]:
    """Ledger rows nobody's owner command wrote, or written again (no valid chain link): never a decision; reported."""
    return list(ledger(ig).unsigned)


def blocked(ig: Path) -> str:
    return ledger(ig).blocked


def confirm_ledger(ig: Path, by: str) -> dict:
    """The owner checked the account's signed ledgers (ledger-confirm): each current chain becomes its anchor again.
    Returns {file: rows in the chain}."""
    from smm_core import chain, registry
    _owner_gate(ig, "re-anchoring the ledgers")
    from smm_core import owner as _ow
    if not _ow.is_on(Path(ig).parent.name):              # round 4 FR4-L2: no owner PIN: a re-anchor stays loud (7 days)
        _reanchor_note(Path(ig).parent, by)
    out = {}
    for f in chained_files(Path(ig).parent):
        d = f.parent.parent
        key = _key(d)
        if not key:
            continue
        out[f"{d.name}/board/{f.name}"] = chain.confirm(f, None, key, _acct(d), _chain_name(f), None, _ident(f))
    for d in sorted(x for x in Path(ig).parent.iterdir() if x.is_dir() and (x / "board").is_dir()):
        (Path(d) / "board" / "ledger_hwm.json").unlink(missing_ok=True)   # (round 4 place)
        if ledger_path(d).exists():                       # the owner checked: the current decisions are the new mark
            _hwm_path(d).unlink(missing_ok=True)
            _CACHE.clear()
            _hwm_check(d, Ledger(fileio.read_rows(ledger_path(d), need="sha256"), _key(d), ig=d), force=True)
    for rel in missing_ledgers(Path(ig).parent):          # a file that is gone: its anchor goes too (decisions lost)
        plat, _, name = rel.partition("/board/")
        chain.tip_path(_acct(Path(ig).parent / plat), f"{plat}.{name[:-4]}").unlink(missing_ok=True)
        out[rel] = 0
    _CACHE.clear()
    registry.log(Path(ig) / "board" / "errors.csv", "ledger", "confirmed",
                 f"ledgers confirmed by {by}: " + ", ".join(f"{k} at row {v}" for k, v in out.items()), 2)
    return out


def rows(ig: Path) -> list[dict]:
    return list(ledger(ig).rows)


def _write(ig: Path, row: dict) -> dict:
    """Append one decision. In owner mode a yes is signed with the owner's key when his PIN is unlocked in this process
    (his own terminal); otherwise it is recorded as a REQUEST that grants nothing until `smm.approve sign`."""
    p = ledger_path(ig)
    led = ledger(ig)
    if led.blocked:
        raise Refused(led.blocked)
    from smm_core import chain, owner
    name = Path(ig).parent.name
    if row.get("decision") in ("yes", "no") and row.get("by") != SYSTEM_BY and row.get("kind") != "owner_key" \
            and owner.is_on(name) and owner.unlocked(name):
        sq, prev = led.oseq.next(row["sha256"])            # round 4: the item's next signed sequence number
        row = owner.sign_row(name, ig, "approvals", FIELDS, {k: row.get(k, "") for k in FIELDS}, sq, prev)
    try:
        r = chain.append(p, FIELDS, row, _key(ig, create=True), _acct(ig), _chain_name(p), None, None, _ident(p))
    except (PermissionError, TimeoutError) as e:
        raise Refused(str(e)) from None
    _CACHE.pop(str(p.resolve()), None)
    journal.note(Path(ig).parent, p)
    return r


def grant_sign(ig: Path, ledger: str, fields: list[str], row: dict, grant: bool, keyf: str = "") -> dict:
    """A grant row of another signed ledger (guest / Collab permission), signed by the owner when his PIN is unlocked
    in this process, with the item's next signed sequence number (round 4); else left as a request (owner mode) or as
    before (no owner key). keyf: the field that names the item (guest / page_id)."""
    from smm_core import chain, owner
    name = Path(ig).parent.name
    if grant and owner.is_on(name) and owner.unlocked(name):
        seq = owner.Seq()
        f = Path(ig) / "board" / f"{ledger}.csv"
        if f.exists():
            for r in chain_rows(ig, f, chain.header(f)):
                if r.get("osig") and owner.row_ok(name, ig, ledger, fields, r):
                    seq.ok(str(r.get(keyf, "")).lower(), r)
        return owner.sign_row(name, ig, ledger, fields, {k: row.get(k, "") for k in fields}, *seq.next(str(row.get(keyf, "")).lower()))
    return row


def grant_ok(ig: Path, ledger: str, fields: list[str], row: dict, grant: bool, seq=None, item: str = "") -> bool:
    """seq: an owner.Seq walked in chain order by the caller (round 4: a replayed old grant is out of sequence)."""
    from smm_core import owner
    name = Path(ig).parent.name
    if not owner.is_on(name):
        return True
    if row.get("osig"):
        good = owner.row_ok(name, ig, ledger, fields, row) and (seq is None or seq.ok(item.lower(), row))
        return good or not grant
    return not grant


def waiting_for_pin(ig: Path, now: datetime | None = None) -> list[dict]:
    """Grants CUE recorded from the owner's chat words that wait for his PIN (owner mode)."""
    return ledger(ig).open_requests(now)


def latest(ig: Path, sha: str) -> dict | None:
    """The newest decision row for this exact version, or None."""
    return ledger(ig).latest(sha)


def valid_yes(ig: Path, sha: str, now: datetime | None = None) -> dict | None:
    """The yes row for this exact version if it is the newest decision and not expired."""
    return ledger(ig).valid_yes(sha, now)


def compact(ig: Path, now: datetime | None = None, keep_days: int = KEEP_DAYS) -> int:
    """Move every sha whose newest decision is older than keep_days into board/approvals_archive/approvals_YYYYMM.csv.
    A sha with a still-valid yes, an open request or any decision newer than keep_days always stays. Returns the number
    of rows moved. Round 3 (FR3-L2, C3-1, C3-5): the lock is taken FIRST and the ledger re-read inside it, so a decision
    another owner process appends meanwhile is never dropped; the file is written first and its anchor last."""
    if os.environ.get("SMM_AGENT_RUN") == "1":
        return 0
    p = ledger_path(ig)
    if not p.exists():
        return 0
    from smm_core import chain
    t = _now(now)
    cut = t - timedelta(days=keep_days)
    ledger(ig)                                        # round 7 C7-2: its notice / first-seal rows are written here,
    with chain._Lock(p):                              # outside the lock; inside, the re-read sees them (the lock is
        _CACHE.pop(str(p.resolve()), None)            # re-entrant, so a row appended by the load never waits 60 s)
        led = ledger(ig)
        _CACHE.pop(str(p.resolve()), None)
        led = ledger(ig)                              # the second read holds any row the first one appended
        if led.blocked:
            return 0                                  # never re-chain a ledger the owner has not checked
        newest: dict[str, datetime] = {}
        for r in led.chained:
            at = _t(r.get("at", "")) or t
            newest[r["sha256"]] = max(newest.get(r["sha256"], at), at)
        req = {r["sha256"] for r in led.open_requests(t)}
        old_shas = {sha for sha, at in newest.items() if at < cut and not led.valid_yes(sha, t) and sha not in req
                    and not sha.startswith(("owner_key:", "owner_seal:", "reseal:", "owner_cp:", "tomb:"))
                    and not (sha.startswith("ledger_notice:") and at >= t - timedelta(days=30))}   # round 7: kept 30 days
        if not old_shas:
            return 0
        pin = _old_reseal_pin(led.chained)            # round 10 (C10-2): a pre-round-9 reseal keeps its prefix exact
        if pin >= 0:
            old_shas -= {r["sha256"] for r in led.chained[:pin + 1]}
            if not old_shas:
                return 0
        keep = [r for r in led.chained if r["sha256"] not in old_shas]
        moved = [r for r in led.chained if r["sha256"] in old_shas]
        keep += [_tomb_row(led, sha, t) for sha in sorted(old_shas) if not sha.startswith("ledger_notice:")]
        arch = Path(ig) / "board" / "approvals_archive"
        for r in moved:
            fileio.append_row(arch / f"approvals_{(r['at'] or '0000-00')[:7].replace('-', '')}.csv", FIELDS, r)
        chained = resign_rows(ig, keep, write_tip=False)          # owner signatures do not cover seq/prev: they stay valid
        fileio.write_rows(p, FIELDS, chained + led.unsigned)       # unsigned rows stay visible (report)
        chain.tip_write(_acct(ig), _chain_name(p), len(chained), chained[-1]["mac"] if chained else "")
    _CACHE.pop(str(p.resolve()), None)
    journal.note(Path(ig).parent, p)
    ledger(ig)                                        # round 10: the sealed mark records the new tombstones at once
    return len(moved)


def _tomb_row(led: "Ledger", sha: str, t: datetime) -> dict:
    """Round 10 FR10-M1: the tombstone compaction leaves in the chain for an item it archives: the item, its last owner
    sequence number (and that row's hash), its newest 'no' and its final state. Tombstones are never archived."""
    sq, h = led.oseq.last.get(sha, (0, ""))
    last = led.last.get(sha) or {}
    final = ("held" if sha in led.rollback else last.get("decision") or ("request" if any(
        r["sha256"] == sha for r in led.requests) else "none"))
    no = led.no_at.get(sha, "")
    return {"at": t.isoformat(timespec="seconds"), "id": "tomb", "kind": TOMB_KIND, "path": sha, "sha256": f"tomb:{sha}",
            "media_sha256": f"{sq}|{h}|{no}", "decision": "", "by": "owner-side", "expires_at": "",
            "why": f"archived by compaction (final={final}; owner seq {sq}; newest no {no or '-'}): any later row for "
                   "this item counts only as a fresh owner decision", "okey": "", "osig": ""}


# ---------- items waiting for the owner ----------

def _cfg(ig: Path) -> dict:
    return fileio.load_config(Path(ig))              # inbox paths resolved for this checkout (M4)


def media_names(text: str) -> list[str]:
    """Media files a post pack names in its HEADER (the same parser the publisher uses): 'Media: a.mp4' (comma separated
    for carousels) and 'Cover: x.jpg'."""
    from smm_core import checker
    out = []
    for key in ("Media", "Cover", *_extra_media_fields()):
        v = checker.field(text, key)
        if v and v.strip().lower() not in ("none", "-", "<file>"):
            out += [x.strip() for x in v.split(",") if x.strip()]
    return out


MEDIA_TYPES = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png"}
SIDE_TYPES = {".srt", ".vtt", ".sbv"}      # caption files: hashed into the yes only for a platform that names them (YouTube Captions:)


def _extra_media_fields() -> tuple:
    """Header fields beyond Media/Cover whose files belong to the yes (post_check.extra_media_fields; YouTube: Captions)."""
    from smm_core import platforms
    p = platforms.active()
    if not p.hooks.get("post_check"):
        return ()
    return tuple(getattr(platforms._import(p, p.hooks["post_check"]), "extra_media_fields", ()) or ())


def _extra_media_types() -> set:
    """Extra media suffixes the active platform sends (post_check.extra_media_types; LinkedIn: .pdf documents, D-37)."""
    from smm_core import platforms
    p = platforms.active()
    if not p.hooks.get("post_check"):
        return set()
    return {str(x).lower() for x in (getattr(platforms._import(p, p.hooks["post_check"]), "extra_media_types", ()) or ())}


def media_file(inbox: Path | str, name: str, ig: Path | None = None) -> tuple[Path | None, str]:
    """(path, "") for a media file that may be sent, else (None, why). It must be a plain name of an allowed type, a
    regular readable file directly inside the edited inbox (or, for rendered slides, 'designs/<folder>/slide_NN.png' of
    this account), and not a symlink (D-16: nothing from outside)."""
    from smm_core.checker import safe_name, safe_design_ref
    if ig is not None and safe_design_ref(name):
        f = Path(ig) / name
        base = (Path(ig) / "designs").resolve()
        if f.is_symlink():
            return None, "a symlink (refused)"
        if not f.is_file():
            return None, "missing"
        if not fileio.inside(f, base):
            return None, "outside designs/"
        return f, ""
    if not inbox or not Path(inbox).is_dir():
        return None, "no edited inbox"
    if not safe_name(name):
        return None, "not a plain file name"
    if Path(name).suffix.lower() not in MEDIA_TYPES | _extra_media_types() and not (Path(name).suffix.lower() in SIDE_TYPES and _extra_media_fields()):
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
    """(missing or refused file names, joined sha256 of the good ones) for a post's media (D-16)."""
    from smm_core import media_cache
    names = media_names(text)
    inbox = _cfg(ig).get("edited_inbox", "")
    missing, shas = [], []
    for n in names:
        f, why = media_file(inbox, n, ig)
        if f is None:
            missing.append(n if why == "missing" else f"{n} ({why})")
        else:
            shas.append(f"{n}:{media_cache.sha(ig, f)}")
    return missing, ";".join(shas)


WITHDRAW_FIELDS = ["time", "path", "sha256", "why", "status", "note"]


def _in_postiz(ig: Path, sha: str) -> bool:
    """True when this version is (or may be) waiting in Postiz: its last board/postiz_log.csv row is queue or sending."""
    last = ""
    for r in fileio.read_rows(Path(ig) / "board" / "postiz_log.csv"):
        if r.get("sha256") == sha:
            last = r.get("mode", "")
    return last in ("queue", "sending")


def request_withdraw(ig: Path, path: str, sha: str, why: str, t: datetime) -> bool:
    """The owner said no to, or edited, a version that is already in Postiz: list it in board/postiz_withdraw.csv.
    tools/postiz_publish.py withdraw deletes it from Postiz (smm.approve runs it at once; every tick retries)."""
    if not _in_postiz(ig, sha):
        return False
    p = Path(ig) / "board" / "postiz_withdraw.csv"
    fileio.append_row(p, WITHDRAW_FIELDS, {"time": fileio.ist_stamp(t), "path": path, "sha256": sha, "why": why,
                                           "status": "pending", "note": ""})
    journal.note(Path(ig).parent, p)
    return True


def pending_withdraws(ig: Path) -> list[dict]:
    """Latest row per sha in board/postiz_withdraw.csv whose status is pending."""
    last: dict[str, dict] = {}
    for r in fileio.read_rows(Path(ig) / "board" / "postiz_withdraw.csv"):
        last[r["sha256"]] = r
    return [r for r in last.values() if r.get("status") == "pending"]


def _verdict(line: str) -> str:
    return "fail" if re.search(r"\b(REJECT|FAIL)\b", line, re.I) else "pass" if re.search(r"\bPASS\b", line, re.I) else ""


def review_map(ig: Path) -> dict[str, list[tuple[float, str]]]:
    """Every pack review read once: {"<week>/<post>.md" (or "<week>/<date>/<post>.md"): [(review mtime, pass|fail), ...]}
    newest first. A review line names the post at its start: '- 2026-W52/post_1.md: PASS ...'."""
    out: dict[str, list[tuple[float, str]]] = {}
    pat = re.compile(r"^\s*[-*]?\s*\**\s*((?:[\w-]+/){1,2}post_\d+\.md)\s*\**\s*[:\-\u2013\u2014|]\s*(.*)$")
    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_pack_*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
    for f in files[:30]:
        mt = f.stat().st_mtime
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = pat.match(line)
            if m:
                v = _verdict(m.group(2))
                if v:
                    out.setdefault(m.group(1), []).append((mt, v))
    return out


def _review_for(rmap: dict, key: str, newer_than: float) -> str:
    for mt, v in rmap.get(key, []):
        if mt + 1 >= newer_than:
            return v
        break
    return ""


def _plan_review(ig: Path, newer_than: float) -> str:
    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_plan_review_*.md"), key=lambda f: f.stat().st_mtime)
    for f in reversed(files):
        if f.stat().st_mtime + 1 < newer_than:
            break
        t = f.read_text(encoding="utf-8", errors="ignore")
        return "fail" if REVIEW_FAIL.search(t) else "pass" if re.search(r"verdict\**\s*:\s*\**\s*pass", t, re.I) else ""
    return ""


def _recent_weeks(ig: Path, n: int = PACK_WEEKS) -> list[Path]:
    weeks = sorted(d for d in (Path(ig) / "pack").glob("*") if d.is_dir())
    return weeks[-n:]


def post_files(ig: Path) -> list[Path]:
    out = []
    for w in _recent_weeks(ig):
        out += sorted(w.glob("post_*.md")) + sorted(w.glob("*/post_*.md"))
    return out


def _sig(ig: Path, niche: str | None) -> tuple:
    files = post_files(ig) + sorted(Path(ig).glob(f"plans/{_pfx()}_p*_*.md"))[-4:] + sorted((Path(ig) / "checks").glob(f"{_pfx()}_p*_*.md"))[-30:]
    files += sorted((Path(ig) / "community").glob(f"{_pfx()}_*-drafts_*.md"))[-200:]
    files += [Path(ig) / "community" / n for n in ("items_seen.csv", "comments_new.csv", "dms_new.csv")]
    files.append(Path(ig) / "config.json")
    inbox = _cfg(ig).get("edited_inbox", "")
    if inbox:
        files.append(Path(inbox))                              # a folder's mtime changes when a media file arrives
    files += sorted((Path(ig) / "designs").glob("*"))[-60:]
    return (niche, tuple((str(f), *_stat_key(f)) for f in files))


_ITEMS: dict[str, tuple[tuple, list[dict]]] = {}


def items(ig: Path, niche: str | None = None) -> list[dict]:
    """Every item the owner could answer now (posts of the last PACK_WEEKS pack weeks, plan, pillars, reply drafts of the
    last DRAFT_DAYS days) at its current version. Cached until one of those files changes."""
    from smm_core import checker
    from smm_core.platforms import hook
    community = hook("community")
    ig = Path(ig)
    key = str(ig.resolve())
    sig = _sig(ig, niche)
    hit = _ITEMS.get(key)
    if hit and hit[0] == sig:
        return [dict(i) for i in hit[1]]
    out: list[dict] = []
    rmap = review_map(ig)
    for post in post_files(ig):
        text = post.read_text(encoding="utf-8")
        sha = file_hash(post)
        rel = _rel(ig, post)
        problems = checker.check(text, regulated=niche)
        week_rel = rel[len("pack/"):] if rel.startswith("pack/") else "/".join(post.parts[-2:])
        review = _review_for(rmap, week_rel, post.stat().st_mtime)
        missing, _ = media_state(ig, text)
        title = (text.splitlines() or [""])[0].lstrip("# ").strip()
        out.append({"id": make_id("post", sha), "kind": "post", "path": rel, "sha256": sha, "title": title, "text": text,
                    "problems": problems, "review": review, "missing_media": missing, "pack": pack_keys(rel, text),
                    "ready": not problems and review == "pass"})
    _one_post_per_media(ig, out)
    plans = sorted(ig.glob(f"plans/{_pfx()}_plan_*.md"))
    if plans:
        plan = plans[-1]
        sha = file_hash(plan)
        review = _plan_review(ig, plan.stat().st_mtime)
        out.append({"id": make_id("plan", sha), "kind": "plan", "path": _rel(ig, plan), "sha256": sha,
                    "title": f"Weekly plan {plan.stem[8:]}", "text": plan.read_text(encoding="utf-8"), "pack": [],
                    "problems": [], "review": review, "missing_media": [], "ready": review == "pass"})
    pillars = sorted(ig.glob(f"plans/{_pfx()}_pillars_*.md"))
    if pillars:
        p = pillars[-1]
        sha = file_hash(p)
        out.append({"id": make_id("pillars", sha), "kind": "pillars", "path": _rel(ig, p), "sha256": sha,
                    "title": f"Monthly pillars {p.stem[11:]}", "pack": [],
                    "text": p.read_text(encoding="utf-8"), "problems": [], "review": "", "missing_media": [], "ready": True})
    srcs = community.sources(ig)
    cut = fileio.utcnow().timestamp() - DRAFT_DAYS * 86400
    for f in sorted(ig.glob(f"community/{_pfx()}_*-drafts_*.md")):
        if f.stat().st_mtime < cut:
            continue
        for d in community.parse_drafts(f.read_text(encoding="utf-8")):
            if not d.get("draft"):
                continue
            sha = community.item_sha(d)
            src = srcs.get(d["item"])
            problems = community.check_item(d, niche=niche) + community.check_source(d, src)
            out.append({"id": make_id("reply", sha), "kind": "reply", "path": f"{_rel(ig, f)}#{d['item']}", "sha256": sha,
                        "title": f"{d.get('kind')}: {community.recipient(src, d, snippet=False)} ({d.get('label', '')})", "text": d["draft"], "draft": d,
                        "source": src, "recipient": community.recipient(src, d), "pack": [],
                        "recipient_short": community.recipient(src, d, snippet=False),
                        "problems": problems, "review": "", "missing_media": [], "ready": not problems})
    _ITEMS[key] = (sig, out)
    return [dict(i) for i in out]


def _rel(ig: Path, path: Path | str) -> str:
    p = Path(path)
    try:
        return p.resolve().relative_to(Path(ig).resolve()).as_posix()
    except ValueError:
        return p.as_posix()


# ---------- the 48 h clock (board/approval_queue.json, keyed by full sha256) ----------

def _queue_file(ig: Path) -> Path:
    return Path(ig) / "board" / "approval_queue.json"


def _load_seen(ig: Path) -> dict:
    """{sha256: {"first_seen": iso, "id": id}}. A corrupt file starts empty (and is rewritten atomically); old files
    keyed by short id are converted by the caller."""
    d = fileio.load_json(_queue_file(ig), {})
    return d if isinstance(d, dict) else {}


def _save_seen(ig: Path, seen: dict) -> None:
    fileio.atomic_write_json(_queue_file(ig), seen)
    journal.note(Path(ig).parent, _queue_file(ig))


def _first_seen(ig: Path, ready: list[dict], now: datetime, all_items: list[dict] | None = None) -> dict:
    seen = _load_seen(ig)
    changed = False
    live = {i["sha256"] for i in (all_items or ready)}
    for k in [k for k in seen if not re.fullmatch(r"[0-9a-f]{64}", k)]:     # old format: short id -> time
        v = seen.pop(k)
        hit = next((i for i in (all_items or ready) if i["id"].split("-", 1)[-1].startswith(k.split("-", 1)[-1].lower())), None)
        if hit and isinstance(v, str):
            seen.setdefault(hit["sha256"], {"first_seen": v, "id": hit["id"]})
        changed = True
    for i in ready:
        if i["sha256"] not in seen:
            seen[i["sha256"]] = {"first_seen": now.isoformat(timespec="seconds"), "id": i["id"]}
            changed = True
    waiting = {i["sha256"] for i in ready}
    for k in list(seen):                                                    # prune: decided or gone, older than 14 days;
        v = seen[k]                                                         # round 3 B R3-L5: also a decided entry whose
        ft = _t(v.get("first_seen", "") if isinstance(v, dict) else "")    # file still exists (never waiting again)
        if (k not in live or k not in waiting) and (ft is None or now - ft > QUEUE_KEEP):
            del seen[k]
            changed = True
    if changed:
        _save_seen(ig, seen)
    return seen


SYSTEM_BY = "system-move"
CARRY_MAX = timedelta(days=14)
_OWNER_AT = re.compile(r"owner yes (\S+) at (\S+?)[;)]")


def owner_yes_at(r: dict) -> datetime | None:
    """When the owner's own yes behind this row was given (a carried row names it)."""
    if r.get("by") == SYSTEM_BY:
        m = _OWNER_AT.search(r.get("why", "") or "")
        return _t(m.group(2)) if m else None
    return _t(r.get("at", ""))


def carry_yes(ig: Path, yes: dict, slot: datetime, now: datetime | None = None) -> dict | None:
    """Round 2 B MEDIUM: the SYSTEM moved an approved post to a later slot (LinkedIn cadence, a full day, a missed slot):
    the same version keeps the owner's yes, carried to the new slot + HANDOFF, as long as that is within CARRY_MAX of his
    own yes. Only a new version (an owner edit, his own 'Publish at') needs a new yes. Returns the carried row, or None
    (then the post is asked again in the next pack before the yes runs out: _stale_yes)."""
    from smm_core import publisher
    t = _now(now)
    led = ledger(ig)
    cur = led.valid_yes(yes["sha256"], t)
    if not cur or cur.get("kind") != "post" or cur is not led.latest(yes["sha256"]):
        return None
    oat = owner_yes_at(cur)
    until = slot.astimezone(timezone.utc) + publisher.HANDOFF
    if oat is None or until > oat + CARRY_MAX:
        return None
    exp = _t(cur.get("expires_at", ""))
    if exp and exp >= until:
        return cur
    oid = cur.get("id", "")
    row = {k: cur.get(k, "") for k in ("id", "kind", "path", "sha256", "media_sha256")}
    row.update(at=t.isoformat(timespec="seconds"), decision="yes", by=SYSTEM_BY, expires_at=until.isoformat(timespec="seconds"),
               why=f"the system moved its slot (owner yes {oid} at {oat.isoformat(timespec='seconds')}); slot "
                   f"{slot.isoformat(timespec='minutes')}")
    _write(ig, row)
    return ledger(ig).latest(yes["sha256"])


def _stale_yes(ig: Path, led, item: dict, t: datetime) -> bool:
    """VERIFY_PC bug 1: a post whose yes ran out before it ever reached the platform (never sent, missed while the PC was off,
    failed, cancelled) is waiting for the owner again, so list/relist/yes --pack cover it like any other post."""
    r = led.last.get(item["sha256"])
    if not r or item["kind"] != "post" or r["decision"] != "yes":
        return False
    from smm_core import publisher
    if publisher.send_state(ig, item["sha256"]) in ("queued", "error", "stuck"):
        return False
    if not led.valid_yes(item["sha256"], t):
        return True
    exp, oat = _t(r.get("expires_at", "")), owner_yes_at(r)    # round 2 B: a yes that cannot be carried to the post's
    if exp and oat and exp - t < timedelta(hours=36):         # slot any more is asked again BEFORE it runs out
        sl = publisher.planned_slot(ig, Path(ig) / item["path"], t)
        if sl is not None and sl + publisher.HANDOFF > exp and sl + publisher.HANDOFF > oat + CARRY_MAX:
            return True
    return False


def _main_media(ig: Path, text: str) -> str:
    """'name:sha256' of a post's main video/image file as it is now in the edited inbox ('' when none or missing).
    By content, not name: the owner's model may reuse a file name for a new clip."""
    from smm_core import checker
    m = (checker.field(text, "Media") or "").split(",")[0].strip()
    if m.lower() in ("", "none", "-", "<file>"):
        return ""
    _, joined = media_state(ig, f"Media: {m}\n")
    return joined.split(";")[0] if joined else ""


def sent_media(ig: Path, except_sha: str = "") -> dict[str, str]:
    """{'name:sha256' of the main media: post path} of every version that is (or may be) in Postiz or live
    (board/published.csv, latest row per version: queue, published or sending), from the media hashes of its yes.
    One video goes out once (E2E 29 Dec 2026: a rewrite next to an approved version must never be a second upload)."""
    from smm_core import modes                     # one shared answer for every sender and check (V3 R7-2)
    out = {}
    yes_media = {r["sha256"]: r.get("media_sha256", "") for r in rows(ig) if r.get("decision") == "yes" and r.get("kind") == "post"}
    # every sender's own log: the runner's published.csv, the direct postiz_publish.py send (postiz_log.csv, VERIFY_YT B1)
    # and the YouTube API sender (yt_api_log.csv); latest row per version in each
    names = ["published.csv", "postiz_log.csv"] + sorted(f.name for f in (Path(ig) / "board").glob("*_api_log.csv"))   # yt_, fb_ (D-29, FD-07)
    for name in names:
        last: dict[str, dict] = {}
        for r in fileio.read_rows(Path(ig) / "board" / name):
            last[r.get("sha256", "")] = r
        for sha, r in last.items():
            path = r.get("path") or r.get("file") or ""
            if sha == except_sha or not modes.taken(r) or not path:
                continue
            if "/pack/" in path:
                path = "pack/" + path.split("/pack/", 1)[1]
            first = (yes_media.get(sha, "").split(";") or [""])[0]
            if first:
                out.setdefault(first, path)
    return out


def _one_post_per_media(ig: Path, items_: list[dict]) -> None:
    """Two pack files for one video (a rewrite next to the version it replaces, or a video already sent): only the
    newest unsent one is offered; the others are not ready, with the reason."""
    sent = sent_media(ig)
    newest: dict[str, tuple[float, str]] = {}
    for i in items_:
        m = _main_media(ig, i["text"]) if i["ready"] else ""
        i["_media"] = m
        if m:
            mt = (Path(ig) / i["path"]).stat().st_mtime
            if m not in newest or (mt, i["path"]) > newest[m]:
                newest[m] = (mt, i["path"])
    for i in items_:
        m = i.pop("_media", "")
        if not m:
            continue
        name = m.split(":", 1)[0]
        if m in sent and sent[m] != i["path"]:
            i["ready"] = False
            i["problems"] = i["problems"] + [f"its video {name} already went out as {sent[m]} (one video, one upload)"]
        elif newest[m][1] != i["path"]:
            i["ready"] = False
            i["problems"] = i["problems"] + [f"a newer pack file names the same video {name}: {newest[m][1]}"]


def pending(ig: Path, niche: str | None = None, now: datetime | None = None) -> list[dict]:
    """Items ready for the owner and not yet answered, oldest first, each with 'expired' (True after 48 h unanswered)."""
    from smm_core.platforms import hook
    community = hook("community")
    t = _now(now)
    sent = community.sent_shas(ig)
    led = ledger(ig)
    all_items = items(ig, niche)
    ready = [i for i in all_items if i["ready"] and i["sha256"] not in sent and (i["sha256"] not in led.last or _stale_yes(ig, led, i, t))]
    seen = _first_seen(ig, ready, t, all_items)
    for i in ready:
        i["first_seen"] = (seen.get(i["sha256"]) or {}).get("first_seen", t.isoformat())
        age = t - (_t(i["first_seen"]) or t)
        i["expired"] = i["kind"] in ("post", "reply") and age > PENDING_EXPIRES
        i["expired_why"] = "48h" if i["expired"] else ""
        if i["kind"] == "reply" and community.window_closed_src(i["draft"], i.get("source"), t):
            i["expired"], i["expired_why"] = True, "window"
    return sorted(ready, key=lambda i: i["first_seen"])


def repeated_nos(ig: Path, niche: str | None = None) -> list[dict]:
    """Post files that are byte for byte a version the owner said no to, under another name (a 'rewrite' that changed
    nothing): never offered again (same sha256), so the report says so instead of the post going quiet (E2E_FULL)."""
    led = ledger(ig)
    out = []
    for i in items(ig, niche):
        r = led.latest(i["sha256"]) if i["kind"] == "post" else None
        if r and r.get("decision") == "no" and r.get("path") and r["path"] != i["path"]:
            out.append({"path": i["path"], "same_as": r["path"], "why": (r.get("why") or "")[:120]})
    return out


class Refused(Exception):
    pass


def find(ig: Path, item_id: str, niche: str | None = None) -> dict | None:
    """The item with this id (full id, or a unique prefix of at least 6 hex). Two different live items matching the
    same short id are refused as ambiguous: the owner's yes can never land on the other one."""
    q = item_id.strip().upper()
    if "-" not in q or len(q.split("-", 1)[1]) < 6:
        return None
    hits = {i["sha256"]: i for i in items(ig, niche) if i["id"].upper() == q or (i["id"].upper().startswith(q) and i["id"][0] == q[0])}
    if len(hits) > 1:
        raise Refused(f"ambiguous id {item_id}: {len(hits)} items match; use the full id from list")
    return next(iter(hits.values()), None)


def relist(ig: Path, item_id: str, now: datetime | None = None) -> str:
    """Restart the 48 h clock of an expired item (the platform manager lists it again in the next pack)."""
    i = find(ig, item_id)
    if not i:
        raise Refused(f"no item {item_id} at its current version")
    seen = _load_seen(ig)
    seen[i["sha256"]] = {"first_seen": _now(now).isoformat(timespec="seconds"), "id": i["id"]}
    _save_seen(ig, seen)
    return i["id"]


def relist_pack(ig: Path, key: str, niche: str | None = None, now: datetime | None = None) -> list[str]:
    """M5: restart the 48 h clock of every expired post of one day (YYYY-MM-DD) or week (YYYY-Www) pack, so CUE can offer
    the pack again in one line. Nothing is approved by this."""
    key = key.strip()
    if not re.fullmatch(r"\d{4}-W\d{2}|\d{4}-\d{2}-\d{2}", key):
        raise Refused("pack key: a day YYYY-MM-DD or a week YYYY-Www")
    t = _now(now)
    its = [i for i in pending(ig, niche, t) if i["kind"] == "post" and key in i.get("pack", []) and i["expired"]
           and i.get("expired_why") != "window"]
    if not its:
        raise Refused(f"no expired post in pack {key}")
    seen = _load_seen(ig)
    for i in its:
        seen[i["sha256"]] = {"first_seen": t.isoformat(timespec="seconds"), "id": i["id"]}
    _save_seen(ig, seen)
    return [i["id"] for i in its]


def _first_seen_of(ig: Path, sha: str) -> datetime | None:
    v = _load_seen(ig).get(sha)
    return _t(v.get("first_seen", "")) if isinstance(v, dict) else None


def decide(ig: Path, item_id: str, decision: str, by: str, why: str = "", new_text: str | None = None,
           niche: str | None = None, now: datetime | None = None, item: dict | None = None,
           planned: set | None = None) -> dict:
    """Record the owner's answer for one item. decision: yes | no | edit (edit = his own new text, approved as given).

    Channel-agnostic: chat (smm.approve CLI, run by CUE) today, a Telegram bot later. Returns the ledger row written.
    Raises Refused with a plain reason when the item cannot be approved as asked. An edit is checked BEFORE any file
    changes: a refused edit leaves the item exactly as it was."""
    from smm_core import checker
    from smm_core.platforms import hook
    community = hook("community")
    ig = Path(ig)
    t = _now(now)
    item = item or find(ig, item_id, niche)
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
    if item["kind"] in ("post", "reply"):
        first = _first_seen_of(ig, item["sha256"])
        if first and t - first > PENDING_EXPIRES and not ledger(ig).latest(item["sha256"]):
            raise Refused("expired: waited more than 48 h. Ask the platform manager to list it again (smm.approve relist)")
        if item["kind"] == "reply" and community.window_closed_src(item["draft"], item.get("source"), t):
            from smm_core import platforms
            raise Refused(f"{platforms.active().name}'s reply window has closed for this message (F16); it cannot be sent")
    old_post = (item["path"], item["sha256"]) if item["kind"] == "post" and decision == "edit" else None
    old_draft = (item.get("draft") or {}).get("draft")
    write_after = None
    if decision == "edit":
        if new_text is None:
            raise Refused("edit needs the new text (--file)")
        if item["kind"] == "reply":
            d = dict(item["draft"], draft=new_text.strip(), template="owner")
            probs = community.check_item(d, niche=niche) + community.check_source(d, item.get("source"))
            item = dict(item, sha256=community.item_sha(d), draft=d, text=d["draft"], problems=probs)
        else:
            probs = checker.check(new_text, regulated=niche) if item["kind"] == "post" else []
            item = dict(item, sha256=text_hash(new_text), text=new_text, problems=probs, review="pass")
        item["id"] = make_id(item["kind"], item["sha256"])
        if item["problems"]:
            raise Refused("checks fail on your edited text, nothing changed: " + "; ".join(item["problems"][:5]))
        write_after = new_text
    elif item["problems"]:
        raise Refused("checks fail, fix first: " + "; ".join(item["problems"][:5]))
    if decision == "yes" and item["kind"] in ("post", "plan") and item.get("review") != "pass":
        raise Refused("not reviewed yet, or the review rejected this version (only reviewed items can be approved; "
                      "an owner edit is his own version and needs no review)")
    media = ""
    if item["kind"] == "post":
        missing, media = media_state(ig, item["text"])
        if missing:
            raise Refused("media not in the edited inbox yet (INPUT/02_EDITED): " + ", ".join(missing))
    if write_after is not None:                                   # every check passed: now change the file
        backup = ig / "board" / "edits"
        stamp = t.strftime("%Y%m%dT%H%M%S")
        fpath, _, iid = item["path"].partition("#")
        f = ig / fpath
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, backup / f"{stamp}_{f.name}")
        journal.note(ig.parent, backup / f"{stamp}_{f.name}")
        if item["kind"] == "reply":
            if not community.replace_draft(f, iid, write_after.strip(), old_text=old_draft):
                raise Refused("the draft block was not found (the file changed): run list again")
        else:
            fileio.atomic_write_text(f, write_after)
            if file_hash(f) != item["sha256"]:
                raise Refused("the file could not be saved as given")
        journal.note(ig.parent, f)
    exp = plan_expiry(t) if item["kind"] == "plan" else t + VALID_FOR[item["kind"]]
    slot_note = ""
    if item["kind"] == "post":            # V3 final B F-H1: a yes lasts until the post's planned slot (+1 h), up to 14 days
        from smm_core import publisher
        sl = publisher.planned_slot(ig, Path(ig) / item["path"].partition("#")[0], t, planned)
        if sl is not None:
            if planned is not None:
                planned.add(publisher._slot_key(sl.isoformat()))
            if t + VALID_FOR["post"] < sl + publisher.HANDOFF <= t + timedelta(days=14):
                exp = sl + publisher.HANDOFF
            slot_note = f"; slot {sl.isoformat(timespec='minutes')}"
    row = {"at": t.isoformat(timespec="seconds"), "id": item["id"], "kind": item["kind"], "path": item["path"],
           "sha256": item["sha256"], "media_sha256": media, "decision": "yes", "by": by,
           "expires_at": exp.isoformat(timespec="seconds"), "why": (why[:270] + slot_note)[:300]}
    _write(ig, row)
    if old_post and old_post[1] != row["sha256"]:
        row["withdraw"] = request_withdraw(ig, old_post[0], old_post[1], f"owner edited it (new version {row['id']})", t)
    return row


# ---------- packs: one owner answer for a day's or a week's items, one ledger row per item ----------

def pack_keys(rel: str, text: str) -> list[str]:
    """The packs a post belongs to: its week (pack/<week>/...) and its day (pack/<week>/<date>/..., or the date of its
    'Publish at:' line)."""
    from smm_core import checker
    parts = rel.split("/")
    keys = [parts[1]] if len(parts) >= 3 and parts[0] == "pack" else []
    if len(parts) >= 4 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[2]):
        keys.append(parts[2])
    at = checker.field(text, "Publish at")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", at or "")
    if m and m.group(1) not in keys:
        keys.append(m.group(1))
    return keys


def pack_digest(its: list[dict], ig: Path | None = None) -> str:
    """The digest of exactly these versions AND their media bytes (VERIFY_YT B3: a video or thumbnail swapped between the
    list and the owner's yes gives a new pack id, so the old yes is refused)."""
    parts = []
    for i in its:
        media = media_state(ig, i.get("text", ""))[1] if ig is not None else ""
        parts.append(f"{i['sha256']}#{media}")
    return hashlib.sha256("|".join(sorted(parts)).encode()).hexdigest()[:8]


def media_digest(ig: Path, text: str) -> str:
    """8 hex of a post's media hashes as they are now (shown next to the item in list, so CUE shows what he approves)."""
    m = media_state(ig, text)[1]
    return hashlib.sha256(m.encode()).hexdigest()[:8] if m else ""


def pack_items(ig: Path, key: str, niche: str | None = None, now: datetime | None = None) -> tuple[str, list[dict]]:
    """(pack id, items) for a day (YYYY-MM-DD) or week (YYYY-Www) key: every ready, unanswered, unexpired post of that
    pack with its media present. The pack id carries the digest of exactly these versions."""
    key = key.strip()
    if not re.fullmatch(r"\d{4}-W\d{2}|\d{4}-\d{2}-\d{2}", key):
        raise Refused("pack key: a day YYYY-MM-DD or a week YYYY-Www")
    its = [i for i in pending(ig, niche, now) if i["kind"] == "post" and key in i.get("pack", [])
           and not i["expired"] and not i["missing_media"]]
    return f"PK-{key}-{pack_digest(its, ig)}", its


def decide_pack(ig: Path, pack_id: str, by: str, why: str = "", skip: list[str] | None = None,
                niche: str | None = None, now: datetime | None = None) -> list[dict]:
    """The owner's yes for a whole pack he was shown (pack id from pack_items). Refused when any item changed since
    (different digest). skip: item ids he left out (they stay pending for their own answer). One ledger row per item,
    each with its own sha256 and why 'pack <id>'."""
    m = re.fullmatch(r"PK-(\d{4}-W\d{2}|\d{4}-\d{2}-\d{2})-([0-9a-f]{8})", pack_id.strip())
    if not m:
        raise Refused("pack id looks like PK-2026-W52-1a2b3c4d (from: list --pack <day|week>)")
    pid, its = pack_items(ig, m.group(1), niche, now)
    if pid != pack_id.strip():
        raise Refused("the pack changed since it was listed (a post was edited, added, answered or expired): list it again")
    skip_u = {s.strip().upper() for s in (skip or []) if s.strip()}
    out = []
    planned: set = set()                  # the slots the pack's earlier posts get, so each post plans its own
    for i in its:
        if i["id"].upper() in skip_u:
            continue
        out.append(decide(ig, i["id"], "yes", by=by, why=(f"pack {pack_id}" + (f": {why}" if why else ""))[:300],
                          niche=niche, now=now, item=i, planned=planned))
    if not out:
        raise Refused("nothing to approve in this pack")
    return out


def undo_pack(ig: Path, pack_id: str, by: str, why: str = "", now: datetime | None = None) -> list[dict]:
    """Take back a pack yes that is only part of a combined yes which could not be recorded for every team (D-32: all or
    nothing). Each of its posts that is not in Postiz yet gets a row that ends its yes at once (expires_at = now): it is
    not sent, and it is offered again for the owner's answer. Never touches a post already handed to Postiz."""
    from smm_core import publisher
    t = _now(now)
    led = ledger(ig)
    out = []
    for r in list(led.last.values()):
        if r.get("decision") == "yes" and r.get("kind") == "post" and (r.get("why") or "").startswith(f"pack {pack_id.strip()}") \
                and publisher.send_state(ig, r["sha256"]) not in ("queued", "stuck", "error"):
            row = {**r, "at": t.isoformat(timespec="seconds"), "by": by, "expires_at": t.isoformat(timespec="seconds"),
                   "why": (f"undone: {why}" if why else "undone")[:300]}
            _write(ig, row)
            out.append(row)
    return out


# ---------- readers for the senders and the report ----------

def approved(ig: Path, kind: str, now: datetime | None = None) -> list[dict]:
    """Valid yes rows of one kind (newest decision per sha, not expired), in ledger order."""
    led = ledger(ig)
    t = _now(now)
    out = [r for r in led.last.values() if r["kind"] == kind and led.valid_yes(r["sha256"], t)]
    order = {id(r): i for i, r in enumerate(led.rows)}
    return sorted(out, key=lambda r: order.get(id(r), 0))


def superseded(ig: Path, row: dict) -> bool:
    """True when a later decision exists for the same file at another version (the owner edited it, or a newer version
    was approved or refused): the old version's yes is history, not a 'changed after the yes' problem."""
    led = ledger(ig)
    idx = led.by_path.get(row.get("path", ""), [])
    mine = [i for i in idx if led.rows[i]["sha256"] == row["sha256"]]
    if not mine:
        return False
    return any(i > mine[-1] and led.rows[i]["sha256"] != row["sha256"] for i in idx)


def plan_pass(ig: Path, now: datetime | None = None) -> dict | None:
    """The yes for THIS week's plan: the newest plans/<P>_plan_*.md at its current sha, still valid. An older plan's yes
    never counts for a newer plan (the Sunday pass is tied to that plan file)."""
    plans = sorted(Path(ig).glob(f"plans/{_pfx()}_plan_*.md"))
    if not plans:
        return None
    return valid_yes(ig, file_hash(plans[-1]), now)


def plan_expiry(t: datetime) -> datetime:
    """A plan yes lasts until the next Sunday 10:00 account time, when the next plan is written; never less than 24 h (a plan
    approved on Sunday morning before 10:00 lasts until the following Sunday)."""
    loc = t.astimezone(fileio.TZ)
    days = (6 - loc.weekday()) % 7
    end = (loc + timedelta(days=days)).replace(hour=10, minute=0, second=0, microsecond=0)
    while end - loc < timedelta(hours=24):
        end += timedelta(days=7)
    return end.astimezone(timezone.utc)


def show_time(v: str) -> str:
    """A stored time as the owner reads it: account time, minute precision."""
    d = _t(v)
    return (d.astimezone(fileio.TZ).strftime("%Y-%m-%d %H:%M ") + fileio.TZ.tzname(d)) if d else v


# ---------- the owner's signature on CUE's recorded requests (round 3, smm_core.owner) ----------

GRANT_FILES = {"li_guest_permissions.csv": "guest", "fb_collab_permissions.csv": "page_id"}


def requests(acc: Path, now: datetime | None = None) -> list[dict]:
    """Every grant CUE recorded from the owner's chat words that waits for his PIN, on every platform of the account:
    [{"ig", "ledger", "what", "row"}]. Empty when the owner PIN is not set (nothing waits: grants count as before)."""
    from smm_core import chain, lost_answer, owner
    acc = Path(acc)
    if not owner.is_on(acc.name):
        return []
    out = []
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and (d / "board").is_dir()):
        if ledger_path(ig).exists():
            for r in ledger(ig).open_requests(now):
                out.append({"ig": ig, "ledger": "approvals", "row": r,
                            "what": f"{ig.name}: {r.get('decision')} {r.get('id')} {r.get('kind')} {r.get('path')}"})
        for r in lost_answer.resend_requests(ig):
            out.append({"ig": ig, "ledger": "send_attempts", "row": r, "what": f"{ig.name}: resend {r.get('key', '')[:20]}"})
        for fname, keyf in GRANT_FILES.items():
            f = ig / "board" / fname
            if not f.exists():
                continue
            fields = chain.header(f)
            last, okd, seq = {}, set(), owner.Seq()
            for r in chain_rows(ig, f, fields):
                last[r.get(keyf, "")] = r
                if grant_ok(ig, f.stem, fields, r, r.get("status") == "granted", seq, str(r.get(keyf, ""))):
                    okd.add(id(r))
            for k, r in last.items():
                if r.get("status") == "granted" and id(r) not in okd:
                    out.append({"ig": ig, "ledger": f.stem, "row": r, "fields": fields,
                                "what": f"{ig.name}: permission granted for {k}"})
    return out


def sign_requests(acc: Path, items: list[dict], now: datetime | None = None) -> list[str]:
    """Append one owner-signed row per request (the owner's PIN must be unlocked in this process). A post whose file
    changed since his words is skipped (a new version needs a new yes)."""
    from smm_core import lost_answer, owner
    acc = Path(acc)
    if not owner.unlocked(acc.name):
        raise owner.NeedPin("the owner's PIN is needed to sign")
    done = []
    for it in items:
        ig, r = it["ig"], it["row"]
        odd = time_problem(r, now)
        if odd:                                           # round 9 (C9-3): never sign a future-dated or over-long yes
            done.append(f"SKIPPED {it['what']}: {odd}")
            continue
        if it["ledger"] == "approvals":
            f = ig / str(r.get("path", "")).partition("#")[0]
            if r.get("kind") == "post" and (not f.is_file() or file_hash(f) != r["sha256"]):
                done.append(f"SKIPPED {it['what']}: the file changed since his yes (a new version needs a new yes)")
                continue
            new = {k: r.get(k, "") for k in FIELDS if k not in ("okey", "osig", "seq", "prev", "mac")}
            new["by"] = owner.BY
            _write(ig, new)
        elif it["ledger"] == "send_attempts":
            lost_answer.record(ig, r["key"], "owner", "owner_resend", (r.get("note", "") + " (signed)")[:150], now)
        else:
            fields = it["fields"]
            new = {k: r.get(k, "") for k in fields if k not in ("okey", "osig", "seq", "prev", "mac")}
            new["by"] = owner.BY
            f = ig / "board" / f"{it['ledger']}.csv"
            signed_append(ig, f, fields, grant_sign(ig, it["ledger"], fields, new, True, GRANT_FILES[f.name]))
        done.append(f"SIGNED {it['what']}")
    return done


LOUD_DAYS = 7


def _watch_path(acc: Path) -> Path:
    from smm_core import chain
    return chain.tip_path(_acct(Path(acc) / "x"), "account.watch").with_suffix(".json")


def _acc_key(acc: Path) -> bytes:
    return _key(Path(acc) / "x")


def watch_load(acc: Path) -> dict:
    return _sealed_load(_watch_path(acc), _acc_key(acc), "watch")


def watch_save(acc: Path, d: dict) -> None:
    _sealed_save(_watch_path(acc), _acc_key(acc), "watch", d)


def _reanchor_note(acc: Path, by: str) -> None:
    w = watch_load(acc)
    w.setdefault("reanchors", []).append({"at": fileio.utcnow().isoformat(timespec="seconds"), "by": str(by)[:60]})
    watch_save(acc, w)


def owner_watch(acc: Path, now: datetime | None = None) -> list[str]:
    """Round 4: the loud lines of the last 7 days, shown first in every To do, in the approvals list and in the daily
    update: an owner key change (old and new fingerprint over ALL accepted keys, with the time), a ledger re-anchored
    without an owner PIN, an item whose signed decisions went back (rollback, held)."""
    from smm_core import owner
    from smm_core.messages import M
    acc = Path(acc)
    t = _now(now)
    w = watch_load(acc)
    if w.get("tampered"):
        w = {"changes": [{"at": t.isoformat(timespec="seconds"), "old": "watch file changed outside the owner side",
                          "new": owner.combined_fp(acc.name) or "none"}]}
    cfp = owner.combined_fp(acc.name) or ("rejected" if owner.keys(acc.name) else "")
    if cfp != w.get("cfp", "") and os.environ.get("SMM_AGENT_RUN") != "1":
        if w.get("cfp") or cfp:
            w.setdefault("changes", []).append({"at": t.isoformat(timespec="seconds"), "old": w.get("cfp", "") or "none",
                                                "new": cfp or "none"})
        w["cfp"] = cfp
        if acc.is_dir():
            watch_save(acc, w)
    cut = t - timedelta(days=LOUD_DAYS)
    out = []
    for c in w.get("changes") or []:
        at = _t(c.get("at", ""))
        if at and at > cut:
            out.append(M("runner.owner_key_changed", p0=c.get("old", ""), p1=c.get("new", ""), p2=show_time(c["at"])))
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and ledger_path(d).exists()) if acc.is_dir() else []:
        for n in notices(ig):                              # round 6: notices kept in the ledger's own chain
            out.append(M("runner.ledger_notice", p0=n.get("why", ""), p1=show_time(n.get("at", ""))))
    for c in w.get("events") or []:
        at = _t(c.get("at", ""))
        if at and at > cut:
            out.append(M("runner.ledger_rollback", p0=c.get("what", ""), p1="(" + show_time(c["at"]) + ")", p2=acc.name))
    for c in w.get("reanchors") or []:
        at = _t(c.get("at", ""))
        if at and at > cut:
            out.append(M("runner.reanchored_no_pin", p0=show_time(c["at"]), p1=c.get("by", ""), p2=acc.name))
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and (d / "board").is_dir()) if acc.is_dir() else []:
        h = hwm_load(ig)
        if h.get("tampered_at") or h.get("tampered"):
            out.append(M("runner.ledger_rollback", p0=ig.name, p1="high-water mark", p2=acc.name))
        for sha in h.get("rollback") or []:
            out.append(M("runner.ledger_rollback", p0=ig.name, p1=sha[:12], p2=acc.name))
    return out


def todo_top(acc: Path, now: datetime | None = None) -> list[str]:
    """The first lines of every To do (runner and CUE report, round 3 C3-7): every blocked ledger ("STOP"), then the
    owner PIN: not set yet, grants waiting for his PIN, a reset of the last 14 days."""
    from smm_core import owner
    from smm_core.messages import M
    acc = Path(acc)
    out = [M("runner.ledger_blocked", p0=why) for why in ledger_problems(acc)] + owner_watch(acc, now)
    name = acc.name
    if not owner.is_on(name):
        return out + [M("runner.owner_pin_unset", p0=name)]
    out.append(M("runner.owner_keys", p0=owner.key_line(name)))   # C4-3d / round 9: the same line everywhere
    req = requests(acc, now)
    if req:
        out.append(M("runner.owner_sign_wait", p0=len(req), p1=name))
    for k in owner.recent_resets(name):
        out.append(M("runner.owner_pin_reset", p0=str(k.get("at", ""))[:16].replace("T", " "), p1=k.get("fp", "")))
    return out


def freshness(acc: Path) -> str:
    """Round 6: a short fingerprint of every ledger's chain tip (row number + mac) and of its sealed high-water mark, for
    the daily update and the pack list: the owner can see if they ever jump backwards (files put back)."""
    out = []
    acc = Path(acc)
    for ig in sorted(d for d in acc.iterdir() if d.is_dir() and ledger_path(d).exists()) if acc.is_dir() else []:
        led = ledger(ig)
        tip = led.chained[-1] if led.chained else {}
        try:
            seal = hashlib.sha256(_hwm_path(ig).read_bytes()).hexdigest()[:8]
        except OSError:
            seal = "none"
        out.append(f"{ig.name} row {tip.get('seq', '0')} tip {str(tip.get('mac', ''))[:8] or '-'} seal {seal}")
    return "; ".join(out)
