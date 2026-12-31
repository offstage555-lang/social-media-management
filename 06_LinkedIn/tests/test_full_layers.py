"""Regressions from the full 5-layer test of v0.18 (30 Dec 2026)."""
import os
import subprocess
import sys

from litest import HOST_PIN
from li import permissions
from test_verify_a1 import TEAM, _host_mode


def test_l5_the_host_pin_answer_cannot_be_piped(tmp_path):
    """L5 (LD-03): set-pin refused a piped PIN but `answer` read it from a pipe, so a script (or CUE, if the host ever
    typed his PIN in chat) could record the host's own yes. Both now need the host's own terminal."""
    a, post, q = _host_mode(tmp_path)
    permissions.set_pin(a.ig, HOST_PIN)
    env = {k: v for k, v in os.environ.items() if k != "SMM_AGENT_RUN"}
    env["SMM_ROOT"] = str(a.root)
    r = subprocess.run([sys.executable, str(TEAM / "tools" / "li_host_yes.py"), "--account", a.name, "answer", q["id"], "yes"],
                       capture_output=True, text=True, env=env, input=HOST_PIN + "\n")
    assert r.returncode == 2 and "REFUSED" in r.stdout, r.stdout + r.stderr
    assert not permissions.host_answered(a.ig, q["sha256"])


def test_l4_packaging_never_packs_more_host_posts_than_the_free_cadence_days(tmp_path):
    """L4 (21-day run): `_author_free` only asked "is there a cadence day in the next 3 days and nothing waiting": a day
    already holding a HOST post handed to Postiz still counted as free, so one HOST and one PAGE post were packed EVERY
    day against 3 a week each; half of the approved posts (and the host's PIN yeses) expired unsent and were asked again."""
    from datetime import timedelta

    from li import cadence, li_jobs
    from litest import pack_post
    from smm_core import approval, fileio, profile, runner
    a, post, q = _host_mode(tmp_path)
    li = a.ig
    now = runner.now_ist("2026-12-29T10:00:00+00:00")
    d0 = now.astimezone(profile.TZ).date()
    host_days = [d0 + timedelta(days=i) for i in range(3) if cadence.day_cap(li, d0 + timedelta(days=i), "host")]
    assert host_days
    # every cadence day in the window already holds a HOST post handed to Postiz: nothing is free
    rows = []
    for i, day in enumerate(host_days, start=2):
        p = pack_post(a, "text", n=i, day="2026-12-28")
        rows.append({"time": now.isoformat(), "path": p.relative_to(li).as_posix(), "sha256": approval.file_hash(p), "mode": "queue",
                     "scheduled_at": f"{day.isoformat()}T12:45:00+00:00", "postiz_post_id": f"pz{i}", "note": ""})
    fileio.write_rows(li / "board" / "published.csv", runner.PUB_FIELDS, rows)
    post.unlink()                                                     # the fixture's own waiting post is not the point
    assert not li_jobs._author_free(li, "host", now)
    gone = rows.pop()                                                 # one cadence day free again, nothing waiting: free
    (li / gone["path"]).unlink()
    fileio.write_rows(li / "board" / "published.csv", runner.PUB_FIELDS, rows)
    assert li_jobs._author_free(li, "host", now)
    pack_post(a, "text", n=9, day="2026-12-29")                       # one HOST post waits for that one free day: not free
    assert not li_jobs._author_free(li, "host", now)


