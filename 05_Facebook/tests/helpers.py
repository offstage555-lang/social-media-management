"""Fixture texts from examples/ (the same files the dry run uses), filled for the active profile."""
from pathlib import Path

from smm_core import profile

EX = Path(__file__).resolve().parents[1] / "examples"


def fill(text: str, **extra) -> str:
    prof = profile.current()
    full = (profile.host_full_names(prof) or [prof.get("brand_name") or "the host"])[0]
    vals = {"DATE": "2026-12-29", "WEEK": "2026-W53", "N": "1", "GUEST": "Jane Doe", "ROLE": "COO", "COMPANY": "Acme",
            "HOST_FULL": full, "HOST_KW_TAGS": ", ".join(profile.host_keywords(prof)), "HOST_HASHTAGS": " ".join(profile.host_tags(prof)),
            "EPISODE": "ep1", "MEDIA": "ep1_reel1.mp4", "COVER": "none", "DRAFT": "none", "COMMENT_ID": "c1", "MESSAGE_ID": "m1",
            "SENDER_ID": "u1", "RECEIVED": "2026-12-29T09:00:00+00:00", "JOB": "review"}
    vals.update(extra)
    for k, v in vals.items():
        text = text.replace("{" + k + "}", v)
    return text


def example(rel: str, **extra) -> str:
    return fill((EX / rel).read_text(encoding="utf-8"), **extra)


def activate_test_profile(tmp_path, prof=None):
    import json
    from conftest import PROFILE
    d = tmp_path / "accounts" / "t"
    d.mkdir(parents=True, exist_ok=True)
    (d / "config.json").write_text(json.dumps(prof or PROFILE))
    profile.activate(d)
    return d
