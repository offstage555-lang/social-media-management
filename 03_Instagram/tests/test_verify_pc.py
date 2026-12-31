"""/tmp/VERIFY_PC.md: the wake risk R1 (just-in-time hand-off to Postiz, wake cleanup, late publishes), bugs 1-6, the
window warning. No network."""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from smm import approval, publisher, runner, setup_tools

TEAM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEAM / "tests"))
sys.path.insert(0, str(TEAM / "tools"))
import test_runner as T  # noqa: E402
from test_fix17 import _day_pack, _gap, acc, t  # noqa: E402,F401  (acc is a fixture)
from test_postiz import approve, pz  # noqa: E402,F401


@pytest.fixture
def jit(monkeypatch):
    monkeypatch.delenv("SMM_HORIZON_MIN", raising=False)        # the real default: 90 min


def ist(z):
    return datetime.fromisoformat(z.replace("Z", "+00:00")).astimezone(runner.TZ)


# ---------- R1: just-in-time ----------

def test_r1_posts_go_to_postiz_only_shortly_before_their_slot(acc, pz, jit):  # noqa: F811
    for n in (1, 2, 3):
        T._post(acc, n=n)
        approve(acc, n, "2026-12-21T08:30:00+05:30")
    ok, kind, note = runner.publish_due(acc, fake=False, now=t("2026-12-21T09:02:00+05:30"))
    assert pz.creates() == 1 and "2 approved, go to Postiz shortly before their slots" in note
    assert [ist(p["publishDate"]).strftime("%H:%M") for p in pz.posts.values()] == ["10:00"]
    for h in ("10:02", "11:02"):
        runner.publish_due(acc, fake=False, now=t(f"2026-12-21T{h}:00+05:30"))
    sends = [(r["time"], r["scheduled_at"]) for r in csv_rows(acc.board / "published.csv") if r["mode"] == "queue"]
    assert len(sends) == 3
    for at, slot in sends:                                       # never more than the horizon ahead of its slot
        assert datetime.fromisoformat(slot) - datetime.fromisoformat(at) <= timedelta(minutes=90)
    rep = runner.report(acc, t("2026-12-21T09:10:00+05:30"))
    assert "approve hai par Postiz mein nahi gaya" not in rep


def csv_rows(p):
    import csv
    return list(csv.DictReader(open(p)))


def test_r1_horizon_is_configurable_but_never_below_75_min(tmp_path, monkeypatch, jit):
    ig = tmp_path / "accounts" / "demo" / "instagram"
    ig.mkdir(parents=True)
    assert publisher.horizon(ig) == timedelta(minutes=90)
    (ig.parent / "postiz.json").write_text(json.dumps({"horizon_min": 120}))
    assert publisher.horizon(ig) == timedelta(minutes=120)
    (ig.parent / "postiz.json").write_text(json.dumps({"horizon_min": 10}))
    assert publisher.horizon(ig) == timedelta(minutes=75)


def test_r1_a_yes_must_still_be_valid_at_the_slot_and_the_post_is_offered_again(acc, pz, jit):  # noqa: F811
    """VERIFY_PC bug 2, as changed by full system round 2 B: the next slot the SYSTEM picks (10:52) is after the yes ends
    (10:30). The same version keeps the owner's yes (a signed system-move row to the slot + 1 h, within 14 days of his
    yes): never 'held' for a slot he did not choose. A yes that cannot be carried is asked again (test_full_layers)."""
    _day_pack(acc, day="2026-12-21", n=3)
    now = t("2026-12-19T10:30:00+05:30")
    pid, its = approval.pack_items(acc.ig, "2026-12-21", "igaming", now)
    approval.decide_pack(acc.ig, pid, by="owner", now=now)      # valid until 21 Dec 10:30
    ok, kind, note = runner.publish_due(acc, fake=False, now=t("2026-12-21T10:02:00+05:30"))
    assert "yes ends" not in note, note
    carried = [r for r in approval.rows(acc.ig) if r["by"] == approval.SYSTEM_BY]
    assert carried and all(approval.owner_yes_at(r) == approval._t(approval.rows(acc.ig)[0]["at"]) for r in carried)
    pend = approval.pending(acc.ig, "igaming", t("2026-12-21T10:40:00+05:30"))
    assert not [i for i in pend if i["kind"] == "post"]           # nothing asked again: the yes stands
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:45:00+05:30"))
    n = pz.creates()                                             # sent just in time on the carried yeses: each post
    queued = [r for r in __import__("smm_core.fileio", fromlist=["x"]).read_rows(acc.board / "postiz_log.csv") if r.get("mode") == "queue"]
    assert n >= 1 and n == len(pz.posts) == len(queued) == len({r["sha256"] for r in queued})   # each exactly once (C3-8)