def test_l4_a_git_pull_during_an_agent_run_is_never_reverted(tmp_path, monkeypatch):
    """L4 (21-day run): the code was edited while an agent ran and the sandbox REVERTED the edits (correct for an agent,
    wrong for a person): an owner's `git pull` while the hourly tick runs would have been half undone. A moved HEAD/index
    means a person's git command: code files are noted, not reverted; account files are still guarded."""
    import subprocess as sp
    import sys as _s
    from pathlib import Path as P
    sys_path = P(__file__).resolve().parents[2] / "02_Common_Teams" / "engine" / "tests"
    _s.path.insert(0, str(sys_path))
    import contract_kit as K
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    code = a.root / "06_LinkedIn" / "tools" / "x.py"
    code.parent.mkdir(parents=True, exist_ok=True)
    code.write_text("v1\n")
    g = ["git", "-C", str(a.root), "-c", "user.email=t@t", "-c", "user.name=t"]
    sp.run(g + ["init", "-q"], check=True)
    sp.run(g + ["add", "06_LinkedIn"], check=True)
    sp.run(g + ["commit", "-qm", "v1"], check=True)
    K.install_fake_claude(a, tmp_path / "side", P(__file__).resolve().parents[1])
    snap = runner._walk(a)
    code.write_text("v2 from git pull\n")                      # the owner pulls while the agent runs
    sp.run(g + ["commit", "-qam", "v2"], check=True)
    assert runner.sandbox_verify(a, snap) == []
    assert code.read_text() == "v2 from git pull\n"
    snap = runner._walk(a)
    code.write_text("v3 by hand, no git\n")                    # a change with no git command is still reverted
    assert runner.sandbox_verify(a, snap) and code.read_text() == "v2 from git pull\n"


# ---------- V3 final (independent checks A and C) ----------

def test_v3_a_a_host_yes_without_his_pin_is_never_a_yes_and_is_reported(tmp_path):
    """V3 final F-M1: a row in board/li_host_yes.csv with by=host-pin counted, whoever wrote it (CUE's session could append
    one). Every host row is now signed with a key his typed PIN derives (never stored; .env keeps only the public half)."""
    from li import li_jobs, permissions
    from litest import host_answers
    from smm_core import fileio, runner
    a, post, q = _host_mode(tmp_path)
    li = a.ig
    permissions.set_pin(li, HOST_PIN)
    sha, now = q["sha256"], runner.now_ist("2026-12-29T10:00:00+00:00")
    forged = {"time": now.isoformat(timespec="seconds"), "sha256": sha, "path": "pack/x.md", "word": "yes", "by": permissions.HOST_BY}
    fileio.append_row(li / permissions.HOST_YES, permissions.HOST_FIELDS, forged)                  # no signature
    fileio.append_row(li / permissions.HOST_YES, permissions.HOST_FIELDS, dict(forged, key="0" * 16, sig="1.2"))   # a bad one
    assert not permissions.host_yes(li, sha, now) and len(permissions.bad_host_rows(li)) == 2
    todo = "\n".join(li_jobs.owner_todo(a))
    assert "without the host's PIN signature" in todo
    assert any(r["event"] == "unsigned_row" for r in permissions.pin_events(li))
    assert "unsigned_host_yes" in (li / "board" / "errors.csv").read_text()
    host_answers(a, q["id"], "yes", now)                                      # the host himself, with his PIN
    good = permissions.host_yes(li, sha, now)
    assert good and good["sig"] and good["key"]
    replay = dict(good, sha256="9" * 64)                                      # his signature on another version: no yes
    fileio.append_row(li / permissions.HOST_YES, permissions.HOST_FIELDS, replay)
    assert not permissions.host_yes(li, "9" * 64, now)
    env = a.dir / ".env"                                                      # a key swapped in .env without a logged set
    fileio.set_env_key(env, permissions.PUB_KEY, "schnorr1$" + "00" * 16 + "$" + format(pow(permissions.G, 12345, permissions.P), "x"))
    assert not permissions.host_yes(li, sha, now) and permissions.key_problem(li)


