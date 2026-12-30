"""LD-03: the host's own yes for HOST items when the host is not the owner; LC-10: a guest mention only after the guest's
recorded yes. Exact words only (V3); the publisher refuses to hand over a version that waits for either."""
import json

import pytest

from conftest import PROFILE, make_account
from litest import approve_all, host_answers, pack_post, review
from li import li_jobs, permissions
from smm_core import publisher, runner

T = "2026-12-29T10:30:00+00:00"


def host_is_not_owner(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["host_approves"] = "host"
    return make_account(tmp_path, prof=prof)


def test_a_host_post_waits_for_the_hosts_own_exact_yes(tmp_path):
    a = host_is_not_owner(tmp_path)
    post = pack_post(a, "text")
    page = pack_post(a, "page", n=2)
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False)
    assert not r.ok and r.reason.startswith(publisher.WAIT_GATE) and "LQ-host-" in r.reason
    assert publisher.prepare(a.ig, page, None, runner.now_ist(T), dry=True, strict_media=False).ok       # PAGE needs no host yes
    q = next(x for x in li_jobs.owner_questions(a, runner.now_ist(T)) if x["id"].startswith("LQ-host-"))
    for bad in ("yes, if it reads well", "ok", "haan", "YES!", "y"):
        with pytest.raises(ValueError):
            host_answers(a, q["id"], bad, now=runner.now_ist(T))
    assert not publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    host_answers(a, q["id"], " Yes ", now=runner.now_ist(T))
    assert publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    assert not [x for x in li_jobs.owner_questions(a, runner.now_ist(T)) if x["id"] == q["id"]]


def test_the_hosts_no_keeps_it_back(tmp_path):
    a = host_is_not_owner(tmp_path)
    post = pack_post(a, "text")
    approve_all(a)
    q = next(x for x in li_jobs.owner_questions(a, runner.now_ist(T)) if x["id"].startswith("LQ-host-"))
    host_answers(a, q["id"], "no", now=runner.now_ist(T))
    assert not publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok


def test_the_owner_as_host_needs_no_second_yes(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "text")
    approve_all(a)
    assert publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok
    assert not [x for x in li_jobs.owner_questions(a) if x["id"].startswith("LQ-host-")]


def test_guest_mentions_wait_for_the_guests_recorded_yes(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "text", n=1)
    t = post.read_text().replace("Guest: none", "Guest: Jane Doe").replace("Guest consent: n/a", "Guest consent: pending")
    post.write_text(t)
    review(a)
    q = next(x for x in li_jobs.owner_questions(a) if x["id"].startswith("LQ-guest-"))
    assert q["choices"] == ["yes", "no"] and q["id"] == permissions.guest_qid("Jane Doe")
    with pytest.raises(ValueError):
        li_jobs.answer_question(a, q["id"], "yes, once her PR team checks")
    assert not permissions.guest_granted(a.ig, "Jane Doe")
    li_jobs.answer_question(a, q["id"], "yes")
    assert permissions.guest_granted(a.ig, "jane doe")
    post.write_text(t.replace("Guest consent: pending", "Guest consent: yes").replace("Mentions: none", "Mentions: Acme=555")
                    .replace("Most teams blame", "@[Acme](urn:li:organization:555) teams blame"))
    review(a)
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False)
    assert not r.ok and "LQ-org-555" in r.reason            # the Page itself is asked for too (V3 LI-M2)
    li_jobs.answer_question(a, "LQ-org-555", "yes")
    assert publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False).ok


def test_an_unrecorded_guest_yes_in_the_file_is_not_enough(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "text")
    post.write_text(post.read_text().replace("Guest: none", "Guest: Bob Roe").replace("Guest consent: n/a", "Guest consent: yes"))
    review(a)
    approve_all(a)
    r = publisher.prepare(a.ig, post, None, runner.now_ist(T), dry=True, strict_media=False)
    assert not r.ok and "LQ-guest-" in r.reason


def test_agents_cannot_answer_and_the_files_are_protected(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        li_jobs.answer_question(a, "LQ-guest-00000000", "yes")
    from smm_core import runner as r
    prot = r.protected(a)
    assert "board/li_host_yes.csv" in prot and "board/li_guest_permissions.csv" in prot
