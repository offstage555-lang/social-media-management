"""LD-05: Page comments by API, HOST comments by the owner's hand-in; replies only as the author of the post they answer;
a hand_reply for items without a comment URN; fail closed after a lost answer (D-35)."""
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import MEMBER, ORG, make_account
from fake_linkedin import FakeLinkedIn
from li import community
from smm_core import approval, fileio, runner

TEAM = Path(__file__).resolve().parents[1]
T = "2026-12-29T12:00:00+00:00"
POST = "urn:li:share:9001"


@pytest.fixture
def li(monkeypatch):
    f = FakeLinkedIn()
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("LI_API_SCHEME", "http")
    yield f
    f.close()


def page_comment(li, cid="urn:li:comment:(urn:li:activity:9001,1)", text="How many alerts should a new account see on day one?"):
    li.posts.append({"id": POST, "author": ORG, "commentary": "x", "createdAt": int(runner.now_ist(T).timestamp() * 1000)})
    li.comments.setdefault(POST, []).append({"$URN": cid, "actor": "urn:li:person:other", "message": {"text": text},
                                            "created": {"time": int(runner.now_ist(T).timestamp() * 1000)}})


def draft(a, d: dict, name="LI_comment-drafts_2026-12-29_1135.md"):
    f = a.ig / "community" / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("# Comment drafts\n\n" + "\n".join(f"## item {d['item']}\n" + "\n".join(f"{k}: {v}" for k, v in d.items() if k != "item") for d in [d]) + "\n")
    return f


GOOD = "Good question on the alerts. The guest kept two for new teams, a failed job and a weekly summary; which would you keep first?"


