"""Round-8: a rewrite with the same media must never go out while the first version may be live
(lost / unsure / checking / held / owner_posted / owner resend pending)."""
import pytest

from fbtest import approve_all, pack_post, review
from fb import fb_jobs, sender
from smm_core import approval, fileio, runner
from test_verify_fb_round2 import PAGE, Scripted, acct, net, t  # noqa: F401

EMPTY = {"/published_posts": lambda: (200, {"data": []}), "/scheduled_posts": lambda: (200, {"data": []})}


def _photos(s):
    return s.n("/photos")


def _rewrite(a, f1):
    f2 = f1.parent / "post_2.md"
    f2.write_text(f1.read_text().replace("Customer onboarding in one line", "Customer onboarding, in one line", 1).replace("# FB post 1", "# FB post 2", 1))
    review(a)
    return f2


def _drive(a, h0, hours):
    for k in range(hours * 4):
        sender.send_due(a.root, a.name, None, t(h0 + k // 4, 15 * (k % 4)))


@pytest.mark.parametrize("then", ["held", "owner_posted", "owner_resend_pending", "checking"])
def test_v8_fb_same_media_rewrite_after_lost(tmp_path, net, then):  # noqa: F811
    s = Scripted({"/photos": lambda i, q, b: (502, {"error": {"message": "x"}})}, EMPTY)
    net.append(s)
    a = acct(tmp_path, s)
    f1 = pack_post(a, "photo", n=1)
    approve_all(a)
    _drive(a, 10, 1 if then == "checking" else 8)
    acc = runner.Account(a.name, a.root)
    if then == "owner_posted":
        fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "posted")
    elif then == "owner_resend_pending":
        fb_jobs.answer_question(acc, sender.held(a.ig)[0]["qid"], "resend")
    n0 = _photos(s)
    f2 = _rewrite(a, f1)
    sha2 = approval.file_hash(f2)
    tnow = runner.now_ist("2026-12-29T19:00:00+00:00")
    pend = [i for i in approval.pending(a.ig, None, tnow) if i.get("path", "").endswith("post_2.md")]
    ready = [i for i in pend if i.get("ready")]
    for i in ready:                                       # even if offered, record the yes and see if a sender takes it
        approval.decide(a.ig, i["id"], "yes", by="owner: yes", now=tnow)
    _drive(a, 19, 3)
    sent2 = [r for r in fileio.read_rows(sender.log(a.ig)) if r.get("sha256") == sha2]
    sha1 = approval.file_hash(f1)
    print("SENDS", then, {k: [r["status"] for r in fileio.read_rows(sender.log(a.ig)) if r.get("sha256") == v][-4:] for k, v in (("A", sha1), ("B", sha2))}, _photos(s), n0)
    extra = _photos(s) - n0 - (1 if then == "owner_resend_pending" else 0)
    print("CASE", then, "offered-ready", bool(ready), [i.get("problems") for i in pend][:1]); assert extra <= 0 and not [r for r in sent2 if r.get("status") == "sending"], (then, bool(ready), extra, sent2[:2])


def test_v8_fb_both_approved_before_the_loss(tmp_path, net):  # noqa: F811
    """A and its same-media rewrite B are both approved; A's answer is lost; B must not go out on the next tick."""
    s = Scripted({"/photos": lambda i, q, b: (502, {"error": {"message": "x"}})}, EMPTY)
    net.append(s)
    a = acct(tmp_path, s)
    f1 = pack_post(a, "photo", n=1)
    approve_all(a)
    _ = _rewrite(a, f1)
    tnow = runner.now_ist("2026-12-29T10:00:00+00:00")
    # force a yes on B the way an earlier pack yes would have recorded it (B offered before A was sent)
    it = approval.find(a.ig, next(i["id"] for i in approval.items(a.ig) if i["path"].endswith("post_2.md")))
    if it:
        approval.decide(a.ig, it["id"], "yes", by="owner: yes", now=tnow, item=it)
    _drive(a, 10, 6)
    assert _photos(s) == 1, _photos(s)
