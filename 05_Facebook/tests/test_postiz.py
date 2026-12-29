"""The Postiz Facebook sender (D-20, FD-02): settings post_type/title/url/text_format_preset_id/made_with_ai, the caption
as the post text; through the real tools/postiz_publish.py against a fake Postiz."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import make_account
from fake_postiz import FakePostiz
from fbtest import NOW, approve_all, pack_post
from fb import postiz_settings

TEAM = Path(__file__).resolve().parents[1]


def test_with_platform_adds_facebook():
    import postiz_publish
    assert postiz_publish.with_platform(["--account", "a", "send", "--file", "x"]) == ["--account", "a", "send", "--platform", "facebook", "--file", "x"]
    assert postiz_publish.with_platform(["--account", "a", "health"]) == ["--account", "a", "health"]


def test_settings_shape_matches_the_postiz_facebook_dto():
    s, img = postiz_settings.settings({"platform_fields": {"kind": "video", "title": "T" * 130, "post_type": "post", "made_with_ai": True}},
                                      [{"id": "v", "path": "pv"}])
    assert s == {"__type": "facebook", "post_type": "post", "made_with_ai": True, "title": "T" * 100} and img == [{"id": "v", "path": "pv"}]
    t, _ = postiz_settings.settings({"platform_fields": {"kind": "text", "link": "https://x.test/e", "background": "106018623298955"}}, [])
    assert t["url"] == "https://x.test/e" and t["text_format_preset_id"] == "106018623298955" and "title" not in t
    st, _ = postiz_settings.settings({"platform_fields": {"kind": "story", "post_type": "story"}}, [{"id": "s", "path": "ps"}])
    assert st["post_type"] == "story" and postiz_settings.caption({"platform_fields": {"kind": "story", "description": "x"}}) == ""
    allowed = {"__type", "url", "post_type", "text_format_preset_id", "title", "made_with_ai"}
    for x in (s, t, st):
        assert set(x) <= allowed


@pytest.fixture
def pz():
    f = FakePostiz()
    yield f
    f.close()


def run(a, *args, env_extra=None):
    env = dict(os.environ, SMM_ROOT=str(a.root), PYTHONIOENCODING="utf-8", **(env_extra or {}))
    env.pop("SMM_AGENT_RUN", None)
    return subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", a.name, "--now", NOW, *args],
                          capture_output=True, text=True, cwd=a.root, env=env, timeout=120)


@pytest.mark.parametrize("kind", ["reel", "video", "text", "story", "photo"])
def test_real_send_to_fake_postiz(tmp_path, pz, kind):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a, kind)
    approve_all(a)
    rel = post.relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(r.stdout.strip().splitlines()[-1])["status"] == "queued"
    p = next(iter(pz.posts.values()))
    s = p["settings"]
    assert s["__type"] == "facebook" and s["post_type"] == ("story" if kind == "story" else "post") and s["made_with_ai"] is False
    assert ("title" in s) == (kind == "video")
    if kind == "text":
        assert len(p["image"]) == 0 and s.get("url") == "" and len(pz.uploads) == 0
        assert p["content"].startswith("Customer onboarding tip")
    elif kind == "story":
        assert p["content"] == "" and len(pz.uploads) == 1
    else:
        assert len(p["image"]) == 1 and ("#AlexRivera" in p["content"] or kind == "photo") and "#CustomerOnboarding" in p["content"]
    from smm_core import fileio, publisher
    local = fileio.parse_time(p["publishDate"]).astimezone(publisher.TZ).strftime("%H:%M")
    assert local in publisher.slot_table(a.ig, "facebook") and publisher.slot_table(a.ig, "facebook")[0] == "09:15"
    again = run(a, "send", "--file", rel)
    assert json.loads(again.stdout.strip().splitlines()[-1])["status"] == "already" and len(pz.posts) == 1


def test_unapproved_or_agent_is_refused(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    rel = pack_post(a).relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 2 and "not approved" in r.stdout
    r2 = run(a, "send", "--file", rel, env_extra={"SMM_AGENT_RUN": "1"})
    assert r2.returncode == 2 and "REFUSED" in r2.stdout
    assert not pz.posts


def test_dry_run_prints_the_facebook_payload(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "video")
    approve_all(a)
    r = run(a, "send", "--file", post.relative_to(a.root).as_posix(), "--dry-run")
    assert r.returncode == 0, r.stdout + r.stderr
    assert '"__type": "facebook"' in r.stdout and '"title": "Why a third' in r.stdout
