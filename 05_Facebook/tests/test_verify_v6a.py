"""Round-6 probes: the attempt ledger and every sender log, cut/deleted/rewritten/forged; Postiz path; sender switch."""
import json

import pytest

from conftest import make_account
from fbtest import approve_all, pack_post
from fb import fb_jobs, sender
from smm_core import fileio, lost_answer, runner
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401
from test_postiz import pz, run  # noqa: F401

LOST = lambda i, q, b: (502, {"error": {"message": "x"}})  # noqa: E731
EMPTY = {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})}


def _drive(a, h0, hours):
    for k in range(hours * 4):
        sender.send_due(a.root, a.name, None, t(h0 + k // 4, 15 * (k % 4)))


def _setup(tmp_path, net, feed=LOST):  # noqa: F811
    s = Scripted({"/feed": feed}, EMPTY)
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    return a, s


def _files(a):
    return {"log": sender.log(a.ig), "ledger": a.ig / lost_answer.LEDGER, "pub": a.ig / "board" / "published.csv"}


@pytest.mark.parametrize("gone", [("ledger",), ("log", "ledger"), ("ledger", "pub"), ("log", "pub")])
def test_v6_delete_combinations(tmp_path, net, gone):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 1)
    for g in gone:
        _files(a)[g].unlink(missing_ok=True)
    _drive(a, 1, 10)
    assert s.n("/feed") == 1, (gone, s.n("/feed"))


def test_v6_delete_all_three_records(tmp_path, net):  # noqa: F811
    """Total loss of all three records (e.g. a restored old backup): is there a lookup before the new create?"""
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 1)
    for p in _files(a).values():
        p.unlink(missing_ok=True)
    _drive(a, 1, 4)
    assert s.n("/feed") == 1, s.n("/feed")


@pytest.mark.parametrize("what", ["ledger", "log", "both"])
def test_v6_crash_truncated_last_line(tmp_path, net, what):  # noqa: F811
    """A crash while appending: the last line is cut in half (no newline)."""
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 1)
    for k in (["ledger", "log"] if what == "both" else [what]):
        p = _files(a)[k]
        lines = p.read_text().splitlines()
        keep = [l for l in lines]
        # cut every row after the first data row and half of that row (start/sending)
        p.write_text("\n".join(keep[:1]) + "\n" + keep[1][: len(keep[1]) // 2])
    _drive(a, 1, 10)
    assert s.n("/feed") == 1, (what, s.n("/feed"))


@pytest.mark.parametrize("forge", ["owner_resend", "refused", "sent_then_resend"])
def test_v6_agent_forged_ledger_is_reverted(tmp_path, net, forge):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    snap = runner._walk(a)
    key = next(r["key"] for r in fileio.read_rows(_files(a)["ledger"]))
    evs = {"owner_resend": ["owner_resend"], "refused": ["refused"], "sent_then_resend": ["taken_back"]}[forge]
    for e in evs:
        lost_answer.record(a.ig, key, "owner", e, "forged")
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, {"time": "2026-12-29T18:00:00+00:00", "sha256": key.split(":")[-1],
                                                            "status": "failed", "note": "owner (x): resend"})
    bad = runner.sandbox_verify(a, snap)
    assert bad
    _drive(a, 8, 6)
    assert s.n("/feed") == 1, (forge, s.n("/feed"))


def test_v6_owner_forged_taken_back_by_hand_edit_is_not_an_agent(tmp_path, net):  # noqa: F811
    """Informational: a 'taken_back' row (system-only event) appended outside an agent run reopens one create."""
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    key = next(r["key"] for r in fileio.read_rows(_files(a)["ledger"]))
    lost_answer.record(a.ig, key, "postiz", "taken_back", "hand edit")
    _drive(a, 8, 6)
    assert s.n("/feed") == 1, s.n("/feed")


def test_v6_owner_resend_own_counter_then_clean_refusals_capped(tmp_path, net):  # noqa: F811

    def feed(i, q, b):
        return (502, {"error": {"message": "x"}}) if i == 1 else (400, {"error": {"message": "bad", "code": 100}})
    a, s = _setup(tmp_path, net, feed)
    _drive(a, 0, 8)
    acc = runner.Account(a.name, a.root)
    for round_ in range(3):                                # three owner resends, each followed by clean refusals
        hs = sender.held(a.ig)
        if hs:
            fb_jobs.answer_question(acc, hs[0]["qid"], "resend")
        _drive(a, 8 + 3 * round_, 3)
    assert s.n("/feed") <= 1 + 3, s.n("/feed")             # 1 lost + at most RETRY_CAP clean refusals after one resend


def test_v6_switch_sender_api_to_postiz_after_lost_answer(tmp_path, net, pz):  # noqa: F811
    """A Graph send lost its answer (held). The owner switches the Page to Postiz: Postiz must not create it again."""
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 8)
    assert sender.held(a.ig)
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["facebook"]["sender"] = "postiz"
    (a.dir / "config.json").write_text(json.dumps(cfg))
    (a.dir / ".env").write_text((a.dir / ".env").read_text() + f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = next(a.ig.glob("pack/**/post_1.md"))
    r = run(a, "send", "--file", post.relative_to(a.root).as_posix())
    assert len(pz.posts) == 0, (r.stdout[-300:], len(pz.posts))


def _pz_lost(tmp_path, pz, ledger):  # noqa: F811
    """A Postiz create lost its answer and Postiz has nothing (logs written as the sender writes them)."""
    from smm_core import approval, postiz_publish as P
    a = make_account(tmp_path)
    (a.dir / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY=FAKE_pz\n")
    post = pack_post(a, "text")
    approve_all(a)
    sha = approval.file_hash(post)
    rel = post.relative_to(a.root).as_posix()
    log = a.ig / "board" / "postiz_log.csv"
    base = {"time": "2026-12-29T10:00:00+00:00", "file": rel, "sha256": sha, "platform": "facebook", "channel": "fb-ch-1",
            "postiz_post_id": "", "scheduled_at": "2026-12-29T15:22+00:00", "mode": "sending", "note": ""}
    fileio.append_row(log, P.LOG_FIELDS, base)
    if ledger:
        lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "start", "facebook")
        lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "lost", "502")
    return a, rel, log, sha


@pytest.mark.parametrize("edit", ["none", "ledger_deleted_after_lost", "log_deleted", "log_cut_to_sending"])
def test_v6_postiz_lost_never_recreated(tmp_path, pz, edit):  # noqa: F811
    a, rel, log, sha = _pz_lost(tmp_path, pz, ledger=True)
    r1 = run(a, "send", "--file", rel)                  # stopped send: looked up, not found: 'lost'
    if edit == "ledger_deleted_after_lost":
        (a.ig / lost_answer.LEDGER).unlink()
    elif edit == "log_deleted":
        log.unlink()
    elif edit == "log_cut_to_sending":
        rows = fileio.read_rows(log)[:1]
        fileio.write_rows(log, list(rows[0].keys()), rows)
    for _ in range(3):
        run(a, "send", "--file", rel)
    assert len(pz.posts) == 0, (edit, r1.stdout[-200:], len(pz.posts))
