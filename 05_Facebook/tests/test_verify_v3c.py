"""V3 part C regression tests: Collab refusals retried and shown, the 24 h cap counted once, a host story can pass,
checking/held posts count against the ramp, owner decisions take one exact word only."""
from datetime import timedelta

import pytest

from conftest import make_account
from fake_graph import FakeGraph
from fbtest import approve_all
from fb import collab, fb_jobs, post_check, sender
from smm_core import fileio, profile
from test_collab import GUEST_PAGE, T, collab_post, live


@pytest.fixture
def g(monkeypatch):
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.setenv("FB_GRAPH_SCHEME", "http")
    f = FakeGraph()
    yield f
    f.close()


def _granted(tmp_path, g):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(g.env_lines())
    f = collab_post(a)
    approve_all(a)
    live(a, f)
    collab.record(a.ig, GUEST_PAGE, "Jane Doe", "granted", "owner", "yes", T)
    return a


def test_c2_a_refused_invite_is_retried_within_the_limit_and_shown_to_the_owner(tmp_path, g):
    a = _granted(tmp_path, g)
    path = "/77788899900/collaborators"
    g.fail[path] = {"error": {"message": "(#100) target not eligible", "code": 100}, "times": 2, "http": 400}
    r = collab.send_due(a.root, a.name, now=T)
    assert r["sent"] == 0
    assert collab.due(a.ig, T), "a clean refusal after 'sending' must be retried"
    todo = collab.stuck(a.ig, T)
    assert any("refused the invite 1 time" in x for x in todo), todo
    assert any("Collab" in x for x in fb_jobs.owner_todo(a))
    collab.send_due(a.root, a.name, now=T + timedelta(minutes=5))
    r = collab.send_due(a.root, a.name, now=T + timedelta(minutes=10))
    assert r["sent"] == 1 and not collab.stuck(a.ig, T)


def test_c2_three_refusals_stop_and_stay_in_to_do(tmp_path, g):
    a = _granted(tmp_path, g)
    g.fail["/77788899900/collaborators"] = {"error": {"message": "(#100) no", "code": 100}, "times": 9, "http": 400}
    for m in range(5):
        collab.send_due(a.root, a.name, now=T + timedelta(minutes=m))
    n = len([c for c in g.calls if c["path"].endswith("collaborators")])
    assert n == 3 and not collab.due(a.ig, T)
    assert any("no more tries" in x for x in collab.stuck(a.ig, T))


def test_c3_the_24h_cap_counts_each_invite_once_and_counts_maybe_sent(tmp_path):
    a = make_account(tmp_path)
    for i in range(4):
        collab._log(a.ig, {"time": T.isoformat(), "post": f"p{i}", "sha256": f"s{i}", "video_id": "v", "page_id": "1", "status": "sent", "note": ""})
    collab._log(a.ig, {"time": T.isoformat(), "post": "p9", "sha256": "s9", "video_id": "v", "page_id": "1", "status": "unsure", "note": ""})
    collab._log(a.ig, {"time": T.isoformat(), "post": "p8", "sha256": "s8", "video_id": "v", "page_id": "1", "status": "sending", "note": ""})
    assert collab.sent_24h(a.ig, T + timedelta(minutes=1)) == 6
    assert collab.sent_24h(a.ig, T + timedelta(hours=25)) == 0


def test_c6_a_host_story_needs_only_the_keywords(tmp_path):
    make_account(tmp_path)
    text = ("# FB post 1 — 2026-W53\nKind: story\nMedia: ep1_story1.mp4\nCover: none\nAI media: no\nTalent: host\nGuest: none\n"
            "Guest consent: n/a\nCollab invite: no\nCollab page: none\nLink: none\nBackground: none\nRegion: all\n"
            "Crosspost of: none\nEpisode: ep1\n\n## Keywords\n" + ", ".join(profile.host_keywords(profile.current())) + ", behind the episode\n")
    assert not [p for p in post_check.check(text) if "host name" in p], post_check.check(text)
    bad = text.replace(", ".join(profile.host_keywords(profile.current())), "behind")
    assert any("host name keywords missing" in p for p in post_check.check(bad))


