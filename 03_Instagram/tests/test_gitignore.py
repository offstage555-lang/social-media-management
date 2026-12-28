"""Public repo: secrets and account data must never be trackable (constitution C3, C8)."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MUST_IGNORE = [
    ".env",
    "accounts/offstage/.env",
    "accounts/offstage/PROFILE.md",
    "accounts/offstage/data/posts.csv",
    "credentials.json",
    "secrets/token.txt",
    "server.key",
]
MUST_TRACK = [
    "accounts/_template/PROFILE.md",
    "accounts/_template/.env.example",
    "src/smm/community.py",
    "../02_Common_Teams/engine/smm_core/checker.py",
]


def ignored(path: str) -> bool:
    r = subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT)
    return r.returncode == 0


def test_secrets_ignored():
    for p in MUST_IGNORE:
        assert ignored(p), p


def test_template_tracked():
    for p in MUST_TRACK:
        assert not ignored(p), p
