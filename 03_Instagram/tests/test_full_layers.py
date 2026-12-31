"""Regressions from the full 5-layer test of v0.18 (30 Dec 2026)."""
from smm import runner
from test_runner import full_setup


def test_collect_facts_without_network_is_a_wait_not_a_loop(tmp_path, monkeypatch):
    """L3: with no network (the Mac just woke, Wi-Fi not up) ig_collect.py said 'BLOCKED: D03/D02 profile read failed:
    network ...': the runner read BLOCKED as a py_error, retried, blocked and after 3 such mornings froze collect-facts as
    a loop. A network failure is now RETRY (a NEED-wait, next tick tries again)."""
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setenv("SMM_OFFLINE", "1")
    a = runner.Account("demo", tmp_path)
    now = runner.now_ist("2026-12-28T10:05:00+05:30")
    runner.start(a, now)
    full_setup(a)
    job = next(j for j in runner.jobs() if j["id"] == "collect-facts")
    ok, kind, note = runner.run_py(job, a, False, now)
    assert not ok and kind == "need" and "RETRY" in note, (kind, note)


def test_a_news_feed_on_a_logged_in_site_is_never_fetched(monkeypatch):
    """L5 (D-30): Python fetches only official APIs from Instagram/Facebook/LinkedIn; an owner's feed URL on one of those
    sites (or lnkd.in, archives of them...) is refused before any request."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import collectors
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.delenv("HIVE_OFFLINE", raising=False)
    called = []
    monkeypatch.setattr(collectors, "_open", lambda *a, **k: called.append(a) or (_ for _ in ()).throw(OSError("x")))
    items, notes = collectors.rss(["https://www.linkedin.com/feed/rss", "https://m.facebook.com/page/rss", "https://lnkd.in/abc",
                                   "https://www.instagram.com/x/feed"])
    assert not called and len([n for n in notes if "refused" in n]) == 4
    collectors.rss(["https://example.org/feed.xml"])
    assert len(called) == 1                                  # an ordinary feed is still read


import pytest  # noqa: E402
from pathlib import Path  # noqa: E402

from test_postiz import NOW, acc, approve, pz  # noqa: E402,F401
import test_runner as T  # noqa: E402


@pytest.mark.parametrize("word,vanish", [("found", False), ("posted", True), ("resend", True), ("drop", True)])
def test_l4_a_tick_killed_mid_create_never_doubles_and_the_owner_decides(acc, pz, word, vanish, monkeypatch):  # noqa: F811
    """L4 fault injection: the real hourly tick (`smm.cue tick`, no --fake, a separate process) is killed with SIGKILL
    while Postiz is storing the create (the answer never arrives). The next ticks never create it again by themselves;
    the post is found in Postiz (same caption and slot) or held for the owner, and only his exact 'resend' makes one
    more create."""
    import os
    import signal
    import subprocess
    import sys
    from smm import runner
    from smm_core import questions
    T._post(acc, n=1)
    approve(acc)
    pz.hang_after_store = 20
    monkeypatch.setenv("SMM_OFFLINE", "1")                     # the platform APIs are offline; Postiz (local) is not
    env = dict(os.environ, SMM_ROOT=str(acc.root), PATH="/usr/bin:/bin")               # no claude: only Python jobs run
    proc = subprocess.Popen([sys.executable, "-m", "smm.runner", "tick", "--account", acc.name, "--now", NOW],
                            cwd=str(Path(__file__).resolve().parents[1]), env=env, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True)
    assert pz.stored.wait(60), "the tick never reached Postiz"
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait()
    pz.hang_after_store = 0
    assert pz.creates() == 1
    if vanish:
        pz.posts.clear()                   # Postiz does not show it (yet): a clean empty lookup is never "not there"
    for h in range(11, 24):
        runner.tick(acc, runner.now_ist(f"2026-12-21T{h}:05:00+05:30"), fake=False)
        assert pz.creates() == 1, h                                    # never again by itself
    q = [x for x in questions.open_questions(acc.name) if x["id"].startswith("PQ-send-")]
    assert bool(q) == vanish, q
    if q:                                                              # held for the owner: his exact word decides
        assert questions.done(acc.name, q[0]["id"], "yes please")[0] == 1
        assert questions.done(acc.name, q[0]["id"], word)[0] == 0
        for h in (0, 1, 2):
            runner.tick(acc, runner.now_ist(f"2026-12-22T{h + 9:02d}:05:00+05:30"), fake=False)
        assert pz.creates() == (2 if word == "resend" else 1)


def test_v3_a_a_feed_that_redirects_to_a_logged_in_site_is_refused_at_the_hop(monkeypatch):
    """V3 final F-L3: only the first URL was checked; urllib followed a 302 to www.linkedin.com."""
    import sys
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import collectors

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", "https://www.linkedin.com/company/x/feed")
            self.end_headers()
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.delenv("SMM_OFFLINE", raising=False)
    monkeypatch.delenv("HIVE_OFFLINE", raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    items, notes = collectors.rss([f"http://127.0.0.1:{srv.server_address[1]}/feed.xml"])
    srv.shutdown()
    assert not items and notes and "feed down" in notes[0]
    h = collectors._NoBlockedRedirect()
    import urllib.error
    import urllib.request
    with pytest.raises(urllib.error.URLError, match="logged-in site"):
        h.redirect_request(urllib.request.Request("http://x.test/f"), None, 302, "Found", {}, "https://lnkd.in/abc")


# ---------- full system round 2, check B ----------

def test_r2b_the_tick_sends_when_it_runs_under_claude_code(tmp_path, monkeypatch):
    """Round 2 B HIGH: runner._postiz gave the sender no runner token, so a tick run from a Claude Code session (CUE's
    chat, headless Claude Code, the cloud: CLAUDECODE set and a claude among its parents) had every send refused and the
    yeses expired. Every runner path passes sendguard.runner_env(); a sender reached through the runner is allowed."""
    import os
    import subprocess
    import sys
    from pathlib import Path
    from smm_core import approval, sendguard
    eng = Path(__file__).resolve().parents[2] / "02_Common_Teams" / "engine"
    fake = tmp_path / "bin" / "claude"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\n\"$@\"\n")
    fake.chmod(0o755)
    e = {k: v for k, v in os.environ.items() if k not in ("SMM_RUNNER_TOKEN", "SMM_RUNNER_PY", "SMM_AGENT_RUN")}
    e.update(PYTHONPATH=str(eng), CLAUDECODE="1")
    check = "from smm_core import sendguard; print('WHY=' + sendguard.why_refused())"
    tick = ("import subprocess, sys; from smm_core import sendguard;"
            "r = subprocess.run([sys.executable, '-c', %r], env=sendguard.runner_env(), capture_output=True, text=True);"
            "print(r.stdout)") % check
    for shape in ([str(fake), sys.executable, "-c", tick], [sys.executable, "-c", tick]):     # under claude / cron-like
        p = subprocess.run(shape, env=e, capture_output=True, text=True, timeout=60)
        assert "WHY=\n" in p.stdout, (shape[0], p.stdout + p.stderr)
    for shape in ([str(fake), sys.executable, "-c", check], [sys.executable, "-c", check]):  # CUE's shell calling it
        p = subprocess.run(shape, env=dict(e, SMM_RUNNER_PY="1"), capture_output=True, text=True, timeout=60)
        assert "WHY=\n" not in p.stdout and "WHY=" in p.stdout, (shape[0], p.stdout + p.stderr)
    src = (eng / "smm_core" / "runner.py").read_text()
    assert src.count("sendguard.runner_env()") >= 2 and "os.environ.items() if k not in (\"SMM_AGENT_RUN\"" not in src
    assert approval and sendguard


def test_r2b_a_refused_send_is_never_silent(tmp_path, monkeypatch):
    from smm import runner
    from smm_core.messages import M
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    out = "REFUSED: send from a Claude Code session (CUE's chat): senders run only in the hourly tick (D-20)"
    why = runner.guard_refused(a, "publish", out)
    assert why and (a.board / runner.SEND_REFUSED).exists()
    rep = runner.report(a, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert "send_refused" in (a.board / "errors.csv").read_text()
    assert M("runner.send_refused_todo", p0="x", p1="publish", p2=why[:160]).split("(publish)")[0][:12] in rep
    assert "publish" in rep and why[:40] in rep
    assert "board/send_refused.json" in runner.PROTECTED
    assert runner.guard_refused(a, "publish", "HTTP 500 Postiz") == ""





def test_r2b_publish_due_under_claudecode_reaches_postiz(acc, pz, monkeypatch):  # noqa: F811
    """The real send path, as the main deploy runs it: CLAUDECODE set in the tick's environment (and this test process
    itself runs under a Claude Code process): the post is created in (fake) Postiz, nothing refused."""
    import test_postiz as TP
    import test_runner as T
    from smm import runner
    T._post(acc, n=1)
    TP.approve(acc, 1, "2026-12-21T09:00:00+05:30")
    monkeypatch.setenv("CLAUDECODE", "1")
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert ok and pz.creates() == 1 and "REFUSED" not in note, note
    assert not (acc.board / runner.SEND_REFUSED).exists()


def test_r2b_a_sender_refused_on_the_real_path_is_reported(acc, pz, monkeypatch):  # noqa: F811
    """Without the runner's token (the round-2 B bug) the send is refused; it is now a NEED with the reason, a
    send_refused record and a To do line, never a yes quietly running out."""
    import os
    import test_postiz as TP
    import test_runner as T
    from smm import runner
    from smm_core import sendguard
    T._post(acc, n=1)
    TP.approve(acc, 1, "2026-12-21T09:00:00+05:30")
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setattr(sendguard, "runner_env", lambda env=None: {k: v for k, v in os.environ.items() if k != "SMM_RUNNER_TOKEN"})
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert not ok and kind == "need" and "guard" in note and pz.creates() == 0, note
    assert (acc.board / runner.SEND_REFUSED).exists()
    assert "Send" in runner.report(acc, runner.now_ist("2026-12-21T10:05:00+05:30")).split("## ")[2]


def test_r2b_a_slot_the_system_moves_keeps_the_yes_up_to_14_days(acc, pz, monkeypatch):  # noqa: F811
    """Round 2 B MEDIUM: a later slot chosen by the system (LinkedIn cadence, a full day, a wake) made the yes run out
    before it: 'held; offered again'. The same version now keeps the owner's yes, carried by a signed system row to the
    new slot + 1 h, up to 14 days after his yes; past that it is asked again in the next pack BEFORE it runs out."""
    from datetime import timedelta
    import test_postiz as TP
    import test_runner as T
    from smm import approval, publisher, runner
    T._post(acc, n=1)
    TP.approve(acc, 1, "2026-12-21T09:00:00+05:30")
    now = runner.now_ist("2026-12-21T10:00:00+05:30")
    yes = approval.approved(acc.ig, "post", now)[0]
    later = now + timedelta(days=5)
    monkeypatch.setattr(publisher, "next_slot", lambda *a, **k: later)
    post = acc.ig / yes["path"]
    r = publisher.prepare(acc.ig, post, "igaming", now, dry=True)
    assert r.ok or "just-in-time" in r.reason, r.reason
    last = approval.latest(acc.ig, yes["sha256"])
    assert last["by"] == approval.SYSTEM_BY and approval.valid_yes(acc.ig, yes["sha256"], later - timedelta(minutes=5))
    assert approval.owner_yes_at(last) == approval.owner_yes_at(yes)
    too_late = now + timedelta(days=20)
    assert approval.carry_yes(acc.ig, last, too_late, now) is None              # past 14 days: no carry
    monkeypatch.setattr(publisher, "planned_slot", lambda *a, **k: too_late)
    near = later - timedelta(hours=10)                                             # inside the last 36 h of the yes
    assert any(i["sha256"] == yes["sha256"] for i in approval.pending(acc.ig, "igaming", near))   # asked again in time
    assert not any(i["sha256"] == yes["sha256"] for i in approval.pending(acc.ig, "igaming", now))
    other = dict(yes, sha256="f" * 64)
    assert approval.carry_yes(acc.ig, other, later, now) is None                  # another version: never carried


# ---------- full system round 3, check B ----------

def test_r3b_a_stopped_send_is_found_by_the_text_that_was_sent(acc, pz, monkeypatch):  # noqa: F811
    """Round 3 B R3-H2: reconcile looked for the post's '## Caption' section, but FB/YT/LI send caption + hashtags
    (+ link): a post Postiz had stored was logged 'lost: nothing at our slot' and the owner was told resend was safe.
    The 'sending' row now keeps a key of the text actually sent, and reconcile matches on it."""
    import json
    from smm_core import postiz_publish as pp
    from smm import runner
    T._post(acc, n=1)
    sent_text = "Fixture caption\n\n#CustomerOnboarding #Extra"
    sha = "ab" * 32
    rel = "accounts/demo/instagram/pack/2026-W52/post_1.md"
    slot = "2026-12-21T11:00+05:30"
    pp.append_csv(acc.board / "postiz_log.csv", pp.LOG_FIELDS, {"time": "x", "file": rel, "sha256": sha, "platform": "instagram",
                                                               "channel": "ig-ch-1", "postiz_post_id": "", "scheduled_at": slot,
                                                               "mode": "sending", "note": "content:" + pp.content_key(sent_text)})
    pz.posts["p9"] = {"id": "p9", "content": sent_text, "publishDate": "2026-12-21T05:30:00.000Z", "state": "QUEUE",
                      "integration": {"id": "ig-ch-1"}}
    monkeypatch.setenv("SMM_ROOT", str(acc.root))
    rc, out = runner._postiz(acc, "reconcile", now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    states = [json.loads(x) for x in out.splitlines() if x.startswith("{") and "state" in x]
    assert states and states[-1]["state"] == "queued" and states[-1]["post_id"] == "p9", out
    pz.posts["p9"]["content"] = "another post"                     # a different text at our slot is not ours
    pp.append_csv(acc.board / "postiz_log.csv", pp.LOG_FIELDS, {"time": "y", "file": rel, "sha256": "cd" * 32, "platform": "instagram",
                                                               "channel": "ig-ch-1", "postiz_post_id": "", "scheduled_at": slot,
                                                               "mode": "sending", "note": "content:" + pp.content_key(sent_text)})
    rc, out = runner._postiz(acc, "reconcile", now=runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert '"state": "not_sent"' in out, out


def test_r3b_a_version_that_never_started_a_create_is_never_matched_by_caption(acc, pz):  # noqa: F811
    """R3-M1: a post whose media was never uploaded was recorded 'published' because another post had its caption."""
    from smm_core import postiz_publish as pp
    pz.posts["p1"] = {"id": "p1", "content": "Same caption", "publishDate": "2026-12-21T05:30:00.000Z", "state": "QUEUE",
                      "integration": {"id": "ig-ch-1"}, "image": [{"path": "https://x/other.png"}]}
    cl = pp.Client(pz.url, pz.key)
    assert pp.find_by_caption(cl, "ig-ch-1", "Same caption", set(), set(), has_media=True) is None
    assert pp.find_by_caption(cl, "ig-ch-1", "Same caption", set(), set(), has_media=False)["id"] == "p1"


def test_r3b_every_approved_post_whose_yes_ran_out_is_told_after_72_hours_and_in_the_update(acc, pz):  # noqa: F811
    """R3-H1: an expired approved post left every report once its pack was first listed more than 72 h before (a yes
    now lasts to its slot or up to 14 days). It is now one To do line per post for 7 days, and the daily update gets a
    Python-written section listing them."""
    from smm import runner
    from smm_core import approval
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    row = approval.rows(acc.ig)[-1]
    later = runner.now_ist("2026-12-27T10:00:00+05:30")                       # 6 days later, never sent
    assert row["id"] in [r["id"] for r in runner.expired_unsent(acc, later)]
    rep = runner.report(acc, later)
    assert row["id"] in rep and row["path"] in rep
    upd = acc.ig / "board" / "updates" / "2026-12-27.md"
    upd.parent.mkdir(parents=True, exist_ok=True)
    upd.write_text("# Update\n")
    runner.note_expired_in_update(acc, ["board/updates/2026-12-27.md"], later)
    assert row["id"] in upd.read_text()


def test_r3b_the_approvals_list_shows_each_posts_own_slot(acc, pz):  # noqa: F811
    """R3-L1: every post of a pack showed the same slot; the yes rows plan one slot each."""
    import subprocess
    import sys
    import os
    for n in (1, 2, 3):
        T._post(acc, n=n)
    p = subprocess.run([sys.executable, "-m", "smm.approve", "--account", "demo", "list", "--now", "2026-12-21T09:00:00+05:30"],
                       cwd=Path(__file__).resolve().parents[1], env=dict(os.environ, SMM_ROOT=str(acc.root)), capture_output=True, text=True)
    slots = [ln.split("slot:")[1].strip() for ln in p.stdout.splitlines() if "slot:" in ln]
    assert len(slots) == 3 and len(set(slots)) == 3, p.stdout + p.stderr


def test_r3b_no_stuck_alarm_when_the_input_job_has_nothing_to_do(acc, pz):  # noqa: F811
    """R3-L3: 'pack: waiting for packaging for 220 hours (the chain is stuck)' while packaging was settled with nothing
    to do (no new edit)."""
    from smm import runner
    from smm_core.messages import M
    now = runner.now_ist("2026-12-24T10:00:00+05:30")
    s = acc.state()
    s["jobs"]["pack"] = dict(s["jobs"].get("pack", {}), waiting="waiting for packaging", waiting_since="2026-12-21T10:00:00+05:30")
    s["jobs"]["packaging"] = dict(s["jobs"].get("packaging", {}), settled_why="nothing to do (NEW_EDITED_MEDIA)")
    acc.save(s)
    stuck = M("runner.0c6e80f4", p0="pack", p1=72, p2="waiting for packaging")
    assert stuck not in runner.report(acc, now)
    s["jobs"]["packaging"]["settled_why"] = ""
    acc.save(s)
    assert stuck in runner.report(acc, now)
