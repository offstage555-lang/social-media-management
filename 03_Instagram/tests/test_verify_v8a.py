"""Round-8 IG: a lost Postiz create (mode 'lost') or owner_posted counts as taken for a same-media rewrite."""
import os
import time

import pytest

from smm import approval, runner
from smm_core import questions
from test_postiz import NOW, acc, approve, pz  # noqa: F401
import test_runner as T


@pytest.mark.parametrize("then", ["lost", "posted"])
def test_v8_ig_same_media_rewrite_after_lost_create(acc, pz, then):  # noqa: F811
    p1 = T._post(acc, n=1)
    approve(acc)
    pz.fail_next = [502]
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    for h in (12, 13):
        runner.publish_due(acc, fake=False, now=runner.now_ist(f"2026-12-21T{h}:00:00+05:30"))
    if then == "posted":
        q = next(q for q in questions.open_questions(acc.name) if q["id"].startswith("PQ-send-"))
        assert questions.done(acc.name, q["id"], "posted")[0] == 0
    p2 = p1.parent / "post_2.md"                              # a rewrite of the same video (same media names)
    p2.write_text(p1.read_text().replace("\n", "\n", 1) + "\n")
    t = time.time() + 5
    os.utime(p2, (t, t))
    (acc.ig / "checks" / "IG_pack_2.md").write_text("2026-W52/post_2.md: PASS score 8\n")
    now = runner.now_ist("2026-12-21T14:00:00+05:30")
    its = [i for i in approval.pending(acc.ig, "igaming", now) if i["path"].endswith("post_2.md")]
    for i in its:
        if i.get("ready"):
            approval.decide(acc.ig, i["id"], "yes", "owner", now=now)
    for h in (14, 15, 16):
        runner.publish_due(acc, fake=False, now=runner.now_ist(f"2026-12-21T{h}:00:00+05:30"))
    allit = [i for i in approval.items(acc.ig, "igaming") if i["path"].endswith("post_2.md")]
    sm = approval.sent_media(acc.ig)
    print("SENTMEDIA", then, sm)
    assert any(v.endswith("post_1.md") for v in sm.values()), sm
    print("ITEMS", then, [(i.get("ready"), i.get("problems")) for i in allit])
    print("CASE", then, [(i.get("ready"), i.get("problems")[-1:] if i.get("problems") else []) for i in its], len(pz.posts))
    assert not pz.posts, (then, len(pz.posts))
