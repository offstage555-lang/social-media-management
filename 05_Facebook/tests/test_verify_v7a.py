"""Round-7 FB probes: ledger + copy deletions; sender switch both ways."""
import json

import pytest

from fbtest import approve_all, pack_post
from fb import sender
from smm_core import fileio, lost_answer
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401
from test_postiz import pz, run  # noqa: F401
from test_verify_v6a import _drive, _setup


def _f(a):
    return {"log": sender.log(a.ig), "ledger": a.ig / lost_answer.LEDGER, "copy": a.ig / lost_answer.LEDGER_COPY,
            "pub": a.ig / "board" / "published.csv"}


@pytest.mark.parametrize("gone", [("ledger", "copy"), ("log", "ledger", "copy"), ("pub", "ledger", "copy"), ("log", "pub", "copy"),
                                  ("log", "pub", "ledger")])
def test_v7_fb_graph_deletions(tmp_path, net, gone):  # noqa: F811
    a, s = _setup(tmp_path, net)
    _drive(a, 0, 1)
    for g in gone:
        _f(a)[g].unlink(missing_ok=True)
    _drive(a, 1, 10)
    assert s.n("/feed") == 1, (gone, s.n("/feed"))


def test_v7_postiz_lost_then_switch_to_graph(tmp_path, net, pz):  # noqa: F811
    """A Postiz create lost its answer (held). The owner switches the Page to the Graph API: never sent again."""
    from test_verify_v6a import _pz_lost
    a, rel, log, sha = _pz_lost(tmp_path / "x", pz, ledger=False)
    pz.fail_next = [502] if hasattr(pz, "fail_next") else None
    # make a real lost create through the tool: first remove the fabricated row and send once with a 502
    log.unlink()
    if hasattr(pz, "fail_next"):
        pz.fail_next = [502]
        run(a, "send", "--file", rel)
    else:
        lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "start", "facebook")
        lost_answer.record(a.ig, lost_answer.post_key(sha), "postiz", "lost", "502")
    s = Scripted({"/feed": lambda i, q, b: (200, {"id": f"{PAGE}_{i}"})}, {"/published_posts": lambda: (200, {"data": []}),
                                                                           "/scheduled_posts": lambda: (200, {"data": []})})
    net.append(s)
    cfg = json.loads((a.dir / "config.json").read_text())
    cfg["platforms"]["facebook"]["sender"] = "api"
    (a.dir / "config.json").write_text(json.dumps(cfg))
    (a.dir / ".env").write_text(f"FB_PAGE_ID={PAGE}\nFB_PAGE_ACCESS_TOKEN=FAKE_page_token\nFB_GRAPH_HOST={s.host}\n")
    for k in range(16):
        sender.send_due(a.root, a.name, None, t(10 + k // 4, 15 * (k % 4)))
    assert s.n("/feed") == 0, (s.n("/feed"), fileio.read_rows(a.ig / lost_answer.LEDGER))


@pytest.mark.parametrize("found", [True, False])
def test_v7_fb_every_record_deleted_pre_lookup(tmp_path, net, found):  # noqa: F811
    """Documented residual risk: every record deleted. The doc says the Graph path looks on the Page first."""
    box = {}

    def feed(i, q, b):
        box["msg"] = b.get("message")
        return (502, {"error": {"message": "x"}})
    listing = lambda: (200, {"data": ([{"id": f"{PAGE}_1", "message": box.get("msg", ""), "created_time": "2026-12-29T10:05:00+0000"}]  # noqa: E731
                                      if found and box else [])})
    s = Scripted({"/feed": feed}, {"/published_posts": listing, "/scheduled_posts": lambda: (200, {"data": []})})
    net.append(s)
    a = acct(tmp_path, s)
    pack_post(a, "text")
    approve_all(a)
    _drive(a, 10, 1)
    for p in _f(a).values():
        p.unlink(missing_ok=True)
    _drive(a, 11, 6)
    print("ALLGONE found=%s posts=%d" % (found, s.n("/feed")))
    if found:
        assert s.n("/feed") == 1
