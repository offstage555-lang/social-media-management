"""The account profile (D-27): every account-specific fact the code needs, in one place, asked once at setup.

    accounts/<a>/config.json    machine-readable profile (this module reads it; schema: 02_Common_Teams/onboarding/
                                profile.schema.json; written by `python3 -m smm.onboard`, never by hand-typed secrets)
    accounts/<a>/PROFILE.md     the human form (brand, audience, voice, competitors) the agents read

Nothing about one user lives in code: brand, host names and their name keywords/hashtags (D-25 = "the host names from
the profile"), niche pack, audience regions and language, timezone, posting window, platform handles, episode link
destination, which LinkedIn profile leads, who grants guest tag/collab permission, approval mode, competitors.

Timezone (replaces D-13's one fixed zone): profile "timezone" -> env SMM_TZ -> the machine's own zone -> UTC.
`TZ` is one tzinfo object that always means the ACTIVE account's zone (activate() sets it; Account() in the runner
calls it), so `datetime.now(TZ)` works everywhere without passing the account around.

Test/dev hook: SMM_PROFILE_DEFAULTS=<a config.json> is used under every account's own config.json (the old tests run
as the example account in examples/accounts/ this way; the generic E2E runs without it).
"""
from __future__ import annotations

import copy
import json
import os
from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Generic defaults: nothing here names a user, a brand, a niche, a country or a language other than the neutral default.
DEFAULTS: dict = {
    "schema": 1,
    "brand_name": "",
    "hosts": [],                       # [{"name": "...", "keywords": ["Full Name", "Short"], "hashtags": ["#FullName"]}]
    "host_on_screen_default": True,    # a post with no Talent/Host header is the host's (a solo-host show); false = ask per post
    "niche": "",                       # free text, e.g. "B2B podcast about payments"
    "niche_pack": "default",           # 02_Common_Teams/niche_packs/<id>/
    "audience_regions": [],
    "language": "English",
    "owner_language": "en",            # the language CUE, reports and install talk to the owner in (messages catalogue: en, hinglish)
    "other_languages": [],
    "timezone": "",                    # IANA name; empty = SMM_TZ or the machine's zone
    "posting_window": "10:00-23:00",
    "posts_per_day": 16,
    "approval_mode": "pack",           # pack (a day's/week's pack in one yes, D-23) | item
    "sleep_guard": {"keep_awake": True,      # D-31: keep the PC awake through the posting window (caffeinate / systemd-inhibit /
                    "hold_handoff": True,    # SetThreadExecutionState); hand a post to Postiz only while the PC is kept awake
                    "pre_sleep_hold": True}, # through its slot; before sleep, take future posts back out of Postiz
    "episode_link": {"destination": "", "url": ""},       # youtube | website | spotify | other
    "guest_permission_by": "",         # who confirms a guest said yes to a tag/collab (D-10)
    "leads_to": "",
    "goal_90d": "",                    # one number for 90 days (PROFILE.md "90-day goal"; asked once by onboarding)
    "platforms": {
        "instagram": {"enabled": True, "handle": "", "account_type": ""},
        "youtube": {"enabled": False, "channel_name": "", "handle": "", "channel_id": "", "sender": "postiz",   # D-29: api only with his yes
                    "long_slot": "", "default_privacy": "public", "playlists": {}, "category_id": 22},
        "facebook": {"enabled": False, "page_name": "", "page_id": "", "sender": "postiz",    # FD-07: api only with his yes
                     "regions": [], "ramp": "on", "ramp_start": "", "links_per_month": 2, "messenger": "on"},   # FD-01, FD-04, FD-05
        "linkedin": {"enabled": False, "lead_profile": "", "company_page": ""},
        "x": {"enabled": False, "handle": ""},
        "others": {"enabled": False, "list": []},
    },
    "competitors": {},                 # {"instagram": ["@a", "@b"], "youtube": [...]}
}


def _merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _read(p: Path) -> dict:
    try:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def config_path(acc_dir: Path) -> Path:
    return Path(acc_dir) / "config.json"


def load(acc_dir: Path | None) -> dict:
    """DEFAULTS <- SMM_PROFILE_DEFAULTS (test/dev) <- accounts/<a>/config.json."""
    prof = copy.deepcopy(DEFAULTS)
    dev = os.environ.get("SMM_PROFILE_DEFAULTS")
    if dev:
        prof = _merge(prof, _read(Path(dev)))
    if acc_dir:
        prof = _merge(prof, _read(config_path(acc_dir)))
    return prof


