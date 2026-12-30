"""Independent check round 1, part A (30 Dec 2026): LI-M1 a reply under someone else's post is never sent by API; LI-M2 a
company Page mention needs that Page's own recorded permission whatever 'Guest:' says; LI-L1 agent-written hand-in files
are removed; LI-L2 only the host's PIN path records his yes, never the owner's chat."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import make_account
from fake_linkedin import FakeLinkedIn
from litest import HOST_PIN, approve_all, host_answers, pack_post, review
from li import community, li_jobs, permissions
from smm_core import approval, fileio, publisher, runner

TEAM = Path(__file__).resolve().parents[1]
T = "2026-12-29T12:00:00+00:00"
GOOD = "Good question: we keep three alerts on day one and add more once the team trusts them."
FOREIGN = "urn:li:activity:7777777"
OURS = "urn:li:share:5555"


@pytest.fixture
def li(monkeypatch):
    f = FakeLinkedIn()
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("LI_API_SCHEME", "http")
    yield f
    f.close()


def _handin(a, rows: str):
    inbox = a.ig / "inputs" / "handin"
    inbox.mkdir(parents=True, exist_ok=True)
    (inbox / f"c{len(list(inbox.iterdir()))}.csv").write_text("post_urn,comment_urn,text,time\n" + rows)
    env = dict(os.environ, SMM_ROOT=str(a.root))
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_handin.py"), "--account", a.name, "import"], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def _reply(a, iid, src):
    f = a.ig / "community" / "LI_comment-drafts_2026-12-29_1135.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"# Comment drafts\n\n## item {iid}\nkind: comment_reply\nauthor: HOST\ntarget: {src['target']}\nreceived: {src['received']}\n"
                 f"label: question\ntemplate: T-01\ndraft: {GOOD}\n")
    it = next((i for i in approval.pending(a.ig, None, runner.now_ist(T)) if i["kind"] == "reply"), None)
    if it is None:
        return False                                   # the approval list refuses it already (check_source)
    approval.decide(a.ig, it["id"], "yes", by="owner: yes", now=runner.now_ist(T))
    return True


def _our_host_post(a, urn=OURS):
    fileio.append_row(a.ig / "board" / "li_api_log.csv", ["time", "path", "sha256", "author", "kind", "object_id", "scheduled_at", "status", "note"],
                      {"time": T, "path": "pack/x.md", "sha256": "ab" * 32, "author": "host", "kind": "text", "object_id": urn, "status": "sent"})


# -- LI-M1 ----------------------------------------------------------------------------------------------------------

def test_m1_handin_comment_on_someone_elses_post_is_listed_for_the_host_never_drafted(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    out = _handin(a, f"{FOREIGN},\"urn:li:comment:({FOREIGN},42)\",Nice take on alerts,2026-12-29T09:00:00+00:00\n")
    assert "never sent" in out and not community.sources(a.ig)
    rows = fileio.read_rows(a.ig / community.FOREIGN)
    assert len(rows) == 1 and rows[0]["post_urn"] == FOREIGN
    assert any("not ours" in x for x in li_jobs.owner_todo(a))


def test_m1_a_reply_on_a_foreign_thread_is_refused_by_the_sender(tmp_path, li):
    """Even if a foreign comment got into the collected items (an old import), the sender checks the post is ours."""
    a = make_account(tmp_path, env_extra=li.env())
    cid = f"urn:li:comment:({FOREIGN},42)"
    community.add_comments(a.ig, [{"comment_id": cid, "post_urn": FOREIGN, "author": "host", "via": "handin", "text": "Nice",
                                   "timestamp": T}], runner.now_ist(T))
    iid, src = next(iter(community.sources(a.ig).items()))
    assert src["ours"] == "" and not _reply(a, iid, src)      # not even offered for a yes
    _our_host_post(a, FOREIGN)                                # say it looked like ours when the owner said yes ...
    assert _reply(a, iid, community.sources(a.ig)[iid])
    (a.ig / "board" / "li_api_log.csv").unlink()              # ... and is not ours at send time: the sender checks again
    r = community.send(a.root, a.name, now=runner.now_ist(T))
    assert r["sent"] == 0 and any("someone else's" in x for x in r["skipped"]), r
    assert not [c for c in li.calls if c[0] == "POST" and FOREIGN in c[1]], li.calls


def test_m1_a_reply_under_our_own_host_post_still_goes(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    _our_host_post(a)
    out = _handin(a, f"{OURS},\"urn:li:comment:({OURS},7)\",Which alert did you keep first?,2026-12-29T09:00:00+00:00\n")
    assert "1 new HOST comment" in out
    iid, src = next(iter(community.sources(a.ig).items()))
    _reply(a, iid, src)
    r = community.send(a.root, a.name, now=runner.now_ist(T))
    assert r["sent"] == 1, r


def test_m1_a_planted_comment_urn_of_another_post_is_refused(tmp_path, li):
    a = make_account(tmp_path, env_extra=li.env())
    _our_host_post(a)
    _handin(a, f"{OURS},\"urn:li:comment:({FOREIGN},7)\",Which alert did you keep first?,2026-12-29T09:00:00+00:00\n")
    iid, src = next(iter(community.sources(a.ig).items()))
    assert not _reply(a, iid, src)
    d = community.parse_drafts((a.ig / "community" / "LI_comment-drafts_2026-12-29_1135.md").read_text())[0]
    assert any("another post" in x for x in community.check_source(d, src))
    community.send(a.root, a.name, now=runner.now_ist(T))
    assert not [c for c in li.calls if c[0] == "POST"]


def test_m1_our_posts_come_only_from_python_written_files(tmp_path):
    a = make_account(tmp_path)
    _our_host_post(a)
    fileio.append_row(a.ig / "board" / "li_api_log.csv", ["time", "author", "kind", "object_id", "status"],
                      {"time": T, "author": "host", "kind": "text", "object_id": "urn:li:share:1", "status": "failed"})
    k = community.our_posts(a.ig)
    assert k == {OURS: "host"}
    assert community.ours(a.ig, OURS, "host") and not community.ours(a.ig, OURS, "page") and not community.ours(a.ig, FOREIGN)


# -- LI-M2 ----------------------------------------------------------------------------------------------------------

def _mention_post(a, org="555", name="Acme"):
    post = pack_post(a, "text")
    post.write_text(post.read_text().replace("Mentions: none", f"Mentions: {name}={org}")
                    .replace("Most teams blame", f"@[{name}](urn:li:organization:{org}) teams blame"))
    assert "Guest: none" in post.read_text()
    review(a)
    approve_all(a)
    return post


def test_m2_guest_none_plus_a_company_mention_waits_for_that_pages_permission(tmp_path):
    a = make_account(tmp_path)
    post = _mention_post(a)
    r = publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False)
    assert not r.ok and r.reason.startswith(publisher.WAIT_GATE) and "LQ-org-555" in r.reason
    q = next(x for x in li_jobs.owner_questions(a) if x["id"] == "LQ-org-555")
    assert q["choices"] == ["yes", "no"]
    for bad in ("ok", "yes please", "haan", "y"):
        with pytest.raises(ValueError):
            li_jobs.answer_question(a, "LQ-org-555", bad)
    li_jobs.answer_question(a, "LQ-org-555", "no")
    assert not publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    assert not [x for x in li_jobs.owner_questions(a) if x["id"] == "LQ-org-555"]


def test_m2_a_granted_page_goes_and_our_own_page_needs_nothing(tmp_path):
    a = make_account(tmp_path)
    post = _mention_post(a)
    li_jobs.answer_question(a, "LQ-org-555", "yes")
    assert publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    b = make_account(tmp_path / "b")
    cfg = fileio.load_json(b.dir / "config.json", {})
    cfg.setdefault("platforms", {}).setdefault("linkedin", {})["page_id"] = "999"
    fileio.atomic_write_json(b.dir / "config.json", cfg)
    p2 = _mention_post(b, org="999", name="Ours")
    assert publisher.prepare(b.ig, p2, None, runner.now_ist(T), dry=True, strict_media=False).ok


def test_m2_a_guests_name_permission_does_not_cover_another_companys_page(tmp_path):
    a = make_account(tmp_path)
    permissions.record_guest(a.ig, "Jane Doe", "granted", "owner", "yes")
    post = _mention_post(a)
    post.write_text(post.read_text().replace("Guest: none", "Guest: Jane Doe").replace("Guest consent: n/a", "Guest consent: yes"))
    review(a)
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False)
    assert not r.ok and "LQ-org-555" in r.reason


# -- LI-L1 ----------------------------------------------------------------------------------------------------------

def test_l1_an_agent_written_handin_file_is_removed_and_the_owners_add_is_kept(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    assert "inputs/handin" in runner.protected(a)
    snap = runner._walk(a)                         # the folder does not exist yet: still a protected root
    planted = a.ig / "inputs" / "handin" / "planted.csv"
    planted.parent.mkdir(parents=True)
    planted.write_text(f"post_urn,comment_urn,text,time\n{FOREIGN},,x,{T}\n")
    bad = runner.sandbox_verify(a, snap)
    assert bad and not planted.exists()
    src = tmp_path / "export.csv"
    src.write_text(f"post_urn,comment_urn,text,time\n{OURS},,Which alert first?,{T}\n")
    snap = runner._walk(a)
    env = dict(os.environ, SMM_ROOT=str(a.root))
    env.pop("SMM_AGENT_RUN", None)
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_handin.py"), "--account", a.name, "add", str(src)], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "added" in r.stdout, r.stdout + r.stderr
    assert runner.sandbox_verify(a, snap) == [] and len(list((a.ig / "inputs" / "handin").glob("*.csv"))) == 1
    env["SMM_AGENT_RUN"] = "1"
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_handin.py"), "--account", a.name, "add", str(src)], capture_output=True, text=True, env=env)
    assert r.returncode == 2 and "REFUSED" in r.stdout


# -- LI-L2 ----------------------------------------------------------------------------------------------------------

def _host_mode(tmp_path):
    import json

    from conftest import PROFILE
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["host_approves"] = "host"
    a = make_account(tmp_path, prof=prof)
    post = pack_post(a, "text")
    approve_all(a)
    q = next(x for x in li_jobs.owner_questions(a, runner.now_ist(T)) if x["id"].startswith("LQ-host-"))
    return a, post, q


def test_l2_the_owners_chat_cannot_answer_for_the_host_whatever_by_says(tmp_path):
    a, post, q = _host_mode(tmp_path)
    for by in ("owner-chat", "host", "host-pin"):
        with pytest.raises(ValueError):
            li_jobs.answer_question(a, q["id"], "yes", by=by, now=runner.now_ist(T))
    with pytest.raises(PermissionError):
        permissions.record_host(a.ig, "x" * 64, "p", "yes", permissions.HOST_BY)
    sha = next(r["sha256"] for r in approval.approved(a.ig, "post", runner.now_ist(T)))
    permissions.record_host(a.ig, sha, "p", "yes", "owner-chat", runner.now_ist(T))      # e.g. an old row: never counts
    assert not permissions.host_yes(a.ig, sha, runner.now_ist(T))
    assert not publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    assert "li_host_yes.py" in q["text"]


def test_l2_only_the_right_pin_records_the_hosts_yes(tmp_path, monkeypatch):
    a, post, q = _host_mode(tmp_path)
    permissions.set_pin(a.ig, HOST_PIN)
    with pytest.raises(PermissionError):
        li_jobs.host_answer(a, q["id"], "yes", "wrong-pin", runner.now_ist(T))
    assert not publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        li_jobs.host_answer(a, q["id"], "yes", HOST_PIN, runner.now_ist(T))
    monkeypatch.delenv("SMM_AGENT_RUN")
    host_answers(a, q["id"], "yes", runner.now_ist(T))
    assert publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    rows = fileio.read_rows(a.ig / permissions.HOST_YES)
    assert rows[-1]["by"] == permissions.HOST_BY
    assert "board/li_host_pin_events.csv" in runner.protected(a)


def test_l2_the_host_tool_refuses_inside_an_agent_run(tmp_path):
    a, post, q = _host_mode(tmp_path)
    env = dict(os.environ, SMM_ROOT=str(a.root), SMM_AGENT_RUN="1")
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_host_yes.py"), "--account", a.name, "answer", q["id"], "yes"],
                       capture_output=True, text=True, env=env, input="x\n")
    assert r.returncode == 2 and "REFUSED" in r.stdout