def test_v3_a_a_guest_permission_not_written_by_his_command_counts_for_nothing(tmp_path):
    from li import permissions
    from smm_core import fileio
    a, post, q = _host_mode(tmp_path)
    fileio.append_row(a.ig / permissions.GUESTS, permissions.GUEST_FIELDS, {"time": "2026-12-29T10:00:00+00:00", "guest": "Dana",
                                                                             "status": "granted", "by": "owner-chat", "words": "yes"})
    assert not permissions.guest_granted(a.ig, "Dana")
    permissions.record_guest(a.ig, "Dana", "granted", "owner-chat", "yes")
    assert permissions.guest_granted(a.ig, "Dana")


def test_v3_a_an_agent_edit_to_an_existing_input_file_is_reverted(tmp_path, monkeypatch):
    """V3 final F-L1: inputs/ and media/ are GUARD trees: an agent's edit of an EXISTING guest card or hand-in CSV failed
    the run but stayed. Small text files there are now restored like protected files."""
    import sys as _s
    from pathlib import Path as P
    _s.path.insert(0, str(P(__file__).resolve().parents[2] / "02_Common_Teams" / "engine" / "tests"))
    import contract_kit as K
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    card = a.ig / "inputs" / "guests" / "dana.md"
    card.parent.mkdir(parents=True, exist_ok=True)
    card.write_text("# Guest: Dana\nOwner notes: CFO\n")
    K.install_fake_claude(a, tmp_path / "side", P(__file__).resolve().parents[1])
    monkeypatch.setenv("SMM_FT_ROGUE", "inputs/guests/dana.md")
    monkeypatch.setenv("SMM_FT_NOW", "2026-12-28T10:05:00+00:00")
    job = next(j for j in runner.jobs() if j["id"] == "research-weekly")
    ok, kind, note, _ = runner.run_ai(job, a, runner.now_ist("2026-12-28T10:05:00+00:00"), fake=False, s=a.state())
    assert not ok and kind == "sandbox"
    assert card.read_text() == "# Guest: Dana\nOwner notes: CFO\n"


def test_v3_c_a_quarantined_file_is_told_to_the_owner(tmp_path, monkeypatch):
    """V3 final R-2: a new file moved to quarantine/ was told to nobody (an owner's own hand-in copied by hand during a run
    was lost in silence). It is now an errors.csv row and a line in CUE's To do."""
    import sys as _s
    from pathlib import Path as P
    _s.path.insert(0, str(P(__file__).resolve().parents[2] / "02_Common_Teams" / "engine" / "tests"))
    import contract_kit as K
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    K.install_fake_claude(a, tmp_path / "side", P(__file__).resolve().parents[1])
    monkeypatch.setenv("SMM_FT_ROGUE", "inputs/guests/fake-guest.md")
    monkeypatch.setenv("SMM_FT_NOW", "2026-12-28T10:05:00+00:00")
    job = next(j for j in runner.jobs() if j["id"] == "research-weekly")
    now = runner.now_ist("2026-12-28T10:05:00+00:00")
    runner.run_ai(job, a, now, fake=False, s=a.state())
    assert "quarantined" in (a.board / "errors.csv").read_text()
    assert "quarantine/" in runner.report(a, now)


def test_v3_c_only_the_files_a_git_pull_changed_are_exempt(tmp_path, monkeypatch):
    """V3 final R-4: while HEAD moved, EVERY code change outside accounts/ was kept; now only the files the commit changed."""
    import subprocess as sp
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path / "repo")
    monkeypatch.chdir(a.root)
    code, other = a.root / "06_LinkedIn" / "tools" / "x.py", a.root / "06_LinkedIn" / "tools" / "y.py"
    code.parent.mkdir(parents=True, exist_ok=True)
    code.write_text("v1\n")
    other.write_text("y1\n")
    g = ["git", "-C", str(a.root), "-c", "user.email=t@t", "-c", "user.name=t"]
    sp.run(g + ["init", "-q"], check=True)
    sp.run(g + ["add", "06_LinkedIn"], check=True)
    sp.run(g + ["commit", "-qm", "v1"], check=True)
    snap = runner._walk(a)
    code.write_text("v2\n")
    sp.run(g + ["commit", "-qam", "v2"], check=True)                          # the person's pull: x.py
    other.write_text("y2 not from git\n")                                     # something else in the same window
    bad = runner.sandbox_verify(a, snap)
    assert code.read_text() == "v2\n" and other.read_text() == "y1\n" and any("y.py" in b for b in bad)


