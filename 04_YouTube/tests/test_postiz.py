"""The Postiz YouTube sender (D-20): settings title/type/selfDeclaredMadeForKids/thumbnail/tags, the thumbnail upload,
the description as the post text; through the real tools/postiz_publish.py against a fake Postiz."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import make_account
from fake_postiz import FakePostiz
from test_uploads import approve_all, pack_post
from yt import postiz_settings

TEAM = Path(__file__).resolve().parents[1]
NOW = "2026-12-29T10:00:00+00:00"


def test_with_platform_adds_youtube():
    import postiz_publish
    assert postiz_publish.with_platform(["--account", "a", "send", "--file", "x"]) == ["--account", "a", "send", "--platform", "youtube", "--file", "x"]
    assert postiz_publish.with_platform(["--account", "a", "health"]) == ["--account", "a", "health"]
    assert postiz_publish.with_platform(["--account", "a", "cancel", "--platform", "youtube"]).count("--platform") == 1


def test_settings_shape_matches_postiz_dto():
    prep = {"platform_fields": {"title": "T" * 120, "privacy": "unlisted", "tags": ["a b"] * 200, "thumbnail": "t.png", "description": "D"}}
    s, images = postiz_settings.settings(prep, [{"id": "v", "path": "pv"}, {"id": "t", "path": "pt"}])
    assert s["__type"] == "youtube" and len(s["title"]) == 100 and s["type"] == "unlisted" and s["selfDeclaredMadeForKids"] == "no"
    assert s["thumbnail"] == {"id": "t", "path": "pt"} and images == [{"id": "v", "path": "pv"}]
    assert sum(len(t["label"]) + 2 for t in s["tags"]) <= 500
    assert postiz_settings.caption(prep) == "D"


@pytest.fixture
def pz():
    f = FakePostiz()
    yield f
    f.close()


def run(a, *args):
    env = dict(os.environ, SMM_ROOT=str(a.root), PYTHONIOENCODING="utf-8")
    env.pop("SMM_AGENT_RUN", None)
    return subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", a.name, "--now", NOW, *args],
                          capture_output=True, text=True, cwd=a.root, env=env, timeout=120)


def test_real_send_to_fake_postiz(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a)
    approve_all(a)
    rel = post.relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 0, r.stdout + r.stderr
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["status"] == "queued"
    p = next(iter(pz.posts.values()))
    s = p["settings"]
    assert s["__type"] == "youtube" and s["title"] == "Why a third of new customers leave in week one" and s["type"] == "public"
    assert s["selfDeclaredMadeForKids"] == "no" and {"Alex Rivera", "Alex"} <= {t["label"] for t in s["tags"]}
    assert s["thumbnail"]["id"] == "m2" and len(p["image"]) == 1 and len(pz.uploads) == 2
    assert p["content"].startswith("Why do a third") and "00:00 Why customers leave" in p["content"]
    assert p["publishDate"].startswith("2026-12-29T18:30")
    again = run(a, "send", "--file", rel)                       # never twice
    assert json.loads(again.stdout.strip().splitlines()[-1])["status"] == "already" and len(pz.posts) == 1


def test_unapproved_or_agent_is_refused(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a)
    rel = post.relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 2 and "not approved" in r.stdout
    env = dict(os.environ, SMM_ROOT=str(a.root), SMM_AGENT_RUN="1")
    r2 = subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", a.name, "send", "--file", rel],
                        capture_output=True, text=True, cwd=a.root, env=env)
    assert r2.returncode == 2 and "REFUSED" in r2.stdout
    assert not pz.posts


def test_dry_run_prints_youtube_payload(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a)
    approve_all(a)
    r = run(a, "send", "--file", post.relative_to(a.root).as_posix(), "--dry-run")
    assert r.returncode == 0, r.stdout + r.stderr
    assert '"__type": "youtube"' in r.stdout and '"selfDeclaredMadeForKids": "no"' in r.stdout