def test_r1_a_publish_at_outside_the_window_is_refused(acc, pz):  # noqa: F811
    p = T._post(acc, n=1)
    p.write_text(p.read_text().replace("AI media:", "Publish at: 2026-12-22 02:00\nAI media:", 1))
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    r = publisher.prepare(acc.ig, p, "igaming", t("2026-12-21T09:30:00+05:30"))
    assert not r.ok and "outside the posting window" in r.reason


def _no_jobs(monkeypatch):
    monkeypatch.setattr(runner, "jobs", lambda: [])


def test_r1_first_tick_after_wake_takes_back_overdue_posts_before_any_job_even_paused(acc, pz, monkeypatch):  # noqa: F811
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))      # slot 10:52 in Postiz
    s = acc.state()
    s["last_tick"] = "2026-12-21T10:02:00+05:30"
    acc.save(s)
    (acc.board / "PAUSE").write_text("x by owner: stop\n")
    _no_jobs(monkeypatch)
    runner.tick(acc, t("2026-12-21T13:02:00+05:30"), fake=False)               # the PC slept 10:02-13:02
    assert not pz.posts                                                          # taken back, never fired late by us
    st = acc.state()
    assert st["offline"][-1]["from"].startswith("2026-12-21T10:02") and st["wake_cleanup"]["at"].startswith("2026-12-21T13:02")
    assert csv_rows(acc.board / "published.csv")[-1]["mode"] == "missed"


def test_r1_a_post_postiz_published_late_at_wake_is_recorded_and_reported(acc, pz, monkeypatch):  # noqa: F811
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))
    s = acc.state()
    s["last_tick"] = "2026-12-21T09:30:00+05:30"            # asleep from 09:30: the 10:52 slot was more than an hour in
    acc.save(s)
    for p in pz.posts.values():                                                  # real Postiz fired it as Docker started
        p.update(state="PUBLISHED", releaseURL="https://www.instagram.com/reel/x/")
    _no_jobs(monkeypatch)
    runner.tick(acc, t("2026-12-21T13:02:00+05:30"), fake=False)
    modes = [r["mode"] for r in csv_rows(acc.board / "published.csv")]
    assert modes[-2:] == ["published", "late"] and pz.creates() == 1
    rep = runner.report(acc, t("2026-12-21T13:10:00+05:30")).split("## Dikkat")[1]
    assert "der se post kiye" in rep


def test_r1_a_slot_in_the_first_hour_of_a_gap_is_on_time_and_a_killed_tick_is_no_gap(acc, pz, monkeypatch):  # noqa: F811
    T._post(acc, n=1)
    approve(acc, 1, "2026-12-21T09:00:00+05:30")
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))      # slot 10:52
    s = acc.state()
    s["last_tick"] = "2026-12-21T10:02:00+05:30"
    acc.save(s)
    for p in pz.posts.values():                                                  # posted on time, then the PC slept at 11:10
        p.update(state="PUBLISHED")
    _no_jobs(monkeypatch)
    runner.tick(acc, t("2026-12-21T14:02:00+05:30"), fake=False)
    assert [r["mode"] for r in csv_rows(acc.board / "published.csv")][-1] == "published"     # not "late"
    s = acc.state()
    s["last_tick"] = "2026-12-21T14:02:00+05:30"
    s["jobs"]["x"] = {"started": "2026-12-21T15:02:00+05:30", "status": "running"}            # the 15:02 tick was killed
    acc.save(s)
    runner.tick(acc, t("2026-12-21T16:02:00+05:30"), fake=False)
    assert len(acc.state()["offline"]) == 1                                          # 15:02 -> 16:02 is no gap


# ---------- bug 1: after 48 h+ off, one fresh pack, no contradiction ----------

