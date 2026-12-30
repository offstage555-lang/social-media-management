"""LD-02: host 3 a week for 4 weeks then 4, Page 3 a week, max 1 a day per author, one fixed slot per author on the :45
lane (never twice within 24 h), the newsletter every 2 weeks; through the engine publisher's group hooks."""
import json
from datetime import date, datetime, timedelta

from conftest import PROFILE, make_account
from litest import approve_all, pack_post
from li import cadence
from smm_core import fileio, publisher


def test_week_counts_ramp_and_days(tmp_path):
    a = make_account(tmp_path)
    mon = date(2026, 12, 28)                       # the cadence start in the test profile
    days = lambda author, d0: [d0 + timedelta(days=i) for i in range(7) if cadence.day_cap(a.ig, d0 + timedelta(days=i), author)]  # noqa: E731
    assert [d.strftime("%a") for d in days("host", mon)] == ["Tue", "Wed", "Thu"]
    assert [d.strftime("%a") for d in days("page", mon)] == ["Mon", "Wed", "Fri"]
    week5 = mon + timedelta(days=28)
    assert [d.strftime("%a") for d in days("host", week5)] == ["Tue", "Wed", "Thu", "Fri"]
    assert len(days("page", week5)) == 3
    assert cadence.day_cap(a.ig, mon - timedelta(days=1), "host") == 0
    assert cadence.newsletter_day(a.ig, mon) and cadence.newsletter_day(a.ig, mon + timedelta(days=1))
    assert not cadence.newsletter_day(a.ig, mon + timedelta(days=2)) and not cadence.newsletter_day(a.ig, mon + timedelta(days=7))
    assert cadence.newsletter_day(a.ig, mon + timedelta(days=14))
    assert "host 3 a week" in cadence.explain(a.ig, mon)


def test_profile_can_set_the_counts_and_page_off(tmp_path):
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"].update(posts_per_week={"host": 2, "page": 5})
    a = make_account(tmp_path, prof=prof)
    mon = date(2026, 12, 28)
    assert sum(cadence.day_cap(a.ig, mon + timedelta(days=i), "host") for i in range(7)) == 2
    assert sum(cadence.day_cap(a.ig, mon + timedelta(days=i), "page") for i in range(7)) == 5
    prof["platforms"]["linkedin"].update(company_page="", lead_profile="host")
    b = make_account(tmp_path / "b", prof=prof)
    assert sum(cadence.day_cap(b.ig, mon + timedelta(days=i), "page") for i in range(7)) == 0


def test_one_slot_per_author_on_the_lane_and_24h_apart(tmp_path):
    a = make_account(tmp_path)
    times = publisher.slot_table(a.ig)
    h, p = cadence.author_time("host", times), cadence.author_time("page", times)
    assert h != p and h.endswith(":45") and p.endswith(":45")
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"].update(host_time="15:00", page_time="10:10")
    b = make_account(tmp_path / "b", prof=prof)
    assert cadence.author_time("host", publisher.slot_table(b.ig)) == "14:45"
    assert cadence.author_time("page", publisher.slot_table(b.ig)) == "09:45"


def test_publisher_gives_each_author_its_own_slot_and_never_two_a_day(tmp_path):
    a = make_account(tmp_path)
    posts = [pack_post(a, "text", n=1), pack_post(a, "page", n=2), pack_post(a, "video", n=3)]
    approve_all(a)
    now = datetime.fromisoformat("2026-12-29T10:00:00+00:00")
    slots, extra = {}, set()
    for p in posts:
        r = publisher.prepare(a.ig, p, None, now, dry=True, strict_media=False, extra_taken=extra)
        assert r.ok, r.reason
        slots[p.name] = fileio.parse_time(r.payload["scheduled_at"])
        extra.add(publisher._slot_key(r.payload["scheduled_at"]))
        fileio.append_row(a.ig / "board" / "published_dryrun.csv", ["time", "path", "sha256", "mode", "scheduled_at", "note"],
                          {"time": now.isoformat(), "path": p.relative_to(a.ig).as_posix(), "sha256": r.payload["sha256"], "mode": "dry-run",
                           "scheduled_at": r.payload["scheduled_at"], "note": ""})
    host1, page, host2 = slots["post_1.md"], slots["post_2.md"], slots["post_3.md"]
    assert host1.date() != host2.date() and abs((host2 - host1).total_seconds()) >= 24 * 3600
    assert host1.strftime("%a") in ("Tue", "Wed", "Thu") and page.strftime("%a") in ("Mon", "Wed", "Fri")
    assert {s.minute for s in slots.values()} == {45}


def test_the_cadence_start_is_written_once_by_python_never_by_an_agent(tmp_path, monkeypatch):
    """E2E 30 Dec 2026: an agent's checker computing the cadence wrote config.json inside the sandbox (reverted, the
    weekly plan failed). start() only reads; ensure_start() writes once, never under SMM_AGENT_RUN."""
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"].pop("cadence_start")
    a = make_account(tmp_path, prof=prof)
    cfg = a.ig / "config.json"
    before = cfg.read_text()
    assert cadence.start(a.ig, date(2027, 1, 4)) == date(2027, 1, 4) and cfg.read_text() == before
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    cadence.ensure_start(a.ig, date(2027, 1, 4))
    assert cfg.read_text() == before
    monkeypatch.delenv("SMM_AGENT_RUN")
    cadence.ensure_start(a.ig, date(2027, 1, 4))
    cadence.ensure_start(a.ig, date(2027, 1, 9))
    assert json.loads(cfg.read_text())["li_cadence_start"] == "2027-01-04"
    assert cadence.start(a.ig, date(2027, 2, 1)) == date(2027, 1, 4)
