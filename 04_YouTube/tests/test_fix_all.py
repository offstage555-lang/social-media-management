"""Regressions for the fix-all pass of 29 Dec 2026 (/tmp/FIX_ALL.md), YouTube side: the owner answers or clears the
guest research's Missing info (smm.cue done); playlists from onboarding and from the channel (playlists.list)."""
import os
import time

import pytest

from conftest import make_account
from helpers import example
from smm_core import questions
from yt import guest, yt_jobs


def _guest_with_research(a, monkeypatch):
    monkeypatch.setenv("SMM_NOW", "2026-12-29T10:00:00+00:00")
    guest.intake(a.ig, "Jane Doe", "https://www.linkedin.com/in/jane-doe-123", record_date="2027-01-02")
    r = a.ig / "research" / "YT_guest_2026-12-29_jane-doe.md"
    time.sleep(0.01)
    r.write_text(example("YT-08-guest-research/good.md"))
    return r


def _later(p, s=5):
    os.utime(p, (time.time() + s, time.time() + s))


def test_the_owner_answers_a_guest_question_and_research_then_script_rerun(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    r = _guest_with_research(a, monkeypatch)
    qs = questions.open_questions(a.name)
    assert len(qs) == 2 and all(q["id"].startswith("GQ-") for q in qs)
    year = next(q for q in qs if "year" in q["text"])
    # an interview script and its one rewrite already exist for this research (the round is used up)
    s1 = a.ig / "scripts" / "YT_interview_2026-12-29_jane-doe.md"
    s1.write_text("s1")
    _later(s1, 2)
    s2 = a.ig / "scripts" / guest.script_name(a.ig, "jane-doe", "2026-12-29")
    assert s2.name == "YT_interview_2026-12-29-r2_jane-doe.md"
    s2.write_text("s2")
    _later(s2, 3)
    assert guest.new_guests(a.ig) == [] and guest.interviews_todo(a.ig) == []
    rc, out = questions.done(a.name, year["id"], "She joined Acme in 2019 (owner).")
    assert rc == 0 and "ANSWERED" in out, out
    ans = a.ig / "inputs" / "guests" / "jane-doe" / guest.ANSWERS_FILE
    _later(ans, 6)
    assert "She joined Acme in 2019" in ans.read_text() and year["id"] in ans.read_text()
    assert year["id"] not in [q["id"] for q in questions.open_questions(a.name)]
    # the owner file changed: research reruns, and its prompt names his answers
    assert guest.new_guests(a.ig) == ["jane-doe"]
    job = {"id": "guest-research"}
    assert guest.ANSWERS_FILE in yt_jobs.prompt_extra(job, a) and "[Owner]" in yt_jobs.prompt_extra(job, a)
    r.write_text(r.read_text().replace("- Exact year the guest joined Acme: two sources differ; ask the owner or the guest\n", ""))
    _later(r, 8)
    assert guest.new_guests(a.ig) == []
    # new research = a new script round, even though two versions exist; the third version never overwrites
    assert guest.interviews_todo(a.ig) == ["jane-doe"]
    assert guest.script_name(a.ig, "jane-doe", "2026-12-30") == "YT_interview_2026-12-30-r3_jane-doe.md"
    # the same id again: refused (already answered); the same question listed again stays answered
    assert questions.done(a.name, year["id"], "x")[0] == 1


def test_a_question_can_be_cleared_without_an_answer_and_secrets_are_refused(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    _guest_with_research(a, monkeypatch)
    qs = questions.open_questions(a.name)
    assert questions.done(a.name, qs[0]["id"], "password: hunter2")[0] == 1          # never a secret in an answer
    rc, out = questions.done(a.name, qs[0]["id"])
    assert rc == 0 and "CLEARED" in out
    assert not (a.ig / "inputs" / "guests" / "jane-doe" / guest.ANSWERS_FILE).exists()
    assert guest.new_guests(a.ig) == []                       # clearing changes no owner file: no rerun
    assert [q["id"] for q in questions.open_questions(a.name)] == [qs[1]["id"]]
    assert questions.done(a.name, "GQ-00000000")[0] == 1


def test_an_agent_run_cannot_answer_for_the_owner(tmp_path, monkeypatch):
    a = make_account(tmp_path)
    _guest_with_research(a, monkeypatch)
    q = questions.open_questions(a.name)[0]
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    rc, out = questions.done(a.name, q["id"], "2019")
    assert rc == 1 and "REFUSED" in out


@pytest.mark.parametrize("answer", ["", "2019"])
def test_cue_done_end_to_end_through_the_team_process(tmp_path, monkeypatch, answer):
    from smm_core import cue
    a = make_account(tmp_path)
    _guest_with_research(a, monkeypatch)
    q = cue.questions(a.name)
    assert q and q[0]["platform"] == "youtube"
    rc, out = cue.done(a.name, q[0]["id"], answer)
    assert rc == 0 and ("ANSWERED" if answer else "CLEARED") in out and "[YouTube]" in out


# ---------- playlists: onboarding answer and the channel's own list (playlists.list), mapped by name ----------

def test_onboarding_asks_playlists_once_and_auto_is_an_answer(tmp_path):
    from smm_core import onboard
    q = next(x for x in onboard.bank() if x["id"] == "yt_playlists")
    assert q["platform"] == "youtube" and q["store"] == "config:platforms.youtube.playlists"
    assert onboard.parse(q, "Interviews=PLaaaaaaaaaaaa, Shorts = PLbbbbbbbbbbbb") == {"Interviews": "PLaaaaaaaaaaaa", "Shorts": "PLbbbbbbbbbbbb"}
    assert onboard.parse(q, "auto") == {} and onboard.parse(q, "") == {}
    assert onboard.parse(q, "My Show, Ep=PLabcdefghijkl") == {"My Show, Ep": "PLabcdefghijkl"}      # a comma inside a name
    for bad in ("Interviews", "Interviews=UCnotaplaylist000", "=PLaaaaaaaaaaaa"):
        with pytest.raises(onboard.Invalid):
            onboard.parse(q, bad)
    d = tmp_path / "accounts" / "x"
    d.mkdir(parents=True)
    (d / "config.json").write_text('{"platforms": {"youtube": {"enabled": true}}}')
    onboard.store(d, q, onboard.parse(q, "auto"))
    assert "yt_playlists" not in [m["id"] for m in onboard.missing(d, required_only=False)]      # never asked twice


def _no_playlists(a):
    import json
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["youtube"]["playlists"] = {"Episodes": "PLowneranswer0001"}     # his own answer for another name
    (a.dir / "config.json").write_text(json.dumps(cfg))
    from smm_core import profile
    profile.activate(a.dir)


def test_the_channels_playlists_are_read_and_mapped_by_name(tmp_path, monkeypatch):
    from fake_google import FakeGoogle
    from test_uploads import NOW, approve_all, pack_post
    from yt import api, uploads
    a = make_account(tmp_path, sender="api")
    _no_playlists(a)
    g = FakeGoogle()
    g.playlists = [("interviews", "PLchannelinterv01"), ("Episodes", "PLchannelepisod01"), ("Twin", "PLtwin0000000001"),
                   ("Twin", "PLtwin0000000002"), ("Shorts", "PLchannelshorts01")]
    monkeypatch.setattr(api, "_urlopen", g)
    got = uploads.sync_playlists(a.ig, a.env(), NOW, api.Client(a.env(), a.ig, NOW))
    assert got["Shorts"] == "PLchannelshorts01" and "Twin" not in got                 # paged; one name, two lists: not used
    from smm_core import profile
    prof = profile.current()
    assert uploads.playlist_id("Episodes", prof, a.ig) == "PLowneranswer0001"         # the owner's answer wins
    assert uploads.playlist_id("Interviews", prof, a.ig) == "PLchannelinterv01"       # by name, any case
    assert uploads.playlist_id("PLliteralid000001", prof, a.ig) == "PLliteralid000001"
    assert uploads.playlist_id("Nope", prof, a.ig) == ""
    # extras: a playlist the profile does not name is found on the channel (read once), no Studio step for the owner
    (a.ig / "board" / uploads.PLAYLIST_CACHE).unlink()
    g.calls.clear()
    pack_post(a)
    approve_all(a)
    uploads.send_due(a.ig, a.env(), None, NOW, client=api.Client(a.env(), a.ig, NOW))
    notes = uploads.extras(a.ig, a.env(), NOW, client=api.Client(a.env(), a.ig, NOW))
    assert "vid1: playlist done" in notes, notes
    assert sum(1 for m, u in g.calls if "/youtube/v3/playlists" in u) == 3            # one read (3 pages), not one per video
    steps = a.ig / "board" / "owner_steps.md"
    assert not steps.exists() or "playlist" not in steps.read_text()


def test_yt_upload_playlists_command(tmp_path, monkeypatch, capsys):
    from fake_google import FakeGoogle
    from yt import api
    import yt_upload
    a = make_account(tmp_path, sender="api", env_extra="YT_CLIENT_ID=fake\nYT_CLIENT_SECRET=fake\nYT_REFRESH_TOKEN=fake\n")
    g = FakeGoogle()
    g.playlists = [("Interviews", "PLchannelinterv01")]
    monkeypatch.setattr(api, "_urlopen", g)
    assert yt_upload.main(["--account", a.name, "--now", "2026-12-29T10:00:00+00:00", "playlists"]) == 0
    assert "Interviews\tPLchannelinterv01" in capsys.readouterr().out


# ---------- the dry-run manager review can fail: a bad Short script and a bad upload pack are rejected and redone ----------

def test_a_bad_short_and_a_bad_upload_pack_are_rejected_by_the_review_and_redone(tmp_path, monkeypatch):
    from datetime import datetime, timedelta
    from conftest import media
    from smm_core import approval, fake_review, runner
    monkeypatch.setenv("SMM_SETTLE_S", "0")
    monkeypatch.setenv("SMM_FAKE_BAD", "scripts,packaging")
    a = make_account(tmp_path)
    start = datetime.fromisoformat("2026-12-28T00:00:00+00:00")
    for d in range(3):
        for h in (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21):
            t = runner.now_ist((start + timedelta(days=d, hours=h, minutes=5)).isoformat())
            if d == 0 and h == 12:
                media(tmp_path, "ep1_long.mp4", "ep1_long_thumb.png")
            runner.tick(a, t, fake=True)
            for i in approval.pending(a.ig, None, t):
                if i["kind"] == "plan" and i.get("ready"):
                    approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=t)
    js = a.state()["jobs"]
    assert js["scripts"]["reason"] == "redo: draft-review asked for a rewrite"       # RR-05: the stack of asks in the Short
    assert "Verdict: PASS" in fake_review.outputs_of(a, "draft-review")[0].read_text()
    short = sorted((a.ig / "scripts").glob("YT_short_*.md"))[-1].read_text()
    assert "subscribe for part two" not in short
    assert js["packaging"]["reason"] == "redo: pack asked for a rewrite"              # RR-07: the title opens with the guest's name
    packs = sorted((a.ig / "checks").glob("YT_pack_*.md"), key=lambda f: f.stat().st_mtime)
    assert any("REJECT RR-07" in f.read_text() for f in packs) or "REJECT" not in packs[-1].read_text()
    assert "REJECT" not in packs[-1].read_text()                                      # the redo passed
    ready = [i for i in approval.pending(a.ig, None, runner.now_ist("2026-12-28T21:30:00+00:00")) if i["kind"] == "post"]
    assert ready and all(not i["problems"] and "## Title\nGuest Name on" not in i["text"] for i in ready)   # only the good version
