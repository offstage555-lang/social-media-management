"""Niche packs (D-27): niche-specific rules live in 02_Common_Teams/niche_packs/<id>/ (pack.json + RULES.md), never
in code. The account profile's `niche_pack` picks one; `default` adds no rule. Checkers call pack() / active()."""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path

PACKS = Path(__file__).resolve().parents[2] / "niche_packs"


def packs_dir() -> Path:
    return Path(os.environ.get("SMM_NICHE_PACKS") or PACKS)


def available() -> list[str]:
    return sorted(d.name for d in packs_dir().iterdir() if (d / "pack.json").is_file())


def _merge(base: dict, extra: dict) -> dict:
    out = dict(base)
    for k, v in extra.items():
        out[k] = {**base[k], **v} if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


@lru_cache(maxsize=32)
def _load(pid: str, folder: str) -> dict:
    base = json.loads((Path(folder) / "default" / "pack.json").read_text(encoding="utf-8"))
    if pid in ("", "default", "none"):
        return base
    p = Path(folder) / pid / "pack.json"
    if not p.is_file():
        return dict(base, missing=pid)
    return _merge(base, json.loads(p.read_text(encoding="utf-8")))


def pack(pid: str | None) -> dict:
    """The pack (merged over default). Unknown id = default, with 'missing' set."""
    pid = (pid or "default").strip().lower()
    if not re.fullmatch(r"[a-z0-9_-]{1,40}", pid):
        pid = "default"
    return _load(pid, str(packs_dir()))


def active_id() -> str | None:
    """The active account's pack id, None when it is the default (no niche rules)."""
    from smm_core import profile
    pid = str(profile.current().get("niche_pack") or "default").lower()
    return None if pid in ("", "default", "none") else pid


def detect(text: str) -> str | None:
    """Old accounts without a profile niche_pack: the first pack whose 'detect' words appear in PROFILE.md text."""
    low = (text or "").lower()
    for pid in available():
        words = pack(pid).get("detect") or []
        if words and re.search("|".join(re.escape(w) for w in words), low):
            return pid
    return None


def blocked_phrases(pid: str | None) -> list[str]:
    return list(pack(pid).get("blocked_phrases") or []) if pid else []


def blocked_tags(pid: str | None):
    rx = pack(pid).get("blocked_hashtag_regex") if pid else ""
    return re.compile(rx, re.I) if rx else None


def tag_allow(pid: str | None) -> set:
    return {t.lower() for t in (pack(pid).get("tag_allow") or [])} if pid else set()


def phrase_problems(text: str, pid: str | None, label: str = "C7") -> list[str]:
    """Blocked phrases as whole words, case-insensitive (the pack's rule 1)."""
    low = (text or "").lower()
    return [f"blocked phrase ({label}): '{w}'" for w in blocked_phrases(pid) if re.search(r"\b" + re.escape(w) + r"\b", low)]


def acronyms(pid: str | None) -> set:
    """The niche's own acronyms (pack.json "acronyms", e.g. KYC, GGR): not flagged as ALL CAPS shouting (D-27, D-37)."""
    return {str(x).upper() for x in (pack(pid).get("acronyms") or [])}
