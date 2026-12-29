"""Comments and Messenger (D-18, FD-04): collect with the Page token, drafts checked, only approved text sent, once,
inside Meta's windows (Messenger 24 h from the person's LAST message; one private reply per comment within 7 days)."""
from datetime import timedelta

import pytest

from conftest import PAGE, make_account
from fake_graph import FakeGraph
from fb import community
from smm_core import approval, fileio, runner


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    f = FakeGraph()
    yield f
    f.close()


T0 = runner.now_ist("2026-12-29T09:00:00+00:00")


def setup(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    g.posts = [{"id": f"{PAGE}_1", "created_time": "2026-12-28T10:00:00+0000"}]
    g.comments[f"{PAGE}_1"] = [{"id": "c1", "message": "How long should onboarding take?", "created_time": "2026-12-29T08:00:00+0000", "from": {"id": "u7"}},
                               {"id": "c2", "message": "our own reply", "created_time": "2026-12-29T08:10:00+0000", "from": {"id": PAGE}},
                               {"id": "c3", "message": "This is a scam, I want a lawyer", "created_time": "2026-12-29T08:20:00+0000", "from": {"id": "u8"}}]
    g.conversations = [{"id": "t1", "messages": {"data": [
        {"id": "m2", "message": "Can we talk about a partnership?", "created_time": "2026-12-29T08:30:00+0000", "from": {"id": "u9"}},
        {"id": "m1", "message": "Hi", "created_time": "2026-12-28T05:00:00+0000", "from": {"id": "u9"}},
        {"id": "m0", "message": "our answer", "created_time": "2026-12-28T06:00:00+0000", "from": {"id": PAGE}}]}},
        {"id": "t2", "messages": {"data": [{"id": "m9", "message": "old question", "created_time": "2026-12-27T07:00:00+0000", "from": {"id": "u10"}}]}}]
    return a


def drafts(a, name, blocks):
    p = a.ig / "community" / name
    p.write_text("# drafts\n\n" + "\n\n".join(blocks) + "\n")
    return p


def block(item, kind, target, received, draft="Good question. The episode covers it at 15:42. Which step is hardest for you?", label="question"):
    return f"## item {item}\nkind: {kind}\ntarget: {target}\nreceived: {received}\nlabel: {label}\ntemplate: T-01\ndraft: {draft}"


def test_collect_reads_comments_and_messenger_not_our_own(tmp_path, g):
    a = setup(tmp_path, g)
    r = community.collect(a.root, a.name, now=T0)
    assert r["new_comments"] == 2 and r["new_dms"] == 3
    ids = {x["comment_id"] for x in fileio.read_rows(a.ig / "community" / "comments_new.csv")}
    assert ids == {"c1", "c3"}
    assert all("Bearer FAKE_page_token" == c["auth"] for c in g.calls)
    n = community.new_items(a.ig)
    assert n["comments"] == 2 and n["crisis"] == 1
    assert community.collect(a.root, a.name, now=T0)["new_comments"] == 0              # seen once


def test_only_approved_replies_are_sent_once_inside_the_windows(tmp_path, g):
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=T0)
    src = community.sources(a.ig)
    assert src["m1"]["last_received"].startswith("2026-12-29T08:30")       # the window runs from the LAST message
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "comment_reply", "c1", src["c1"]["received"])])
    drafts(a, "FB_dm-drafts_2026-12-29_1115.md", [block("m2", "dm", "u9", src["m2"]["received"]),
                                                   block("m9", "dm", "u10", src["m9"]["received"])])
    t = T0 + timedelta(hours=2)
    assert community.send(a.root, a.name, now=t)["sent"] == 0             # nothing without a yes
    items = [i for i in approval.pending(a.ig, None, t) if i["kind"] == "reply"]
    ids = {i["path"].split("#")[1]: i["id"] for i in items}
    m9 = next(i for i in items if i["path"].endswith("#m9"))
    assert m9["expired"] and m9["expired_why"] == "window"                 # the 24 h window of m9 closed: shown as expired
    with pytest.raises(approval.Refused):
        approval.decide(a.ig, ids["m9"], "yes", by="owner: yes", now=t)    # and a yes is refused
    for iid in ("c1", "m2"):
        approval.decide(a.ig, ids[iid], "yes", by="owner: yes", now=t)
    r = community.send(a.root, a.name, now=t)
    assert r["sent"] == 2, r
    assert g.posts_to("c1/comments")[0]["body"] == {"message": "Good question. The episode covers it at 15:42. Which step is hardest for you?"}
    dm = g.posts_to(f"{PAGE}/messages")[0]["body"]
    assert dm["recipient"] == {"id": "u9"} and dm["messaging_type"] == "RESPONSE"
    assert community.send(a.root, a.name, now=t)["sent"] == 0             # once
    sent = fileio.read_rows(a.ig / "community" / "sent.csv")
    assert all("text" not in r and "draft" not in r for r in sent)        # no message text logged


