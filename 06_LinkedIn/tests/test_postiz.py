"""The Postiz LinkedIn senders (D-20, LD-01, LD-04): the post's OWN author's channel (linkedin / linkedin-page), never a
fallback; carousel_name; the first comment as the same account's thread item; polls and newsletters never reach Postiz;
through the real tools/postiz_publish.py against a fake Postiz."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import make_account
from fake_postiz import FakePostiz
from litest import NOW, approve_all, pack_post
from li import postiz_settings

TEAM = Path(__file__).resolve().parents[1]


def test_settings_and_channel_per_author():
    assert postiz_settings.channel_key({"platform_fields": {"author": "host"}}) == "linkedin"
    assert postiz_settings.channel_key({"platform_fields": {"author": "page"}}) == "linkedin-page"
    assert postiz_settings.channel_key({"platform_fields": {"author": ""}}) not in ("linkedin", "linkedin-page")
    s, img = postiz_settings.settings({"platform_fields": {"author": "page", "kind": "document", "title": "T" * 130}}, [{"id": "d", "path": "pd"}])
    assert s == {"__type": "linkedin-page", "post_as_images_carousel": False, "carousel_name": "T" * 100} and img == [{"id": "d", "path": "pd"}]
    for bad in postiz_settings.BLOCKED_SETTINGS:
        assert bad not in s
    assert postiz_settings.thread({"platform_fields": {"first_comment": "Full notes in the newsletter."}}) == ["Full notes in the newsletter."]
    assert postiz_settings.thread({"platform_fields": {}}) == []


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


@pytest.mark.parametrize("kind, channel", [("text", "li-host-ch"), ("page", "li-page-ch"), ("video", "li-host-ch"), ("document", "li-host-ch")])
def test_real_send_goes_to_the_authors_own_channel(tmp_path, pz, kind, channel):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a, kind)
    approve_all(a)
    rel = post.relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(r.stdout.strip().splitlines()[-1])["status"] == "queued"
    p = next(iter(pz.posts.values()))
    assert p["integration"]["id"] == channel
    assert p["settings"]["__type"] == ("linkedin-page" if kind == "page" else "linkedin")
    assert "#AlexRivera" in p["content"] and "## " not in p["content"]
    assert ("carousel_name" in p["settings"]) == (kind == "document")
    from smm_core import fileio, publisher
    assert fileio.parse_time(p["publishDate"]).astimezone(publisher.TZ).minute == 45
    again = run(a, "send", "--file", rel)
    assert json.loads(again.stdout.strip().splitlines()[-1])["status"] == "already" and len(pz.posts) == 1


def test_a_missing_author_channel_is_a_need_never_the_other_channel(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    (a.dir / "postiz.json").write_text(json.dumps({"channels": {"linkedin": {"id": "li-host-ch", "identifier": "linkedin"}}}))
    post = pack_post(a, "page")
    approve_all(a)
    r = run(a, "send", "--file", post.relative_to(a.root).as_posix())
    assert r.returncode == 3 and "linkedin-page" in r.stdout and not pz.posts


def test_first_comment_goes_as_the_same_accounts_thread(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a, "text")
    post.write_text(post.read_text() + "\n## First comment\nThe full conversation is in this week's newsletter.\n")
    from litest import review
    review(a)
    approve_all(a)
    assert run(a, "send", "--file", post.relative_to(a.root).as_posix()).returncode == 0
    p = next(iter(pz.posts.values()))
    assert p["thread"] == ["The full conversation is in this week's newsletter."]


@pytest.mark.parametrize("kind", ["poll", "newsletter"])
def test_polls_and_newsletters_never_reach_postiz(tmp_path, pz, kind):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a, kind)
    approve_all(a)
    r = run(a, "send", "--file", post.relative_to(a.root).as_posix())
    assert r.returncode == 2 and "routed" in r.stdout and not pz.posts


def test_unapproved_or_agent_is_refused(tmp_path, pz):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    rel = pack_post(a).relative_to(a.root).as_posix()
    r = run(a, "send", "--file", rel)
    assert r.returncode == 2 and "not approved" in r.stdout
    r2 = run(a, "send", "--file", rel, env_extra={"SMM_AGENT_RUN": "1"})
    assert r2.returncode == 2 and "REFUSED" in r2.stdout
    assert not pz.posts


def test_with_platform_adds_linkedin():
    import postiz_publish
    assert postiz_publish.with_platform(["--account", "a", "send", "--file", "x"]) == ["--account", "a", "send", "--platform", "linkedin", "--file", "x"]
