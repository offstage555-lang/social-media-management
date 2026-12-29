"""Shared file helpers: one .env parser, atomic writes, durable CSV appends, tolerant readers, one time parser.

Every module that writes a ledger, a log, state or a secret file uses these, so a crash or a full disk never leaves a
half-written file (write to a temp file in the same folder, fsync, os.replace) and every reader tolerates a torn last row.
Standard library only; works the same on macOS, Linux and Windows.
"""
from __future__ import annotations

import csv
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from smm_core.profile import TZ  # noqa: E402  (the active account's timezone, D-27)
ACCOUNT_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


class BadName(ValueError):
    pass


def check_account(name: str) -> str:
    """Account names: letters, digits, _ and - (1-40). Never a path (no '..', '/', '\\')."""
    if not isinstance(name, str) or not ACCOUNT_RE.match(name):
        raise BadName(f"account name {name!r}: letters, digits, _ and - only (1-40)")
    return name


def inside(path: Path, root: Path) -> bool:
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


# ---------- .env ----------

def parse_env(text: str) -> dict:
    """KEY=VALUE lines. Ignores blank and '#' lines (also indented), an optional 'export ', spaces around '=' and one
    pair of matching quotes around the value. The same rules for every tool."""
    out = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        if s.startswith("export "):
            s = s[7:].lstrip()
        k, v = s.split("=", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
            v = v[1:-1]
        if k:
            out[k] = v
    return out


def read_env(path: Path) -> dict:
    p = Path(path)
    try:
        return parse_env(p.read_text(encoding="utf-8", errors="ignore")) if p.is_file() else {}
    except OSError:
        return {}


def set_env_key(path: Path, key: str, value: str) -> None:
    """Set (or add) one KEY=VALUE in a .env file atomically, mode 0600 from the start. Other lines are kept as they are."""
    if not re.match(r"^[A-Z][A-Z0-9_]{0,63}$", key):
        raise BadName(f"bad key {key!r}")
    if "\n" in value or "\r" in value:
        raise ValueError("value must be one line")
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    done, out = False, []
    for line in lines:
        s = line.strip()
        if s.startswith("export "):
            s = s[7:].lstrip()
        if not s.startswith("#") and "=" in s and s.split("=", 1)[0].strip() == key:
            if not done:
                out.append(f"{key}={value}")
                done = True
            continue
        out.append(line)
    if not done:
        out.append(f"{key}={value}")
    atomic_write_text(p, "\n".join(out) + "\n", mode=0o600)


# ---------- atomic writes ----------

def _fsync_dir(d: Path) -> None:
    if os.name == "nt":
        return
    try:
        fd = os.open(str(d), os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def atomic_write_bytes(path: Path, data: bytes, mode: int | None = None) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{p.name}.", suffix=".tmp", dir=str(p.parent))
    try:
        if mode is not None:
            try:
                os.chmod(tmp, mode)             # before any byte is written: a secret is never readable by others
            except OSError:
                pass
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
        _fsync_dir(p.parent)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def atomic_write_text(path: Path, text: str, mode: int | None = None) -> None:
    atomic_write_bytes(path, text.encode("utf-8"), mode)


def atomic_write_json(path: Path, data, indent: int | None = 1) -> None:
    atomic_write_text(path, json.dumps(data, indent=indent, ensure_ascii=False))


def load_json(path: Path, default=None):
    """The file's JSON, or `default` (a fresh copy for dict/list) when it is missing or unreadable."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return type(default)() if isinstance(default, (dict, list)) else default


# ---------- CSV ----------

def read_rows(path: Path, need: str | None = None) -> list[dict]:
    """All rows; a torn last row (fewer fields than the header, e.g. after a power cut) is dropped. need: a column that
    must be non-empty."""
    p = Path(path)
    if not p.is_file():
        return []
    try:
        with p.open(newline="", encoding="utf-8", errors="replace") as f:
            rd = csv.DictReader(f)
            n = len(rd.fieldnames or [])
            out = []
            for r in rd:
                if None in r.values() and len([v for v in r.values() if v is not None]) < n:
                    continue
                if need and not r.get(need):
                    continue
                out.append(r)
            return out
    except (OSError, csv.Error):
        return []


def write_rows(path: Path, fields: list[str], rows: list[dict]) -> None:
    import io as _io  # stdlib
    buf = _io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    atomic_write_text(path, buf.getvalue())


def append_row(path: Path, fields: list[str], row: dict) -> None:
    """Append one row and fsync. A file with an older header is migrated once, atomically (never rewritten in place)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size:
        with p.open(newline="", encoding="utf-8", errors="replace") as f:
            head = next(csv.reader(f), [])
        if head != fields:
            write_rows(p, fields, read_rows(p))
    new = not p.exists() or p.stat().st_size == 0
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in fields})
        f.flush()
        os.fsync(f.fileno())


