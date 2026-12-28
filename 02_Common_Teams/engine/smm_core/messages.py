"""One message catalogue for every owner-facing line (D-27): 02_Common_Teams/messages/catalogue.json.

    {"<module>.<id>": {"en": "Plain English {p0}", "hinglish": "Simple Hinglish {p0}", ...}}

The language is the account profile's `owner_language` (onboarding asks it; default "en"). A missing translation
falls back to English. M(key, **values) formats now; L(key) is for module-level tables (NEEDS, error kinds): it is
formatted when it is used, so it follows the account that is active then. Add a language = add its column."""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parents[2] / "messages" / "catalogue.json"
LANGS = ("en", "hinglish")


@lru_cache(maxsize=4)
def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def catalogue() -> dict:
    return _load(str(os.environ.get("SMM_MESSAGES") or CATALOGUE))


def lang() -> str:
    from smm_core import profile
    v = str(profile.current().get("owner_language") or "en").strip().lower()
    return v if v else "en"


def M(key: str, **values) -> str:
    entry = catalogue().get(key) or {}
    tpl = entry.get(lang()) or entry.get("en") or entry.get("hinglish") or key
    try:
        return tpl.format(**values)
    except (KeyError, IndexError, ValueError):
        return tpl


class L(str):
    """A catalogue line looked up when used (str methods and formatting work on the active language's text)."""

    def __new__(cls, key: str):
        o = super().__new__(cls, key)
        o.key = key
        return o

    def __str__(self):
        return M(self.key)

    def __format__(self, spec):
        return format(M(self.key), spec)

    def replace(self, *a):
        return M(self.key).replace(*a)

    def __add__(self, other):
        return M(self.key) + other

    def __radd__(self, other):
        return other + M(self.key)

    def __len__(self):
        return len(M(self.key))

    def __bool__(self):
        return bool(M(self.key))

    def __getitem__(self, i):
        return M(self.key)[i]

    def __contains__(self, x):
        return x in M(self.key)
