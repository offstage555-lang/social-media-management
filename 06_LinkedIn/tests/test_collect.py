"""LF-11: Page statistics by API (Page token), host totals only with member analytics on, the owner's hand-in otherwise."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import PROFILE, make_account
from fake_linkedin import FakeLinkedIn
from smm_core import fileio

TEAM = Path(__file__).resolve().parents[1]


@pytest.fixture
def li(monkeypatch):
    f = FakeLinkedIn()
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("LI_API_SCHEME", "http")
    yield f
    f.close()


def run(a, tool, *args):
    env = dict(os.environ, SMM_ROOT=str(a.root))
    return subprocess.run([sys.executable, str(TEAM / "tools" / tool), "--account", a.name, *args], capture_output=True, text=True, env=env, timeout=120)


def test_page_stats_and_followers(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    r = run(a, "li_collect.py", "--due")
    assert r.returncode == 0, r.stdout + r.stderr
    page = fileio.read_rows(a.ig / "data" / "LI_page.csv")
    assert page[-1]["impressions"] == "1200" and page[-1]["followers"] == "321"
    assert json.loads((a.ig / "hive" / "facts.json").read_text())["followers"] == 321
    assert not (a.ig / "data" / "LI_host.csv").exists()                         # member analytics off by default
    assert not li.bad_headers


def test_host_totals_only_with_member_analytics(tmp_path, li):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["member_analytics"] = "on"
    a = make_account(tmp_path, prof=prof, env_extra=li.env())
    run(a, "li_collect.py")
    host = fileio.read_rows(a.ig / "data" / "LI_host.csv")
    assert {r["metric"] for r in host} >= {"IMPRESSION", "POST_SAVE", "POST_SEND"} and host[0]["value"] == "777"


def test_handin_stats_feed_the_numbers_block(tmp_path):
    a = make_account(tmp_path)
    inbox = a.ig / "inputs" / "handin"
    inbox.mkdir(parents=True)
    (inbox / "stats.csv").write_text("post_id,author,kind,created,impressions,saves,sends,comments\n"
                                     "p1,host,text,2026-12-29T14:45:00+00:00,1000,5,3,4\np2,host,text,2026-12-30T14:45:00+00:00,2000,8,2,6\n"
                                     "p3,page,image,2026-12-30T10:45:00+00:00,500,1,0,1\n")
    assert run(a, "li_handin.py", "import").returncode == 0
    import analytics
    text, keys = analytics.prefill(a.ig, {"id": "LI-30", "title": "Growth weekly", "blocks": ["posts", "authors", "timing", "links"]}, "2026-12-31")
    assert "Saves+sends per 1k" in text and set(keys) == {"p1", "p2", "p3"}
    import analytics_check
    body = text + analytics.fake_sections(None, "", [])
    assert analytics_check.check(body) == [], analytics_check.check(body)
    assert analytics_check.check(body.replace("## Findings\n", "## Findings\n- 4321 people loved it.\n"))