@pytest.mark.parametrize("status", ["checking", "held"])
def test_c7_checking_and_held_posts_count_against_the_ramp(tmp_path, status):
    a = make_account(tmp_path)
    day = T.astimezone(profile.TZ).date()
    for i in range(3):
        fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": T.isoformat(), "path": f"pack/x{i}.md", "sha256": f"s{i}",
                                                                 "kind": "text", "scheduled_at": T.isoformat(timespec="minutes"),
                                                                 "status": status})
    assert post_check.day_used(a.ig, day, "feed") == 3


@pytest.mark.parametrize("words", ["yes, if he agrees", "yes once he confirms", "haan", "ok", "Yes, Jane confirmed", "y"])
def test_c4_a_conditional_or_any_sentence_never_grants(words):
    assert not fb_jobs.plain_yes(words)
    assert fb_jobs.exact(words, fb_jobs.YES_NO) == ""


def test_engine_refuses_a_decision_that_is_not_one_exact_choice(tmp_path, monkeypatch):
    from smm_core import questions
    a = make_account(tmp_path)
    monkeypatch.setattr(questions, "open_questions", lambda acc: [{"id": "FQ-x", "text": "?", "choices": ["yes", "no"]}])
    called = []
    monkeypatch.setattr(questions, "hooks", lambda: type("H", (), {"answer_question": staticmethod(lambda *x: called.append(x) or "ok")}))
    rc, out = questions.done(a.name, "FQ-x", "yes, if he agrees")
    assert rc == 1 and not called and "exactly one word" in out
    rc, _ = questions.done(a.name, "FQ-x", "")
    assert rc == 1 and not called
    rc, _ = questions.done(a.name, "FQ-x", " YES ")
    assert rc == 0 and called


def test_r4_every_owner_question_and_to_do_names_only_words_its_gate_accepts(tmp_path, g):
    """V3 R4: a decision question's text names its exact words; a To do line that tells him to run `smm.cue done <id> X`
    names an X the gate accepts (FQ-autoshare once said "yes, off", which the gate refused)."""
    import json
    import re
    from conftest import PROFILE
    p = json.loads(json.dumps(PROFILE))
    p["platforms"]["instagram"]["enabled"] = True
    a = make_account(tmp_path, prof=p)
    (a.dir / ".env").write_text(g.env_lines())
    f = collab_post(a)
    approve_all(a)
    live(a, f)
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": T.isoformat(), "path": "pack/x.md", "sha256": "cd" * 32,
                                                             "kind": "text", "status": "held", "note": "owner decides"})
    qs = fb_jobs.owner_questions(a, T)
    kinds = {q["id"][:8] for q in qs}
    assert {"FQ-autos", "FQ-send-"} <= kinds and any(q["id"].startswith("FQ-") and "choices" in q for q in qs)
    choices = {q["id"]: q["choices"] for q in qs}
    for q in qs:
        assert q.get("choices"), q["id"]                      # every Facebook question is a decision
        for w in q["choices"]:
            assert re.search(rf"\b{w}\b", q["text"]), (q["id"], w, q["text"])
    for line in fb_jobs.owner_todo(a):
        for m in re.finditer(r"smm\.cue done --account \S+ (\S+) (\"[^\"]*\"|\S+)", line):
            qid, word = m.group(1), m.group(2).strip("\"'.,;")
            assert qid in choices and word in choices[qid], (line, qid, word)


