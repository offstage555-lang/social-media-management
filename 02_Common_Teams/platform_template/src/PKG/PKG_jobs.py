"""PLATFORM_NAME job handlers for the engine runner (platform.json hook "jobs": "PKG.PKG_jobs", D-27).

Every name the engine looks up is here (a missing one falls back to smm_core.null_hooks.jobs): the platform's NEEDS
checks, secret names, owner to-dos and owner questions for CUE's report, extra prompt text, and the dry-run fixtures the
runner writes in --fake mode (real-format files that pass this team's checkers; 04_YouTube/src/yt/yt_jobs.py is the
reference). Nothing about one user is in here: account facts come from the ACTIVE profile.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from smm_core.messages import L  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json)

PLATFORM_LABEL = "PLATFORM_NAME"
SECRET_KEYS: list[str] = []                 # .env keys that are secrets (never printed; dry runs refuse real values)
ENV_PREFIXES: list[str] = []
TOKEN_MESSAGE = "platform token expired or the refresh failed"
PROFILE_FROM_CONFIG: dict[str, str] = {}    # PROFILE.md "(R)" label -> config.json key that answers it (never asked twice)
COMPETITORS_KEY = "competitors.PLATFORM_ID"
NEEDS: dict = {}                            # "NAME": (lambda acc, state, now: bool, owner-facing NEED text or "")
FAKE_PLAN = "# Weekly Plan — PX-19 — {week}\n(dry run, {date})\n"


def owner_todo(acc) -> list[str]:
    """Owner steps only the platform's own app can do, for CUE's report (To do)."""
    return []


def owner_questions(acc, now: datetime | None = None) -> list[dict]:
    """Open questions for the owner [{"id", "text", "about", "choices"?}] (CUE: smm.cue questions); ids stay the same when
    re-asked. A DECISION (a permission, a yes, posted/resend/drop) must give "choices": the engine then accepts only one
    of those exact words (V3: never parse free text for a decision). A question asking for facts has no choices."""
    return []


def answer_question(acc, qid: str, text: str = "", by: str = "owner-chat", now: datetime | None = None) -> str:
    """Record the owner's answer (or clear the question). Raise KeyError for an id this team does not know."""
    raise KeyError(qid)


def prompt_extra(job: dict, acc) -> str:
    """Extra prompt text for one job (e.g. the owner's answers it must use), or ""."""
    return ""


def fake_pack_post(n: int, week: str = "") -> str:
    return f"# Post {n} {week}\n"


def fake_output(job: dict, acc, out: Path, now: datetime) -> str:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"# DRY RUN — {job['id']} — {now.date().isoformat()}\nNo model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def fake_py(job: dict, acc, now: datetime) -> str:
    return "dry run (no API call)"
