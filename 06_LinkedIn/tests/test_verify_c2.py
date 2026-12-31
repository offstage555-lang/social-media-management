"""Independent check round 2, part C (30 Dec 2026): L2-1 the host PIN verifier only in the local secrets store (.env),
never in a file the state repo syncs; slow salted KDF; lockout. L2-2 a PIN reset is logged, shown in CUE's report and at
the host's next answer. L2-3 one hashtag problem, not two. L2-4 capacity() keeps the active profile. L2-5 the full
sha256, not an 8-character prefix. Part A LOW: To do asks the host to set his own PIN, reports a lock; set-pin is
interactive only."""
import fnmatch
import json
import sys
from pathlib import Path

import pytest

from conftest import PROFILE, make_account
from litest import HOST_PIN, approve_all, host_answers, pack_post
from li import li_jobs, permissions, post_check
from smm_core import fileio, runner

REPO = Path(__file__).resolve().parents[2]
T = "2026-12-29T10:30:00+00:00"


def _host_mode(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"]["host_approves"] = "host"
    a = make_account(tmp_path, prof=prof)
    pack_post(a, "text")
    approve_all(a)
    q = next(x for x in li_jobs.owner_questions(a, runner.now_ist(T)) if x["id"].startswith("LQ-host-"))
    return a, q


def _ignored(rel: str) -> bool:
    sys.path.insert(0, str(REPO / "01_Main_Manager" / "setup"))
    import state_sync
    pats = [ln.strip() for ln in state_sync.IGNORE.splitlines() if ln.strip() and not ln.startswith(("#", "!"))]
    name = rel.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatch(rel, p.replace("**/", "*")) or fnmatch.fnmatch(name, p) for p in pats)


def test_l2_1_the_verifier_is_only_in_the_local_secrets_store(tmp_path):
    a, q = _host_mode(tmp_path)
    permissions.set_pin(a.ig, HOST_PIN)
    v = fileio.read_env(a.dir / ".env")[permissions.PIN_KEY]
    assert v.startswith("scrypt$17$8$1$") and HOST_PIN not in v
    for f in a.dir.rglob("*"):                                   # nowhere else under the account (what the state repo syncs)
        if f.is_file() and f.name != ".env":
            assert v.split("$")[-1] not in f.read_text(errors="ignore"), f
    assert _ignored(".env") and _ignored("linkedin/board/li_host_pin.json")
    assert not (a.ig / "board" / "li_host_pin.json").exists()


def test_l2_1_short_pins_are_refused_and_wrong_tries_lock(tmp_path):
    a, q = _host_mode(tmp_path)
    with pytest.raises(ValueError):
        permissions.set_pin(a.ig, "1234567")
    permissions.set_pin(a.ig, HOST_PIN)
    for _ in range(permissions.LOCK_TRIES):
        assert not permissions.pin_ok(a.ig, "wrong-pin-x")
    assert permissions.locked(a.ig) and not permissions.pin_ok(a.ig, HOST_PIN)     # locked: even the right PIN waits
    with pytest.raises(PermissionError):
        li_jobs.host_answer(a, q["id"], "yes", HOST_PIN, runner.now_ist(T))


def test_l2_1_an_agent_cannot_set_the_pin(tmp_path, monkeypatch):
    a, q = _host_mode(tmp_path)
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    with pytest.raises(PermissionError):
        permissions.set_pin(a.ig, HOST_PIN)


def test_l2_2_a_reset_is_logged_reported_and_shown_to_the_host(tmp_path):
    a, q = _host_mode(tmp_path)
    assert permissions.set_pin(a.ig, HOST_PIN) == "set"
    assert permissions.set_pin(a.ig, "another-pin-1", old_pin=HOST_PIN) == "changed"
    assert not any("PIN was reset" in x for x in li_jobs.owner_todo(a))
    fileio.set_env_key(a.dir / ".env", permissions.PIN_KEY, "")             # the owner deletes the verifier ...
    assert permissions.set_pin(a.ig, "owner-made-pin") == "reset"          # ... and sets his own: a reset
    assert [r["event"] for r in permissions.pin_events(a.ig)] == ["set", "changed", "reset"]
    assert any("host PIN was reset on" in x for x in li_jobs.owner_todo(a))
    out = li_jobs.host_answer(a, q["id"], "yes", "owner-made-pin", runner.now_ist(T))
    assert "host PIN was reset on" in out