def test_v3_b_a_pack_yes_lasts_until_its_cadence_slot_even_past_48_hours(tmp_path):
    """V3 final B F-H1 (HIGH): with 3 a week the author's next free day can be 2-5 days after the owner's yes, so the 48 h
    yes ended about 40 min before its slot; 7 approved posts expired unsent and were asked again and again. A yes for a
    post now lasts until its planned slot + 1 h (shown in the list); a slot that moves later after the yes still needs a
    new yes."""
    from datetime import timedelta

    from conftest import make_account
    from litest import pack_post
    from smm_core import approval, publisher, runner
    a = make_account(tmp_path)
    post = pack_post(a, "page", day="2026-12-31")                            # a PAGE post (Mon, Wed, Fri)
    t = runner.now_ist("2026-12-31T10:00:00+00:00")                          # Thursday: next PAGE day is Friday... or later
    slot = publisher.planned_slot(a.ig, post, t)
    assert slot is not None
    # push the slot far: Friday's PAGE slot is taken by another post already in Postiz
    from smm_core import fileio
    fileio.write_rows(a.ig / "board" / "published.csv", runner.PUB_FIELDS, [
        {"time": t.isoformat(), "path": "pack/x/other.md", "sha256": "f" * 64, "mode": "queue", "scheduled_at": slot.isoformat(),
         "postiz_post_id": "pz", "note": ""}])
    slot2 = publisher.planned_slot(a.ig, post, t)
    i = next(x for x in approval.pending(a.ig, None, t) if x["path"].endswith(post.name))
    row = approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
    exp = fileio.parse_time(row["expires_at"])
    assert slot2 - t > timedelta(hours=47), (slot, slot2)              # the long gap is what this test is about
    if slot2 - t > timedelta(hours=47):
        assert exp == slot2 + publisher.HANDOFF and "slot " in row["why"]
    else:
        assert exp == t + timedelta(hours=48)
    r = publisher.prepare(a.ig, post, None, slot2 - timedelta(minutes=60), strict_media=False, dry=True, jit=False)
    assert r.ok, r.reason                                                    # handed over in time: the yes still holds
    assert approval.valid_yes(a.ig, approval.file_hash(post), slot2 - timedelta(minutes=30))
    assert not approval.valid_yes(a.ig, approval.file_hash(post), slot2 + timedelta(hours=2))


def test_v3_b_a_later_yes_never_takes_the_slot_an_earlier_yes_reserved(tmp_path):
    """V3 final B (fresh 21-day run): two HOST posts approved on different days planned the same 3-a-week slot; the
    later one took it at hand-off and the earlier one's yes (valid until that slot + 1 h) expired unsent. Each yes now
    reserves its slot: the next yes plans the next free day, and the hand-off keeps each post on the slot of its yes."""
    from datetime import timedelta

    from conftest import make_account
    from litest import pack_post
    from smm_core import approval, fileio, publisher, runner
    a = make_account(tmp_path)
    t1 = runner.now_ist("2026-12-31T10:00:00+00:00")
    p1 = pack_post(a, "page", n=1, day="2026-12-31")
    i1 = next(x for x in approval.pending(a.ig, None, t1) if x["path"].endswith("2026-12-31/post_1.md"))
    r1 = approval.decide(a.ig, i1["id"], "yes", by="owner: yes", now=t1)
    t2 = t1 + timedelta(hours=20)
    p2 = pack_post(a, "page", n=2, day="2027-01-01")
    i2 = next(x for x in approval.pending(a.ig, None, t2) if x["path"].endswith("2027-01-01/post_2.md"))
    r2 = approval.decide(a.ig, i2["id"], "yes", by="owner: yes", now=t2)
    s1 = fileio.parse_time(r1["why"].split("slot ")[1])
    s2 = fileio.parse_time(r2["why"].split("slot ")[1])
    assert s1 != s2, (s1, s2)
    for post, slot in ((p2, s2), (p1, s1)):                               # the later yes is looked at first: still its own
        r = publisher.prepare(a.ig, post, None, slot - timedelta(minutes=60), strict_media=False, dry=True, jit=False)
        assert r.ok and fileio.parse_time(r.payload["scheduled_at"]) == slot, (post.name, r.reason)