# ---------- time ----------

def parse_time(value, default_tz=TZ) -> datetime | None:
    """ISO time with or without offset ('Z' accepted on every Python version); naive means account time. None when unreadable."""
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=default_tz)
    v = str(value or "").strip()
    if not v:
        return None
    v, default_tz = strip_zone_label(v, default_tz)
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    v = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", v)
    try:
        d = datetime.fromisoformat(v)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=default_tz)


def strip_zone_label(v: str, default_tz):
    """A trailing zone label: UTC/GMT/Z = UTC; the account's own label (IST, CET, -03) = account time; anything else is
    kept, so the time stays unreadable rather than silently wrong."""
    from datetime import timezone as _tz
    m = re.search(r"\s+([A-Z]{1,5}|[+-]\d{2,4})$", v)
    if not m:
        return v, default_tz
    lab = m.group(1)
    if lab in ("UTC", "GMT", "Z"):
        return v[:m.start()], _tz.utc
    if lab == TZ.tzname(datetime.now(TZ).replace(tzinfo=None)) or lab == TZ.tzname(datetime.now(TZ).replace(tzinfo=None, month=1)) \
            or lab == TZ.tzname(datetime.now(TZ).replace(tzinfo=None, month=7)):
        return v[:m.start()], default_tz
    return v, default_tz


def utcnow() -> datetime:
    """Now in UTC: the runner's clock. `smm.runner tick --now T` sets SMM_NOW, so the Python jobs it starts (collectors,
    analytics, community) see the same time as the runner (catch-up after sleep, tests, the E2E of 28 Dec 2026)."""
    v = os.environ.get("SMM_NOW")
    if v:
        try:
            t = datetime.fromisoformat(v)
            return (t if t.tzinfo else t.replace(tzinfo=TZ)).astimezone(timezone.utc)
        except ValueError:
            pass
    return datetime.now(timezone.utc)


def ist_stamp(t: datetime | None = None) -> str:
    """One time format for logs a person reads: account time with offset, minute precision."""
    return (t or datetime.now(TZ)).astimezone(TZ).isoformat(timespec="minutes")


# ---------- config.json inboxes (M4) ----------

INBOX_KEYS = ("video_inbox", "edited_inbox", "photo_inbox")
_CACHE_TAIL = re.compile(r"/accounts/[^/]+/(cache/drive/.+)$")


def resolve_inbox(ig: Path, value: str) -> str:
    """An inbox path from config.json as a usable absolute path. A relative path (drive-fetch writes `cache/drive/<key>`)
    is relative to accounts/<a>/; an absolute drive-fetch cache path from another checkout (a cloud session's old
    folder) is moved under this checkout. Anything else (a Drive for Desktop folder) is returned as it is."""
    if not value:
        return value
    acc_dir = Path(ig).parent
    p = Path(value)
    if not p.is_absolute():
        return str(acc_dir / p)
    m = _CACHE_TAIL.search(p.as_posix())
    if m and not p.exists():
        return str(acc_dir / m.group(1))
    return value


def load_config(ig: Path) -> dict:
    """accounts/<a>/<platform>/config.json with the inbox paths resolved for this checkout (M4)."""
    d = load_json(Path(ig) / "config.json", {})
    if not isinstance(d, dict):
        return {}
    for k in INBOX_KEYS:
        if isinstance(d.get(k), str) and d[k]:
            d[k] = resolve_inbox(Path(ig), d[k])
    return d