def save(acc_dir: Path, values: dict) -> Path:
    """Merge values into accounts/<a>/config.json (atomic). Only profile facts: secrets go to .env (set_secret.py)."""
    from smm_core import fileio
    p = config_path(acc_dir)
    fileio.atomic_write_json(p, _merge(_read(p), values))
    return p


def get(prof: dict, dotted: str, default=None):
    cur = prof
    for k in dotted.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


def set_path(d: dict, dotted: str, value) -> dict:
    cur = d
    keys = dotted.split(".")
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    cur[keys[-1]] = value
    return d


# ---------- hosts (D-25, generalised) ----------

def hosts(prof: dict) -> list[dict]:
    out = []
    for h in prof.get("hosts") or []:
        if isinstance(h, str):
            h = {"name": h}
        if isinstance(h, dict) and str(h.get("name", "")).strip():
            name = h["name"].strip()
            kws = [k.strip() for k in (h.get("keywords") or [name]) if str(k).strip()]
            tags = [t.strip() if t.strip().startswith("#") else "#" + t.strip() for t in (h.get("hashtags") or [])]
            if not tags:
                tags = ["#" + "".join(name.split())]
            out.append({"name": name, "keywords": kws, "hashtags": tags})
    return out


def host_keywords(prof: dict) -> list[str]:
    return [k for h in hosts(prof) for k in h["keywords"]]


def host_full_names(prof: dict) -> list[str]:
    """The keywords a caption must carry (multi-word names; a host with one-word names: all of them)."""
    out = []
    for h in hosts(prof):
        full = [k for k in h["keywords"] if " " in k] or h["keywords"]
        out += full
    return out


def host_tags(prof: dict) -> list[str]:
    return [t for h in hosts(prof) for t in h["hashtags"]]


# ---------- timezone (replaces D-13's one fixed zone) ----------

def machine_tz_name() -> str:
    tz = (os.environ.get("TZ") or "").lstrip(":").strip()
    if tz and _zone(tz):
        return tz
    try:
        real = os.path.realpath("/etc/localtime")
        if "zoneinfo/" in real:
            name = real.split("zoneinfo/", 1)[1]
            if _zone(name):
                return name
    except OSError:
        pass
    try:
        name = Path("/etc/timezone").read_text(encoding="utf-8").strip()
        if _zone(name):
            return name
    except OSError:
        pass
    return ""


def _zone(name: str):
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError, OSError):
        return None


def tz_name(prof: dict) -> str:
    for cand in (prof.get("timezone"), os.environ.get("SMM_TZ"), machine_tz_name(), "UTC"):
        if cand and _zone(cand):
            return cand
    return "UTC"


class _AccountTZ(tzinfo):
    """The active account's zone, as one tzinfo object (so module constants like `TZ` follow activate())."""

    def _z(self):
        return _ACTIVE["zone"] or ZoneInfo(tz_name(load(None)))

    def utcoffset(self, dt):
        return self._z().utcoffset(dt.replace(tzinfo=None) if dt is not None else None)

    def dst(self, dt):
        return self._z().dst(dt.replace(tzinfo=None) if dt is not None else None)

    def tzname(self, dt):
        return self._z().tzname(dt.replace(tzinfo=None) if dt is not None else datetime.now().replace(tzinfo=None))

    def fromutc(self, dt):
        z = self._z()
        return z.fromutc(dt.replace(tzinfo=z)).replace(tzinfo=self)

    def __repr__(self):
        return f"<account tz {self.key}>"

    @property
    def key(self) -> str:
        return getattr(self._z(), "key", "UTC")


TZ = _AccountTZ()
_ACTIVE: dict = {"dir": None, "zone": None, "profile": None}


def activate(acc_dir: Path | None) -> dict:
    """Make this account the active one for TZ and current(). Returns its profile."""
    prof = load(acc_dir)
    _ACTIVE.update(dir=Path(acc_dir) if acc_dir else None, zone=ZoneInfo(tz_name(prof)), profile=prof)
    return prof


def current() -> dict:
    if _ACTIVE["profile"] is None:
        return activate(None)
    return _ACTIVE["profile"]


def tz_label(t: datetime | None = None) -> str:
    """Short name of the active zone for people (IST, CET, -03 ...)."""
    return (t or datetime.now(TZ)).astimezone(TZ).tzname() or "UTC"


def utc_offset_minutes(t: datetime | None = None) -> int:
    off = (t or datetime.now(timezone.utc)).astimezone(TZ).utcoffset() or timedelta(0)
    return int(off.total_seconds() // 60)
