"""V3-A probes (safety/posting), copied in as regression tests: a YouTube API upload after a lost answer is never sent twice."""
from datetime import timedelta

from conftest import make_account
from fake_google import FakeGoogle
from test_uploads import approve_all, pack_post
from test_verify_yt import NOW
from smm_core import approval, fileio
from yt import api, uploads


def _run(a, monkeypatch, t, fn):
    c = api.Client(a.env(), a.ig, t)
    monkeypatch.setattr(c, "insert_video", fn)
    return uploads.send_due(a.ig, a.env(), None, t, client=c)


def test_v3_lost_answer_on_last_chunk_never_uploads_twice(tmp_path, monkeypatch):
    """Google finished the upload (video exists) but the answer to the last PUT was lost (5xx / timeout)."""
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError("HTTP 503 during upload", 503, "upload")
    t = NOW
    _run(a, monkeypatch, t, lost)
    for h in (1, 2, 4, 8, 12):
        t = t + timedelta(hours=h, minutes=1)
        _run(a, monkeypatch, t, lost)
    assert len(made) == 1, f"{len(made)} videos.insert calls after one lost answer (no lookup before re-upload)"


def test_v3_lost_answer_network_timeout_never_uploads_twice(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError("network: TimeoutError: timed out", 0, "network")
    _run(a, monkeypatch, NOW, lost)
    _run(a, monkeypatch, NOW + timedelta(hours=1, minutes=1), lost)
    assert len(made) == 1, f"{len(made)} videos.insert calls after a timeout"


def test_v3_crash_then_failed_lookup_never_blind_upload(tmp_path, monkeypatch):
    a = make_account(tmp_path, sender="api")
    post = pack_post(a, 1, at="")
    approve_all(a)
    sha = approval.file_hash(post)
    fileio.append_row(uploads.api_log(a.ig), uploads.LOG_FIELDS, {"time": fileio.ist_stamp(NOW), "path": approval._rel(a.ig, post),
                                                                  "sha256": sha, "mode": "sending"})
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lambda cl, title: (_ for _ in ()).throw(api.ApiError("HTTP 500 lookup", 500, "backend")))
    made = []
    t = NOW + timedelta(hours=1)
    _run(a, monkeypatch, t, lambda *a_, **k: made.append(1) or {"id": "dup"})
    t = t + timedelta(hours=1, minutes=1)
    _run(a, monkeypatch, t, lambda *a_, **k: made.append(1) or {"id": "dup"})
    assert not made, "after a crash and a FAILED channel lookup the video was uploaded again blindly"


def test_v3_crash_then_clean_but_lagging_lookup(tmp_path, monkeypatch):
    """Crash 30 min ago; the uploads playlist does not list the new video yet (processing lag): re-uploaded at once?"""
    a = make_account(tmp_path, sender="api")
    post = pack_post(a, 1, at="")
    approve_all(a)
    sha = approval.file_hash(post)
    fileio.append_row(uploads.api_log(a.ig), uploads.LOG_FIELDS, {"time": fileio.ist_stamp(NOW), "path": approval._rel(a.ig, post),
                                                                  "sha256": sha, "mode": "sending"})
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lambda cl, title: "")
    made = []
    _run(a, monkeypatch, NOW + timedelta(minutes=31), lambda *a_, **k: made.append(1) or {"id": "dup"})
    assert not made, "re-uploaded 31 min after a crash on one empty lookup (no wait/hold for the owner)"


def test_v3_lost_upload_is_held_then_the_owner_decides_with_one_exact_word(tmp_path, monkeypatch):
    """Lookups keep failing: the upload is held, the owner gets YQ-send-<sha8> (posted | resend | drop) and free text
    decides nothing."""
    import pytest
    from yt import yt_jobs
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    monkeypatch.setattr(uploads, "_find_on_channel", lambda cl, title: (_ for _ in ()).throw(api.ApiError("HTTP 500 lookup", 500, "backend")))
    made = []

    def lost(*a_, **k):
        made.append(1)
        raise api.ApiError("HTTP 503 during upload", 503, "upload")
    t = NOW
    for m in range(0, 10 * 60, 15):
        _run(a, monkeypatch, t + timedelta(minutes=m), lost)
    assert len(made) == 1
    monkeypatch.setenv("SMM_NOW", (t + timedelta(hours=10)).isoformat())    # the run's clock, not the wall clock
    qs = [q for q in yt_jobs.owner_questions(a) if q["id"].startswith("YQ-send-")]
    assert len(qs) == 1 and qs[0]["choices"] == ["posted", "resend", "drop"]
    assert any("YQ-send-" in x for x in yt_jobs.owner_todo(a))
    for words in ("don't resend", "it is not there", "yes"):
        with pytest.raises(ValueError):
            yt_jobs.answer_question(a, qs[0]["id"], words)
    assert "dropped" in yt_jobs.answer_question(a, qs[0]["id"], "drop")
    _run(a, monkeypatch, t + timedelta(hours=12), lost)
    assert len(made) == 1


def test_r4_a_gave_up_upload_is_a_retry_or_drop_question_and_retry_works(tmp_path, monkeypatch):
    """V3 R4-4: "say 'retry'" matched no command; now the owner gets YQ-retry-<sha8> (retry | drop), and the To do line
    names that id and those words. retry starts the tries again; free text decides nothing."""
    import re
    import pytest
    from yt import yt_jobs
    a = make_account(tmp_path, sender="api")
    pack_post(a, 1, at="")
    approve_all(a)
    monkeypatch.setattr(api, "_urlopen", FakeGoogle())
    made = []

    def refused(*a_, **k):
        made.append(1)
        raise api.ApiError("HTTP 400 upload start refused", 400, "upload_start")
    t = NOW
    _run(a, monkeypatch, t, refused)
    for h in uploads.BACKOFF_H:
        t = t + timedelta(hours=h, minutes=1)
        _run(a, monkeypatch, t, refused)
    monkeypatch.setenv("SMM_NOW", t.isoformat())
    qs = [q for q in yt_jobs.owner_questions(a, t) if q["id"].startswith("YQ-retry-")]
    assert len(qs) == 1 and qs[0]["choices"] == ["retry", "drop"]
    assert all(re.search(rf"\b{w}\b", qs[0]["text"]) for w in qs[0]["choices"])
    todo = [x for x in yt_jobs.owner_todo(a) if "YQ-retry-" in x]
    assert todo and "retry or drop" in todo[0] and "say 'retry'" not in " ".join(yt_jobs.owner_todo(a))
    with pytest.raises(ValueError):
        yt_jobs.answer_question(a, qs[0]["id"], "yes please retry", now=t)
    n = len(made)
    assert "retry" in yt_jobs.answer_question(a, qs[0]["id"], "retry", now=t)
    _run(a, monkeypatch, t + timedelta(minutes=5), refused)
    assert len(made) == n + 1