def test_v3_b_the_hosts_yes_lasts_as_long_as_the_owners_yes_for_that_slot(tmp_path):
    """V3 final B (fresh 21-day run): the owner's yes lasted until the 3-a-week slot, but the host's own yes still ended
    48 h after he gave it, so 6 HOST posts waited on 'the host's own yes' at their slot and expired unsent."""
    from datetime import timedelta

    from li import permissions
    from litest import host_answers
    from smm_core import approval, fileio, runner
    a, post, q = _host_mode(tmp_path)
    sha = q["sha256"]
    now = runner.now_ist("2026-12-29T10:00:00+00:00")
    host_answers(a, q["id"], "yes", now)
    row = approval.latest(a.ig, sha)
    later = now + timedelta(hours=70)
    approval._write(a.ig, dict(row, at=(now - timedelta(minutes=5)).isoformat(), expires_at=(later + timedelta(hours=1)).isoformat(),
                               why="pack x; slot y"))                              # the owner's yes that stood when he answered
    assert permissions.host_yes(a.ig, sha, later)                                   # past 48 h, before the slot + 1 h
    assert not permissions.host_yes(a.ig, sha, later + timedelta(hours=2))
    assert fileio.parse_time(row["expires_at"])


# ---------- full system round 2 ----------

def _raw(path, fields, row):
    import csv
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([row.get(k, "") for k in fields])


def test_r2_the_hosts_old_yes_appended_again_after_his_no_is_no_yes(tmp_path):
    """Round 2 A-MEDIUM (host-yes rows): a signed host yes copied below his later no counted again (each row was signed
    alone). Host rows are now links of the signed chain and his Schnorr signature covers seq and prev too."""
    from litest import host_answers
    from smm_core import fileio, runner
    a, post, q = _host_mode(tmp_path)
    li, sha = a.ig, q["sha256"]
    now = runner.now_ist("2026-12-29T10:00:00+00:00")
    host_answers(a, q["id"], "yes", now)
    yes = dict(permissions.host_rows(li)[-1])
    assert yes["seq"] == "1" and yes["prev"] == "" and yes["mac"] and yes["sig"]
    permissions.record_host_pin(li, sha, yes["path"], "no", HOST_PIN, runner.now_ist("2026-12-29T10:05:00+00:00"))
    assert permissions.host_state(li, sha, now) == "no"
    _raw(li / permissions.HOST_YES, permissions.HOST_FIELDS, yes)                 # the replay
    assert permissions.host_state(li, sha, now) == "no" and not permissions.host_yes(li, sha, now)
    assert [r["seq"] for r in permissions.bad_host_rows(li)] == ["1"]
    moved = dict(yes, seq="3", prev=permissions.host_rows(li)[-1]["mac"])        # re-linked by hand: no valid mac
    _raw(li / permissions.HOST_YES, permissions.HOST_FIELDS, moved)
    assert permissions.host_state(li, sha, now) == "no"
    rows = fileio.read_rows(li / permissions.HOST_YES)                           # his no cut away: the ledger is blocked
    fileio.write_rows(li / permissions.HOST_YES, permissions.HOST_FIELDS, rows[:1])
    assert not permissions.host_yes(li, sha, now)
    from smm_core import approval
    assert any("li_host_yes.csv" in x and "BLOCKED" in x for x in approval.ledger_problems(a.dir))