def test_page_comments_are_collected_and_the_pages_own_skipped(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    page_comment(li)
    li.comments[POST].append({"$URN": "urn:li:comment:(urn:li:activity:9001,2)", "actor": ORG, "message": {"text": "ours"},
                              "created": {"time": 1}})
    r = community.collect(a.root, a.name, now=runner.now_ist(T))
    assert r["new_comments"] == 1
    src = community.sources(a.ig)
    s = next(iter(src.values()))
    assert s["author"] == "page" and s["thread"] == POST and s["via"] == "api"
    assert community.collect(a.root, a.name, now=runner.now_ist(T))["new_comments"] == 0


def test_without_a_page_token_collect_is_a_quiet_need(tmp_path, li):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(li.env())
    r = community.collect(a.root, a.name, now=runner.now_ist(T))
    assert r.get("need") and r["new_comments"] == 0


def test_reply_goes_once_as_the_posts_author(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    page_comment(li)
    community.collect(a.root, a.name, now=runner.now_ist(T))
    iid, src = next(iter(community.sources(a.ig).items()))
    d = {"item": iid, "kind": "comment_reply", "author": "PAGE", "target": src["target"], "received": src["received"], "label": "question",
         "template": "T-01", "draft": GOOD}
    f = draft(a, d)
    ds = community.parse_drafts(f.read_text())
    assert community.check_item(ds[0]) == [] and community.check_source(ds[0], src, community.our_posts(a.ig)) == []
    it = next(i for i in approval.pending(a.ig, None, runner.now_ist(T)) if i["kind"] == "reply")
    approval.decide(a.ig, it["id"], "yes", by="owner: yes", now=runner.now_ist(T))
    r = community.send(a.root, a.name, now=runner.now_ist(T))
    assert r["sent"] == 1
    mine = [c for c in li.comments[POST] if c["actor"] == ORG and c["message"]["text"] == GOOD]
    assert len(mine) == 1 and mine[0]["parentComment"] == src["target"]
    assert community.send(a.root, a.name, now=runner.now_ist(T))["sent"] == 0


def test_the_wrong_author_is_refused(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    page_comment(li)
    community.collect(a.root, a.name, now=runner.now_ist(T))
    iid, src = next(iter(community.sources(a.ig).items()))
    d = {"item": iid, "kind": "comment_reply", "author": "HOST", "target": src["target"], "received": src["received"], "label": "question",
         "template": "T-01", "draft": GOOD}
    assert any("never the other profile" in x for x in community.check_source(community.parse_drafts(draft(a, d).read_text())[0], src))


def test_host_comments_come_by_hand_in_and_get_a_hand_reply(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    inbox = a.ig / "inputs" / "handin"
    inbox.mkdir(parents=True)
    (inbox / "comments.csv").write_text("post_urn,comment_urn,text,time\nurn:li:share:1,,Which alert did they keep?,2026-12-29T09:00:00+00:00\n")
    (inbox / "stats.csv").write_text("post_id,author,impressions\nurn:li:share:1,host,120\n")     # his own post (V3 LI-M1), read first
    env = dict(__import__("os").environ, SMM_ROOT=str(a.root))
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_handin.py"), "--account", a.name, "import"], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "1 new HOST comment" in r.stdout, r.stdout + r.stderr
    iid, src = next(iter(community.sources(a.ig).items()))
    assert src["author"] == "host" and src["via"] == "handin" and iid.startswith("h-")
    d = {"item": iid, "kind": "comment_reply", "author": "HOST", "target": src["target"], "received": src["received"], "label": "question",
         "template": "T-01", "draft": GOOD}
    assert any("hand_reply" in x for x in community.check_source(community.parse_drafts(draft(a, d).read_text())[0], src))
    d["kind"] = "hand_reply"
    draft(a, d)
    it = next(i for i in approval.pending(a.ig, None, runner.now_ist(T)) if i["kind"] == "reply")
    approval.decide(a.ig, it["id"], "yes", by="owner: yes", now=runner.now_ist(T))
    community.send(a.root, a.name, now=runner.now_ist(T))
    assert [x["status"] for x in fileio.read_rows(a.ig / "community" / "sent.csv")] == ["by_hand"]
    from li import li_jobs
    monkeypatch.setenv("SMM_NOW", T)                     # round 8: the run's clock (the fixture day), not the wall clock
    assert any("Paste your approved LinkedIn reply" in x for x in li_jobs.owner_todo(a))
    r2 = subprocess.run([sys.executable, str(TEAM / "tools" / "li_handin.py"), "--account", a.name, "import"], capture_output=True, text=True, env=env)
    assert "0 file(s)" in r2.stdout                                             # each file once


def test_a_lost_host_reply_is_held_never_resent(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    fileio.append_row(a.ig / "board" / "li_api_log.csv", ["time", "author", "kind", "object_id", "status"],
                      {"time": T, "author": "host", "kind": "text", "object_id": "urn:li:activity:5", "status": "sent"})   # our post
    community.add_comments(a.ig, [{"comment_id": "urn:li:comment:(urn:li:activity:5,9)", "post_urn": "urn:li:activity:5", "author": "host",
                                   "via": "handin", "text": "q", "timestamp": "2026-12-29T09:00:00+00:00"}], runner.now_ist(T))
    iid, src = next(iter(community.sources(a.ig).items()))
    draft(a, {"item": iid, "kind": "comment_reply", "author": "HOST", "target": src["target"], "received": src["received"], "label": "question",
              "template": "T-01", "draft": GOOD})
    it = next(i for i in approval.pending(a.ig, None, runner.now_ist(T)) if i["kind"] == "reply")
    approval.decide(a.ig, it["id"], "yes", by="owner: yes", now=runner.now_ist(T))
    li.fail_next.append(("/socialActions/", "drop"))
    community.send(a.root, a.name, now=runner.now_ist(T))
    for _ in range(3):
        community.send(a.root, a.name, now=runner.now_ist("2026-12-29T15:00:00+00:00"))
    sent = [c for cs in li.comments.values() for c in cs if c["actor"] == MEMBER]
    assert len(sent) == 1
    assert fileio.read_rows(a.ig / "community" / "sent.csv")[-1]["status"] == "held"


@pytest.mark.parametrize("bad", ["Thanks for sharing!", "Great post", "DM me and I will send the deck to you right away, it explains everything here",
                                 "See https://x.test for the full answer, it covers alerts, defaults and the first week in detail"])
def test_reply_rules(bad):
    d = {"item": "i1", "kind": "comment_reply", "author": "page", "target": "t", "received": "x", "label": "question", "template": "T-01", "draft": bad}
    assert community.check_item(d)


def test_engagement_list_checker(tmp_path):
    import community_check
    from helpers import activate_test_profile, example
    activate_test_profile(tmp_path)
    good = example("LI-27-engagement-plan/good.md")
    assert community_check.check_engage(good) == []
    assert community_check.check_engage(good.replace("The host writes and posts these comments himself, by hand", "We post these")) != []
    assert any("8-20" in x for x in community_check.check_engage(good.split("## 5")[0]))
    assert community_check.check_engage(good.replace("Add the week-one number", "Great post! Add the week-one number"))