def test_r5_research_check_gates_the_audience_question_list(tmp_path):
    """V3 R5-10: the de-identified question file is checked by the runner's own checker (research_check), not only by
    the agent's prompt."""
    import subprocess
    import sys
    from pathlib import Path
    a = make_account(tmp_path)
    (a.ig / "community").mkdir(parents=True, exist_ok=True)
    (a.ig / "community" / "comments_new.csv").write_text("comment_id,media_id,text,timestamp\n"
                                                        "1234567,m1,how do you keep new players in the first week of the month,2026-12-29T10:00:00+0000\n")
    r = a.ig / "research"
    r.mkdir(parents=True, exist_ok=True)
    q = r / "FB_audience_questions_2026-12-29.md"
    q.write_text("# Audience questions\n- how do you keep new players in the first week of the month (comment 1234567) @someone\n")
    tool = Path(__file__).resolve().parents[1] / "tools" / "research_check.py"
    out = subprocess.run([sys.executable, str(tool), "--file", str(q), "--root", str(a.root), "--account", a.name],
                         capture_output=True, text=True)
    assert out.returncode != 0 and "collected comment or message id" in out.stdout and "@handle" in out.stdout and "8+ words" in out.stdout, out.stdout
    assert "1234567" not in out.stdout and "12345" not in out.stdout                # V3 R6-4: no id fragment is printed
    rf = r / "FB_research_2026-12-29.md"                                            # the researcher's own file: a WARN and
    rf.write_text("# x\n")                                                         # a NEED for fb-community, never its FAIL
    out2 = subprocess.run([sys.executable, str(tool), "--file", str(rf), "--root", str(a.root), "--account", a.name],
                          capture_output=True, text=True)
    assert "WARN FB_audience_questions_2026-12-29.md" in out2.stdout and "NEED fb-community" in out2.stdout, out2.stdout
    q.write_text("# Audience questions\n- How do operators keep players in week one? (comment)\n")
    out = subprocess.run([sys.executable, str(tool), "--file", str(q), "--root", str(a.root), "--account", a.name],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout


def test_r5_owner_resend_is_not_blocked_by_the_refusal_cap(tmp_path):
    """V3 R5-3: two clean refusals, then a lost answer, then the owner's resend: his resend is its own counter."""
    a = make_account(tmp_path)
    sha = "ef" * 32
    for st, note in (("failed", "HTTP 400 a"), ("failed", "HTTP 400 b"), ("unsure", "x"), ("held", "owner decides"),
                     ("failed", "owner (owner-chat): resend")):
        fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": T.isoformat(), "path": "pack/x.md", "sha256": sha,
                                                                 "kind": "text", "status": st, "note": note})
    assert sender.failures(a.ig, sha) == 0


def test_r7_fb_checks_use_the_shared_taken_list(tmp_path):
    """V3 R7-2: the FB ramp day count, the link allowance and the ramp start count lost and owner_posted posts."""
    import inspect
    from smm_core import modes
    from fb import ramp
    assert set(modes.TAKEN) <= set(post_check.LIVE)
    for fn in (post_check.links_used, ramp.start):
        assert "modes.taken" in inspect.getsource(fn), fn.__name__
    a = make_account(tmp_path)
    day = T.astimezone(profile.TZ).date()
    for i, m in enumerate(("lost", "owner_posted", "held")):
        fileio.append_row(a.ig / "board" / "published.csv", ["time", "path", "sha256", "mode", "scheduled_at", "postiz_post_id", "note"],
                          {"time": T.isoformat(), "path": f"pack/x{i}.md", "sha256": f"s{i}", "mode": m,
                           "scheduled_at": T.isoformat(timespec="minutes"), "postiz_post_id": "", "note": ""})
    assert post_check.day_used(a.ig, day, "feed") == 3


def test_r8_first_send_lookup_skips_another_versions_post(tmp_path):
    """V3 R8-3: a post with the same caption that another version already made is not 'this one, found'."""
    import inspect
    assert "exclude=others" in inspect.getsource(sender.send_due)
    assert "exclude" in inspect.signature(sender.lookup).parameters


def test_r8_the_owners_resend_holds_the_version_he_chose(tmp_path):
    """V3 R8-L1: after his exact resend, the held version is 'taken' (owner_resend) until its one attempt ends, so a
    same-media rewrite is never offered in its place."""
    from smm_core import modes
    a = make_account(tmp_path)
    sha = "ab" * 32
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": T.isoformat(), "path": "pack/x.md", "sha256": sha,
                                                             "kind": "text", "status": "held", "note": "owner decides"})
    assert sender.owner_decides(a.ig, sha, "resend", "owner") == "resend"
    last = sender.latest(a.ig)[sha]
    assert last["status"] == "owner_resend" and modes.taken(last)
    pub = fileio.read_rows(a.ig / "board" / "published.csv")[-1]
    assert pub["mode"] == "owner_resend" and modes.taken(pub)
    assert sender.failures(a.ig, sha) == 0