def test_r2_every_pin_change_is_a_signed_event_and_is_told(tmp_path):
    """Round 2 A-LOW: PIN events were plain rows (a forged 'set key <fp>' next to a swapped public key in .env made a key
    nobody's PIN derives). They are signed chain rows now; set_pin checks the old PIN itself; every set/change of the
    last 14 days is in the To do."""
    import pytest
    from li import li_jobs
    from smm_core.messages import M
    a, post, q = _host_mode(tmp_path)
    li = a.ig
    assert permissions.set_pin(li, HOST_PIN) == "set"
    with pytest.raises(PermissionError):
        permissions.set_pin(li, "another-pin-2", old_pin="not-the-pin-9")      # the wrong old PIN: not changed
    assert permissions.set_pin(li, "another-pin-2", old_pin=HOST_PIN) == "changed"
    ev = permissions.pin_events(li, signed=True)
    assert [r["event"] for r in ev if r["event"] in ("set", "changed")] == ["set", "changed"] and all(r["mac"] for r in ev)
    todo = "\n".join(li_jobs.owner_todo(a))
    assert M("li_jobs.pin_changed", p0=ev[-1]["time"][:16].replace("T", " "), p1="changed") in todo
    from smm_core import fileio                                                  # a forged event + a swapped key: no key
    y = pow(permissions.G, 777, permissions.P)
    fp = __import__("hashlib").sha256(f"{y:x}".encode()).hexdigest()[:16]
    _raw(li / permissions.PIN_EVENTS, permissions.PIN_EVENT_FIELDS, {"time": "2026-12-30T00:00:00+00:00", "event": "set", "by": "host",
                                                                     "note": f"key {fp}"})
    fileio.set_env_key(a.dir / ".env", permissions.PUB_KEY, f"schnorr2$17${'00' * 16}${y:x}")
    assert permissions._pubkey(li) is None and permissions.key_problem(li)


def test_r2_pin_strength_and_cost():
    import pytest
    for weak in ("short-1", "abcdefghijkl", "1234567890123", "ABCDEFGHIJ"):
        with pytest.raises(ValueError):
            permissions.set_pin(__import__("pathlib").Path("/nonexistent/li"), weak)
    assert permissions.pin_strong("host-test-pin") == "" and permissions.PIN_MIN >= 10
    assert permissions.KDF_N >= 2 ** 17


def test_r2_a_public_key_outside_the_prime_order_subgroup_is_refused():
    """Round 2 C: y was only range-checked; y = p-1 (order 2) or a non-residue let a forger satisfy the check for a
    known e. Now y^q = 1 is required."""
    P, Q = permissions.P, permissions.Q
    assert permissions.in_group(pow(permissions.G, 12345, P))
    for y in (1, P - 1, P - 4, 0, P, P + 4):
        assert not permissions.in_group(y)
    assert not permissions._verify(P - 1, "m", "1.1")
    assert pow(permissions.G, Q, P) == 1


def test_r8_cue_questions_are_judged_at_the_tick_time_not_the_wall_clock(tmp_path, monkeypatch, capsys):
    """Round 8 (21-day run with past fixture dates): `smm.cue questions --now T` called questions() without T, so every
    yes was judged by the wall clock: the host's LQ-host questions vanished once the fixture dates were in the past and
    21 HOST posts expired unsent. The fixture time here is in the past by the real clock on purpose."""
    from smm_core import cue
    a, post, q = _host_mode(tmp_path)
    monkeypatch.setenv("SMM_ROOT", str(a.root))
    assert cue.main(["questions", "--account", a.name, "--now", "2026-12-29T12:30:00+00:00"]) == 0
    assert q["id"] in capsys.readouterr().out