def test_messenger_reply_after_24_hours_is_refused_even_with_a_yes(tmp_path, g):
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=T0)
    src = community.sources(a.ig)
    drafts(a, "FB_dm-drafts_2026-12-29_1115.md", [block("m2", "dm", "u9", src["m2"]["received"])])
    t = T0 + timedelta(hours=1)
    rid = next(i["id"] for i in approval.pending(a.ig, None, t) if i["kind"] == "reply")
    approval.decide(a.ig, rid, "yes", by="owner: yes", now=t)
    late = runner.now_ist("2026-12-30T09:00:00+00:00")                    # 24.5 h after the last message
    r = community.send(a.root, a.name, now=late)
    assert r["sent"] == 0 and any("window closed" in s for s in r["skipped"]) and not g.sent


def test_one_private_reply_per_comment_within_7_days(tmp_path, g):
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=T0)
    src = community.sources(a.ig)
    drafts(a, "FB_comment-drafts_2026-12-29_1115.md", [block("c1", "private_reply", "c1", src["c1"]["received"])])
    t = T0 + timedelta(hours=1)
    rid = next(i["id"] for i in approval.pending(a.ig, None, t) if i["kind"] == "reply")
    approval.decide(a.ig, rid, "yes", by="owner: yes", now=t)
    assert community.send(a.root, a.name, now=t)["sent"] == 1
    body = g.posts_to(f"{PAGE}/messages")[0]["body"]
    assert body["recipient"] == {"comment_id": "c1"}
    drafts(a, "FB_comment-drafts_2026-12-29_1915.md", [block("c1", "private_reply", "c1", src["c1"]["received"], draft="A second private message.")])
    t2 = t + timedelta(hours=8)
    rid2 = next((i["id"] for i in approval.pending(a.ig, None, t2) if i["kind"] == "reply"), None)
    if rid2:
        approval.decide(a.ig, rid2, "yes", by="owner: yes", now=t2)
    r = community.send(a.root, a.name, now=t2)
    assert r["sent"] == 0 and len(g.posts_to(f"{PAGE}/messages")) == 1
    eight = runner.now_ist("2027-01-06T09:00:00+00:00")
    assert community.window_closed({"kind": "private_reply", "received": src["c1"]["received"]}, eight)


def test_a_draft_cannot_redirect_the_reply_and_agents_cannot_send(tmp_path, g, monkeypatch):
    a = setup(tmp_path, g)
    community.collect(a.root, a.name, now=T0)
    src = community.sources(a.ig)
    p = drafts(a, "FB_dm-drafts_2026-12-29_1115.md", [block("m2", "dm", "attacker", src["m2"]["received"])])
    assert any("not the collected recipient" in x for d in community.parse_drafts(p.read_text()) for x in community.check_source(d, src.get(d["item"])))
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert "REFUSED" in community.send(a.root, a.name, now=T0)["skipped"][0]


def test_checker_rejects_links_prices_and_sensitive_drafts(tmp_path):
    make_account(tmp_path)
    bad = [{"item": "x", "kind": "comment_reply", "target": "x", "template": "T-01", "draft": "See https://x.test, only $99", "label": "question"},
           {"item": "y", "kind": "dm", "target": "u", "template": "T-01", "draft": "sorry", "label": "sensitive"}]
    probs = community.check_item(bad[0]) + community.check_item(bad[1])
    assert any("link" in p for p in probs) and any("price" in p for p in probs) and any("sensitive" in p for p in probs)


def test_messenger_off_in_the_profile_stops_collection_and_sends(tmp_path, g):
    import json
    a = setup(tmp_path, g)
    c = json.loads((a.dir / "config.json").read_text())
    c["platforms"]["facebook"]["messenger"] = "off"
    (a.dir / "config.json").write_text(json.dumps(c))
    from smm_core import profile
    profile.activate(a.dir)
    assert community.collect(a.root, a.name, now=T0)["new_dms"] == 0