def test_l2_2_a_reset_is_found_even_when_the_event_file_is_gone(tmp_path):
    a, q = _host_mode(tmp_path)
    host_answers(a, q["id"], "yes", runner.now_ist(T))
    (a.ig / permissions.PIN_EVENTS).unlink()
    fileio.set_env_key(a.dir / ".env", permissions.PIN_KEY, "")
    import pytest
    from smm_core import approval                                          # round 2: the deleted signed event file blocks
    with pytest.raises(PermissionError, match="blocked"):                  # until the owner checks it (never in silence)
        permissions.set_pin(a.ig, "owner-made-pin")
    assert any("li_host_pin_events.csv" in x and "gone" in x for x in approval.ledger_problems(a.dir))
    approval.confirm_ledger(a.ig, "owner")
    assert permissions.set_pin(a.ig, "owner-made-pin") == "reset"          # earlier host-pin answers prove a PIN existed


def test_l2_3_too_many_topic_tags_give_one_problem(tmp_path):
    a = make_account(tmp_path)
    post = pack_post(a, "text")
    text = post.read_text()
    text = text.replace("## Hashtags\n", "## Hashtags\n#one #two #three #four #five ", 1) if "## Hashtags\n" in text else text + "\n#one #two #three #four #five\n"
    probs = [x for x in post_check.check(text) if "hashtag" in x]
    assert len(probs) == 1, probs


def test_l2_4_capacity_keeps_the_active_profile(tmp_path, monkeypatch):
    from smm_core import cue, profile
    a = make_account(tmp_path)
    other = make_account(tmp_path / "o", name="other")
    profile.activate(other.dir)
    before = profile.current()
    monkeypatch.setenv("SMM_ROOT", str(a.root))
    cue.capacity(a.name)
    assert profile.current() is before


def test_l2_5_the_host_answer_matches_the_full_sha(tmp_path, monkeypatch):
    a, q = _host_mode(tmp_path)
    permissions.set_pin(a.ig, HOST_PIN)
    assert len(q["sha256"]) == 64 and q["sha256"].startswith(q["id"][8:])
    bad = dict(q, sha256=q["id"][8:] + "0" * 56)                            # same 8-char prefix, another item
    monkeypatch.setattr(li_jobs, "owner_questions", lambda acc, now=None: [bad])
    with pytest.raises(KeyError):
        li_jobs.host_answer(a, q["id"], "yes", HOST_PIN, runner.now_ist(T))
    assert not [r for r in fileio.read_rows(a.ig / permissions.HOST_YES) if r.get("by") == permissions.HOST_BY]


def test_a2_todo_asks_the_host_to_set_his_own_pin_and_reports_a_lock(tmp_path):
    a, q = _host_mode(tmp_path)
    assert any("the owner holds the host's yes" in x for x in li_jobs.owner_todo(a))
    assert permissions.set_pin(a.ig, HOST_PIN) == "set"
    assert permissions.pin_events(a.ig)[0]["event"] == "set"                     # the first set is in the ledger
    assert not any("the owner holds the host's yes" in x for x in li_jobs.owner_todo(a))
    for _ in range(permissions.LOCK_TRIES):
        permissions.pin_ok(a.ig, "wrong-pin-x")
    assert any("locked for an hour" in x for x in li_jobs.owner_todo(a))


def test_a2_set_pin_refuses_piped_input(tmp_path):
    import os
    import subprocess
    a, q = _host_mode(tmp_path)
    env = dict(os.environ, SMM_ROOT=str(a.root))
    env.pop("SMM_AGENT_RUN", None)
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "tools" / "li_host_yes.py"), "--account", a.name, "set-pin"],
                       input="12345678\n12345678\n", capture_output=True, text=True, env=env)
    assert r.returncode == 2 and "REFUSED" in r.stdout, r.stdout + r.stderr
    assert not permissions.pin_set(a.ig)
