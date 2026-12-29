"""V3-A probes (safety/posting) for the Facebook team, copied in as regression tests. Each asserts the SAFE behaviour."""

import pytest

from fbtest import approve_all, pack_post
from fb import fb_jobs, sender
from smm_core import fileio
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401


def _held(a, sha="ab" * 32):
    row = {"time": "2026-12-29T10:00:00+00:00", "path": "pack/x.md", "sha256": sha, "kind": "text", "object_id": "",
           "scheduled_at": "2026-12-29T12:00", "status": "held", "note": "owner decides"}
    fileio.append_row(sender.log(a.ig), sender.LOG_FIELDS, row)
    return sha


@pytest.mark.parametrize("words", ["don't resend, it is already live", "do not resend", "no, don't post it again",
                                   "nahi, dobara mat bhejo", "never send it again", "dont send it"])
def test_v3_owner_negated_resend_is_never_a_resend(tmp_path, net, words):  # noqa: F811
    s = Scripted({}, {})
    net.append(s)
    a = acct(tmp_path, s)
    sha = _held(a)
    try:                                                   # V3 rule: free text is no decision (ValueError), the post stays held
        got = sender.owner_decides(a.ig, sha, words, "owner")
    except ValueError:
        got = None
    assert got != "resend", words
    assert got is None and sender.held(a.ig), words


@pytest.mark.parametrize("words", ["yes, but only after his PR team checks", "yes once he confirms", "haan, par pehle puchna hai",
                                   "yes if he agrees", "yes he will think about it", "yes lekin abhi nahi bola"])
def test_v3_collab_conditional_yes_is_a_decline(words):
    assert not fb_jobs.plain_yes(words), words


def test_v3_transient_meta_400_code2_is_not_resent_blindly(tmp_path, net):  # noqa: F811
    """Meta code 1/2 (unknown / service temporarily unavailable, is_transient) can come as HTTP 400 after the post was made."""
    def feed(i, q, b):
        return (400, {"error": {"message": "Service temporarily unavailable", "code": 2, "is_transient": True}}) if i == 1 else (200, {"id": f"{PAGE}_{i}"})
    s = Scripted({"/feed": feed}, {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for m in (0, 15, 30):
        sender.send_due(a.ig.parents[2] if False else a.root, a.name, None, t(10, m))
    assert s.n("/feed") == 1, f"{s.n('/feed')} feed POSTs after a transient code-2 answer"


def test_v3_truncated_lookup_is_not_a_clean_absent(tmp_path, net):  # noqa: F811
    """/scheduled_posts has more than 3 pages (a busy 75-day queue): the lookup stops at page 3 with paging.next still set."""
    box = {}

    def feed(i, q, b):
        box["msg"] = b.get("message")
        return (502, {"error": {"message": "bad gateway"}})
    other = [{"id": f"{PAGE}_o{i}", "message": f"other {i}", "created_time": "2026-12-29T10:00:30+0000"} for i in range(50)]
    full = lambda: (200, {"data": other, "paging": {"cursors": {"after": "c"}, "next": "http://x/next"}})  # noqa: E731
    s = Scripted({"/feed": feed}, {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": full})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    for h, m in ((10, 0), (10, 20), (10, 45), (11, 30), (12, 30), (14, 0)):
        sender.send_due(a.root, a.name, None, t(h, m))
    assert s.n("/feed") == 1, f"{s.n('/feed')} feed POSTs: a truncated lookup (paging.next set) counted as 'not on the Page'"


def test_v3_agent_written_collab_permission_is_reverted_or_ignored(tmp_path):
    """inputs/ is a GUARD tree (failed run, NOT reverted). An agent appends a 'granted' row: does it stay and count?"""
    from conftest import make_account
    from fb import collab
    from smm_core import runner
    a = make_account(tmp_path)
    (a.ig / "inputs").mkdir(parents=True, exist_ok=True)
    snap = runner._walk(a)
    fileio.append_row(a.ig / collab.PERM, collab.PERM_FIELDS, {"page_id": "555666777", "guest": "G", "status": "granted",
                                                                "by": "owner-chat", "at": "2026-12-29T10:00:00+00:00", "words": "yes"})
    bad = runner.sandbox_verify(a, snap)
    assert bad, "the agent's write was not even reported"
    assert collab.permissions(a.ig).get("555666777", {}).get("status") != "granted", \
        "an agent-written 'granted' row survives the sandbox (inputs/ is guard-only) and would send a Collab invite"


def test_v3_deny_rules_cover_files_inside_protected_dirs(tmp_path):
    from conftest import make_account
    from smm_core import runner
    a = make_account(tmp_path)
    _, deny = runner.allowed_tools(a, "fb-writer")
    d = f"accounts/{a.name}/facebook"
    assert f"Write({d}/inputs/**)" in deny or f"Write({d}/inputs/collab_permissions.csv)" in deny, \
        [x for x in deny.split() if "inputs" in x]
