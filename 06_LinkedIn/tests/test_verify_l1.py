"""Regressions from the independent check, LinkedIn round 1 (V3_C LI-1..LI-8)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import PROFILE, make_account
from helpers import activate_test_profile, example
from litest import approve_all, host_answers, pack_post
from li import li_jobs, permissions, post_check
from smm_core import approval, fileio, publisher, runner

TEAM = Path(__file__).resolve().parents[1]


def host_is_not_owner(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["host_approves"] = "host"
    return make_account(tmp_path, prof=prof)


def test_li1_an_expired_host_yes_is_asked_again_and_shown_in_to_do(tmp_path):
    a = host_is_not_owner(tmp_path)
    post = pack_post(a, "text")
    approve_all(a, "2026-12-29T10:00:00+00:00")
    t0 = runner.now_ist("2026-12-29T10:30:00+00:00")
    assert any("waits for the host's own yes" in x or "LQ-host-" in x for x in li_jobs.gate_lines(a, t0))
    q = next(x for x in li_jobs.owner_questions(a, t0) if x["id"].startswith("LQ-host-"))
    host_answers(a, q["id"], "yes", now=t0)
    sha = approval.file_hash(post)
    assert permissions.host_state(a.ig, sha, t0) == "yes" and not li_jobs.gate_lines(a, t0)
    later = runner.now_ist("2026-12-31T11:00:00+00:00")                       # his yes ran out (48 h); the owner says yes again
    approval.decide(a.ig, approval.make_id("post", sha), "yes", by="owner: yes again", now=later)
    assert permissions.host_state(a.ig, sha, later) == "expired"
    assert not publisher.prepare(a.ig, post, None, later, dry=True, strict_media=False).ok
    q2 = [x for x in li_jobs.owner_questions(a, later) if x["id"] == q["id"]]
    assert q2 and "ran out" in q2[0]["text"]                                  # asked again, never silently stuck
    assert any("expired" in x for x in li_jobs.gate_lines(a, later))
    host_answers(a, q["id"], "yes", now=later)
    assert publisher.prepare(a.ig, post, None, later, dry=True, strict_media=False).ok


def test_li1_a_host_no_is_shown_and_not_asked_again(tmp_path):
    a = host_is_not_owner(tmp_path)
    pack_post(a, "text")
    approve_all(a)
    t = runner.now_ist("2026-12-29T10:30:00+00:00")
    q = next(x for x in li_jobs.owner_questions(a, t) if x["id"].startswith("LQ-host-"))
    host_answers(a, q["id"], "no", now=t)
    assert not [x for x in li_jobs.owner_questions(a, t) if x["id"] == q["id"]]
    assert any("said no" in x for x in li_jobs.gate_lines(a, t))


def test_li2_comment_scopes_accept_both_names_and_name_what_is_missing():
    sys.path.insert(0, str(TEAM / "tools"))
    import li_token
    assert li_token.missing("page", ["w_organization_social", "r_organization_social_feed", "w_organization_social_feed", "rw_organization_admin"]) == []
    assert li_token.missing("page", ["w_organization_social", "r_organization_social", "rw_organization_admin"]) == []
    m = li_token.missing("page", ["w_organization_social", "rw_organization_admin"])
    assert any("r_organization_social_feed" in x and "reading Page comments" in x for x in m)
    assert li_token.missing("host", ["w_member_social"]) == []
    assert li_token.missing("host", ["openid"])[0].startswith("w_member_social for posts")
    jobs = {j["id"]: j for j in json.loads((TEAM / "team" / "jobs.json").read_text())["jobs"]}
    assert jobs["token-check"]["every_hours"] == 24


def test_li2_missing_scopes_reach_cue_to_do(tmp_path):
    a = make_account(tmp_path)
    fileio.atomic_write_json(a.ig / "board" / "li_token.json", {"page": {"missing_scopes": ["r_organization_social_feed (or r_organization_social) for reading Page comments"]}})
    assert any("PAGE token is missing permissions" in x and "reading Page comments" in x for x in li_jobs.owner_todo(a))


def test_li3_host_name_tags_never_count_against_the_cap(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["hosts"] = [{"name": "Alex Rivera", "keywords": ["Alex Rivera", "Alex"], "hashtags": ["#AlexRivera", "#AlexR", "#Rivera"]}]
    activate_test_profile(tmp_path, prof)
    t = example("LI-14-host-text-posts/good_text.md").replace("#CustomerOnboarding #AlexRivera #AlexR #Rivera", "#CustomerOnboarding #Churn #AlexRivera #AlexR #Rivera")
    assert post_check.check(t, None) == [], post_check.check(t, None)
    many = json.loads(json.dumps(prof))
    many["hosts"][0]["hashtags"] = ["#A1", "#A2", "#A3", "#A4", "#A5"]
    activate_test_profile(tmp_path / "m", many)
    t2 = example("LI-14-host-text-posts/good_text.md")
    assert post_check.check(t2, None) == [] and any("host name tags" in w for w in post_check.warnings(t2))


def test_li5_the_owners_drop_is_owner_dropped_not_a_refusal(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "newsletter")
    approve_all(a, "2027-01-10T17:00:00+00:00")
    from li import hand
    hand.due(a.root, a.name, None, runner.now_ist("2027-01-10T18:00:00+00:00"))
    w = hand.waiting(a.ig)[0]
    li_jobs.answer_question(a, w["qid"], "drop")
    assert fileio.read_rows(a.ig / "board" / "published.csv")[-1]["mode"] == "owner_dropped"
    assert publisher.already_sent(a.ig, approval.file_hash(post))


def test_li6_niche_acronyms_come_from_the_pack(tmp_path):
    from li import post_check as pc
    assert "KYC" not in pc.ACRONYM_OK and "GGR" not in pc.ACRONYM_OK
    prof = json.loads(json.dumps(PROFILE))
    prof["niche_pack"] = "igaming"
    activate_test_profile(tmp_path, prof)
    t = example("LI-14-host-text-posts/good_text.md").replace("The fix took", "KYC checks slowed GGRS. The fix took")
    assert not any("ALL CAPS" in w and "KYC" in w for w in pc.warnings(t))
    activate_test_profile(tmp_path / "d")
    assert any("ALL CAPS" in w for w in pc.warnings(t))


def test_li7_tools_name_the_agents_that_run_their_skills():
    import build_team_docs
    r, js, tools = build_team_docs.load()
    owner = {a["skill"]: a["agent"] for a in r["agents"].values()}
    for t in tools["tools"] + tools["jobs"]:
        for s in t["used_by"]["skills"]:
            if t.get("kind") == "login" and owner[s] == "li-manager":
                continue
            assert owner[s] in t["used_by"]["agents"] or owner[s] == "li-manager", (t["id"], s, owner[s])


def test_li4_li8_the_docs_say_the_real_run_time_and_the_unofficial_limit():
    pj = json.loads((TEAM / "platform.json").read_text())
    assert "next hour's tick" in pj["coordination"]["slots"]
    assert "earliest" in json.loads((TEAM / "team" / "jobs.json").read_text())["note"].lower()
    assert "not in the docs" in (TEAM / "rules" / "PLATFORM_FACTS.md").read_text()
    _ = (os, subprocess, pytest)
