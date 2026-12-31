"""tools/fb_collect.py against a fake Graph API: Page status, Page and post Insights without impressions, a refused metric
written empty (never 0), facts for the ramp and the analysts; tools/fb_token.py; the numbers blocks."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import PAGE, make_account
from fake_graph import FakeGraph
from smm_core import fileio

TEAM = Path(__file__).resolve().parents[1]


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    f = FakeGraph()
    yield f
    f.close()


def tool(a, name, *args):
    env = dict(os.environ, SMM_ROOT=str(a.root), FB_GRAPH_SCHEME="http")
    env.pop("SMM_OFFLINE", None)
    return subprocess.run([sys.executable, str(TEAM / "tools" / name), "--account", a.name, *args], capture_output=True, text=True, env=env, timeout=120)


def test_collector_writes_page_posts_and_facts(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    g.posts = [{"id": f"{PAGE}_1", "created_time": fileio.utcnow().replace(microsecond=0).isoformat().replace("+00:00", "+0000"), "permalink_url": "x"},
               {"id": f"{PAGE}_2", "created_time": (fileio.utcnow() - __import__("datetime").timedelta(days=11)).replace(
                   microsecond=0).isoformat().replace("+00:00", "+0000"), "permalink_url": "https://www.facebook.com/reel/2",   # T9-1d: 11 days old NOW
                "attachments": {"data": [{"media_type": "video"}]}}]
    g.bad_metrics = {"post_total_media_view_unique"}
    r = tool(a, "fb_collect.py")
    assert r.returncode == 0, r.stdout + r.stderr
    st = json.loads((a.ig / "data" / "FB_page_status.json").read_text())
    assert st["category"] == "Podcast" and st["followers_count"] == 120 and st["link_allowance"] == 2
    page = fileio.read_rows(a.ig / "data" / "FB_page.csv")
    assert page and page[-1]["views"] and page[-1]["follows"]
    rows = fileio.read_rows(a.ig / "data" / "FB_posts.csv")
    assert len(rows) == 1 and rows[0]["post_id"].endswith("_2") and rows[0]["kind"] == "reel" and rows[0]["snapshot"] == "D7"
    assert rows[0]["views"] and rows[0]["unique_views"] == ""               # refused metric: empty, never 0
    assert float(rows[0]["video_view_time_s"]) == 0.1                        # 102 ms from Insights -> seconds (L2)
    called = " ".join(c["q"].get("metric", "") for c in g.calls)
    assert "impressions" not in called                                       # FF-14
    facts = json.loads((a.ig / "hive" / "facts.json").read_text())
    assert facts["followers"] == 120
    again = tool(a, "fb_collect.py", "--due")
    assert "SKIP" in again.stdout


def test_collector_needs_the_token(tmp_path):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text("")
    r = tool(a, "fb_collect.py")
    assert r.returncode == 3 and r.stdout.startswith("NEED FB_TOKEN")


def test_token_check_writes_scopes_never_the_token(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines() + "FACEBOOK_APP_ID=FAKE_app\nFACEBOOK_APP_SECRET=FAKE_secret\n")
    r = tool(a, "fb_token.py", "--check")
    assert r.returncode == 0, r.stdout + r.stderr
    out = (a.ig / "board" / "fb_token.json").read_text()
    assert "FAKE_page_token" not in out and "FAKE_page_token" not in r.stdout
    d = json.loads(out)
    assert d["ok"] and d["missing_scopes"] == []
    assert "pages_messaging" in d["missing_messenger_scopes"]               # reported, not blocking (L4)


def test_numbers_blocks_are_sealed_and_checked(tmp_path):
    import analytics
    import analytics_check
    a = make_account(tmp_path)
    (a.ig / "data").mkdir(exist_ok=True)
    (a.ig / "data" / "FB_posts.csv").write_text("post_id,created_time,kind,length_s,permalink,snapshot,views,unique_views,engagements,video_view_time_s,comments,shares,reactions,pulled_at\n"
                                               + "".join(f"p{i},2026-12-2{i}T10:00:00+00:00,reel,{20 + 30 * i},,D7,{100 + i},,5,60,1,1,3,x\n" for i in range(1, 7)))
    spec = {"id": "FB-28", "title": "Reels and length test", "blocks": ["reels", "posts"], "receivers": ["FB-13", "FB-14"]}
    text, _ = analytics.prefill(a.ig, spec, "2026-12-31")
    assert "Length test" in text and "impressions" not in text.lower().split("data gaps")[0]
    good = text + analytics.fake_sections(None, "", spec["receivers"])
    assert analytics_check.check(good) == []
    assert analytics_check.check(good.replace("| reel |", "| reel! |", 1))                  # a changed block fails
    assert any("numbers not in" in x for x in analytics_check.check(good + "\nViews were 98765 this week.\n"))
