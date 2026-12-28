"""Media hash and spec cache: a 300 MB reel is read once, not on every tick (review: core #14, tools #17).

    board/media_cache.json   {"<resolved path>": {"size", "mtime_ns", "sha256", "spec": [fails, warns] | null}}

A file is hashed again only when its size or mtime changes (Drive for Desktop "stream" files are then downloaded only
once). The spec result (ffprobe and loudness) is stored per sha256, so an unchanged file is never decoded twice.
Bounded to the newest MAX entries; written atomically by Python only (the runner protects board/).
"""
from __future__ import annotations

import hashlib
import time
from pathlib import Path

from smm_core import fileio, journal

MAX = 5000
_MEM: dict[str, dict] = {}


def _file(ig: Path) -> Path:
    return Path(ig) / "board" / "media_cache.json"


def _load(ig: Path) -> dict:
    k = str(_file(ig))
    if k not in _MEM:
        d = fileio.load_json(_file(ig), {})
        _MEM[k] = d if isinstance(d, dict) else {}
    return _MEM[k]


def _save(ig: Path) -> None:
    d = _load(ig)
    if len(d) > MAX:
        for k in sorted(d, key=lambda k: d[k].get("used", 0))[: len(d) - MAX]:
            del d[k]
    try:
        fileio.atomic_write_json(_file(ig), d, indent=None)
        journal.note(Path(ig).parent, _file(ig))
    except OSError:
        pass


def _hash(f: Path) -> str:
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry(ig: Path, f: Path) -> dict:
    d = _load(ig)
    p = Path(f)
    st = p.stat()
    k = str(p.resolve())
    e = d.get(k)
    if not e or e.get("size") != st.st_size or e.get("mtime_ns") != st.st_mtime_ns:
        e = {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": _hash(p), "spec": None}
        d[k] = e
        e["used"] = time.time()
        _save(ig)
    else:
        e["used"] = time.time()
    return e


def sha(ig: Path, f: Path) -> str:
    return entry(ig, f)["sha256"]


def spec(ig: Path, f: Path, role: str, strict: bool, run) -> tuple[list[str], list[str]]:
    """Cached media_spec result for one file and role; run() computes it when the file changed."""
    e = entry(ig, f)
    key = f"{role}:{int(strict)}"
    cached = (e.get("specs") or {}).get(key)
    if cached is not None:
        return list(cached[0]), list(cached[1])
    fails, warns = run()
    if not any("spec not checked" in x for x in fails + warns):     # a missing ffprobe is not cached
        e.setdefault("specs", {})[key] = [fails, warns]
        _save(ig)
    return fails, warns