def test_bug1_missed_posts_with_an_expired_yes_come_back_as_one_pack(acc, pz, monkeypatch):  # noqa: F811
    _day_pack(acc, day="2026-12-21", n=3)
    now = t("2026-12-21T09:00:00+05:30")
    pid, _ = approval.pack_items(acc.ig, "2026-12-21", "igaming", now)
    approval.decide_pack(acc.ig, pid, by="owner", now=now)
    runner.publish_due(acc, fake=False, now=t("2026-12-21T10:00:00+05:30"))
    assert pz.creates() == 3
    _gap(acc, "2026-12-21T10:05+05:30", "2026-12-23T21:05+05:30")             # off for 59 h
    runner.publish_due(acc, fake=False, now=t("2026-12-23T21:05:00+05:30"))
    assert not pz.posts and pz.creates() == 3                                   # taken back, not resent on a dead yes
    later = t("2026-12-23T21:10:00+05:30")
    rep = runner.report(acc, later)
    karna = rep.split("## Karna hai")[1].split("## Kaise hoga")[0]
    assert karna.count("relist --pack 2026-12-21") == 1 and "3 post ki haan nahi bachi" in karna
    assert "abhi baaki" not in rep and "Postiz mein nahi gaya" not in rep
    assert len(approval.relist_pack(acc.ig, "2026-12-21", "igaming", later)) == 3
    pid2, its = approval.pack_items(acc.ig, "2026-12-21", "igaming", later)
    assert len(its) == 3
    approval.decide_pack(acc.ig, pid2, by="owner", now=later)
    monkeypatch.delenv("SMM_HORIZON_MIN", raising=False)
    runner.publish_due(acc, fake=False, now=t("2026-12-23T21:15:00+05:30"))
    assert [ist(p["publishDate"]).strftime("%d %H:%M") for p in pz.posts.values()] == ["23 22:00"]   # just in time, in the window


# ---------- bugs 3, 4, 6 and the window note ----------

def test_bug3_script_check_respects_host_on_screen_no():
    import script_check
    base = "Talent: host\nMain keyword: payments\n"
    assert any("Name keywords" in w for w in script_check.check(base, "", ".", "igaming")[1])
    off = "Talent: host\nHost on screen: no\nMain keyword: payments\n"
    assert not any("Name keywords" in w for w in script_check.check(off, "", ".", "igaming")[1])


def test_bug4_linux_need_line_points_to_rclone(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setattr(setup_tools, "find_drive_inputs", lambda c: {})
    ctx = setup_tools.Ctx("demo", yes=True, out=lambda *a: None)
    doc = setup_tools.run(ctx, only="drive-folders")
    note = {r["id"]: r for r in doc["tools"]}["drive-folders"]["note"]
    assert "rclone.org" in note and "drive.google.com" not in note, note


def test_bug6_hashtag_cap_reads_the_same_everywhere_and_titles_do_not_count():
    import compliance_check as cc
    want = "at most 4 hashtags: 0-2 topic tags + the host's 2 name tags"
    for f in ("rules/PLAYBOOK.md", "skills/ig-26-caption-writing.md", "skills/ig-27-seo-optimization.md", "../02_Common_Teams/engine/smm_core/checker.py"):
        text = (TEAM / f).read_text()
        assert want in text.replace("At most", "at most"), f
        assert "max 5 total" not in text and "More than 5 hashtags" not in text, f
    post = runner._fake_pack_post(1, "W x").replace("# Reel:", "# Reel #5:", 1).replace(
        "## Hashtags\n#igaming", "## Hashtags\n#igaming #payments #HarshRajPandey #HarshPandey")
    fails, _, _ = cc.check(post, cc.load_rules("", ""), ["igaming"])
    assert not [f for f in fails if "hashtags" in f], fails
    over = post.replace("#payments", "#payments #compliance")
    msg = [f for f in cc.check(over, cc.load_rules("", ""), ["igaming"])[0] if "hashtags" in f]
    assert msg and want in msg[0]


def test_window_that_wraps_midnight_is_reported(acc):  # noqa: F811
    cfg = json.loads((acc.dir / "postiz.json").read_text())
    cfg["window"] = {"instagram": "22:00-02:00"}
    (acc.dir / "postiz.json").write_text(json.dumps(cfg))
    assert publisher.slot_table(acc.ig)[0] == "10:00"
    assert "wraps past midnight" in runner.report(acc, t("2026-12-21T10:00:00+05:30")).split("## Dikkat")[1]


def test_docs_say_postiz_starts_with_the_pc_and_the_first_tick_cleans_up():
    g = (TEAM.parent / "INSTALL_GUIDE.md").read_text()
    assert "just-in-time" in g.lower() and "first tick" in g and "Start Docker Desktop when you sign in" in g
    assert "StartWhenAvailable" in g
