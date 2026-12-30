"""The REST fallback sender (LD-04): only posts routed 'api'; each author's own token and URN; the versioned headers;
uploads for images, documents and videos; polls; little text; fail closed after a lost answer (D-35)."""
import json

import pytest

from conftest import MEMBER, ORG, PROFILE, make_account
from fake_linkedin import FakeLinkedIn
from litest import NOW, approve_all, pack_post
from li import sender
from smm_core import fileio, lost_answer, runner


@pytest.fixture
def li(monkeypatch):
    f = FakeLinkedIn()
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("LI_API_SCHEME", "http")
    yield f
    f.close()


def acct(tmp_path, li, **kw):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"].update(sender="api", page_sender="api", polls="api", **kw)
    return make_account(tmp_path, prof=prof, env_extra=li.env())


def send(a, at="2026-12-29T14:10:00+00:00"):
    from smm_core import profile
    profile.activate(a.dir)
    return sender.send_due(a.root, a.name, None, runner.now_ist(at))


def test_little_text_escapes_and_keeps_mentions():
    t = sender.little_text("Week (one) #Churn @[Acme Pay](urn:li:organization:5) a_b *x*")
    assert t == "Week \\(one\\) {hashtag|\\#|Churn} @[Acme Pay](urn:li:organization:5) a\\_b \\*x\\*"


def test_host_text_goes_once_with_the_member_token_and_versioned_headers(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "text")
    approve_all(a)
    assert send(a, "2026-12-29T12:00:00+00:00") == [] or not li.posts          # more than 60 min before the slot: waits
    notes = send(a)
    assert any("sent HOST text" in n for n in notes), notes
    assert len(li.posts) == 1 and li.posts[0]["author"] == MEMBER and li.posts[0]["lifecycleState"] == "PUBLISHED"
    assert not li.bad_headers and all(c[3] == MEMBER for c in li.calls if c[0] == "POST")
    assert "{hashtag|\\#|AlexRivera}" in li.posts[0]["commentary"]
    send(a, "2026-12-29T14:30:00+00:00")
    assert len(li.posts) == 1                                                   # never twice
    pub = fileio.read_rows(a.ig / "board" / "published.csv")
    assert pub[-1]["mode"] == "published" and pub[-1]["postiz_post_id"].startswith("li:urn:li:share:")


def test_page_post_uses_the_org_token_and_never_the_members(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "page")
    approve_all(a)
    send(a, "2026-12-30T10:10:00+00:00")
    assert len(li.posts) == 1 and li.posts[0]["author"] == ORG
    assert {c[3] for c in li.calls if c[0] == "POST"} == {ORG}


def test_document_and_video_uploads(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "document", n=1)
    approve_all(a)
    send(a)
    assert li.posts[0]["content"]["media"]["id"].startswith("urn:li:document:") and li.posts[0]["content"]["media"]["title"]
    b = acct(tmp_path / "v", li)
    pack_post(b, "video", n=1)
    approve_all(b)
    send(b)
    vid = [p for p in li.posts if "video" in str(p.get("content"))]
    assert vid and any(c[1] == "/videos?action=finalizeUpload" for c in li.calls if c[0] == "POST")


def test_poll_body(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "poll")
    approve_all(a)
    send(a)
    poll = li.posts[0]["content"]["poll"]
    assert poll["settings"]["duration"] == "SEVEN_DAYS" and len(poll["options"]) == 4 and len(poll["question"]) <= 140


def test_only_posts_routed_api(tmp_path, li):
    prof = json.loads(json.dumps(PROFILE))                                     # sender postiz: the fallback sends nothing
    a = make_account(tmp_path, prof=prof, env_extra=li.env())
    pack_post(a, "text")
    approve_all(a)
    send(a)
    assert not li.posts


def test_a_lost_host_answer_is_held_at_once_and_never_resent(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "text")
    approve_all(a)
    li.fail_next.append(("/posts", "drop"))
    send(a)
    assert len(li.posts) == 1
    for h in ("14:20", "14:40"):
        send(a, f"2026-12-29T{h}:00+00:00")
    assert len(li.posts) == 1
    held = sender.held(a.ig)
    assert held and held[0]["qid"].startswith("LQ-send-")
    from li import li_jobs
    with pytest.raises(ValueError):
        li_jobs.answer_question(a, held[0]["qid"], "yes please resend")
    assert li_jobs.answer_question(a, held[0]["qid"], "resend")
    send(a, "2026-12-30T14:10:00+00:00")                                       # the next host slot (Wed 14:45)
    assert len(li.posts) == 2                                                   # his resend: exactly one more
    send(a, "2026-12-30T14:20:00+00:00")
    assert len(li.posts) == 2


def test_a_lost_page_answer_is_looked_up_and_found(tmp_path, li):
    a = acct(tmp_path, li)
    pack_post(a, "page")
    approve_all(a)
    li.fail_next.append(("/posts", "drop"))
    li.clock_ms = int(runner.now_ist("2026-12-30T10:10:00+00:00").timestamp() * 1000)
    send(a, "2026-12-30T10:10:00+00:00")
    notes = send(a, "2026-12-30T10:30:00+00:00")
    assert any("found on LinkedIn" in n for n in notes), notes
    assert len(li.posts) == 1 and next(iter(sender.latest(a.ig).values()))["status"] == "sent"


def test_switching_the_sender_after_a_lost_answer_never_resends(tmp_path, li):
    a = acct(tmp_path, li)
    post = pack_post(a, "text")
    approve_all(a)
    li.fail_next.append(("/posts", "drop"))
    send(a)
    from smm_core import approval
    sha = approval.file_hash(post)
    assert lost_answer.ledger_state(a.ig, lost_answer.post_key(sha)) == "unknown"
    assert not lost_answer.may_send(a.ig, lost_answer.post_key(sha))            # Postiz would refuse it too (one key)


def test_pause_agent_and_missing_token(tmp_path, li, monkeypatch):
    a = acct(tmp_path, li)
    pack_post(a, "text")
    approve_all(a)
    (a.ig / "board" / "PAUSE").write_text("x")
    assert send(a)[0].startswith("PAUSE") and not li.posts
    (a.ig / "board" / "PAUSE").unlink()
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert send(a)[0].startswith("REFUSED") and not li.posts
    monkeypatch.delenv("SMM_AGENT_RUN")
    (a.dir / ".env").write_text(li.env())
    assert any("NEED LI_TOKEN" in n for n in send(a)) and not li.posts
    assert NOW
