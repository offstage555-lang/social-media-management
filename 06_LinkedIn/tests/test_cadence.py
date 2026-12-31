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


# ---------- round 6 (B R5-M1): one newsletter edition per 2-week cycle, from week 1, never bunched ----------

def _hand(a, at):
    from li import hand
    from smm_core import profile, runner
    profile.activate(a.dir)
    return hand.due(a.root, a.name, None, runner.now_ist(at))


def _nl_slots(a):
    from li import hand
    return sorted(w["scheduled_at"][:10] for w in hand.waiting(a.ig) if w["kind"] == "newsletter")


def test_r6_b_first_edition_goes_in_week_1_even_with_a_host_post_that_day_and_never_two_in_a_cycle(tmp_path):
    """B's repro: edition 1 (pack of 28 Dec, yes 29 Dec 11:05) was queued for 11 Jan because the HOST post of 29
    Dec held the same slot; edition 2 (pack of 5 Jan) then took 12 Jan: none in weeks 1-2, two on 11-12 Jan."""
    a = make_account(tmp_path)
    host = pack_post(a, "text", n=1, day="2026-12-29")
    pack_post(a, "newsletter", n=3, day="2026-12-28")
    approve_all(a, "2026-12-29T05:35:00+00:00")                                  # 11:05 account time
    r = publisher.prepare(a.ig, host, None, datetime.fromisoformat("2026-12-29T05:40:00+00:00"), strict_media=False)
    assert r.ok, r.reason
    fileio.append_row(a.ig / "board" / "published.csv", ["time", "path", "sha256", "mode", "scheduled_at", "note"],
                      {"time": "2026-12-29T05:40:00+00:00", "path": host.relative_to(a.ig).as_posix(),
                       "sha256": __import__("smm_core.approval", fromlist=["x"]).file_hash(host), "mode": "queue", "scheduled_at": r.payload["scheduled_at"]})
    _hand(a, "2026-12-29T05:45:00+00:00")
    assert _nl_slots(a) == ["2026-12-29"]                                         # week 1, its own time
    nl_t = [w["scheduled_at"] for w in __import__("li.hand", fromlist=["x"]).waiting(a.ig)][0]
    assert nl_t[11:16] != r.payload["scheduled_at"][11:16]
    pack_post(a, "newsletter", n=2, day="2027-01-05")                            # edition 2, made in week 2
    approve_all(a, "2027-01-05T05:00:00+00:00")
    _hand(a, "2027-01-05T05:30:00+00:00")
    assert _nl_slots(a) == ["2026-12-29", "2027-01-11"]                           # cycle 2's Monday, not week 2
    pack_post(a, "newsletter", n=4, day="2027-01-06")                            # a third one: never a 2nd in cycle 2
    approve_all(a, "2027-01-06T05:00:00+00:00")
    _hand(a, "2027-01-06T05:30:00+00:00")
    got = _nl_slots(a)
    assert "2027-01-12" not in got and len([x for x in got if "2027-01-11" <= x <= "2027-01-24"]) == 1, got
    days = [date.fromisoformat(x) for x in got]
    assert all((b - a_).days >= cadence.NL_GAP for a_, b in zip(days, days[1:], strict=False)), got


def test_r6_b_a_missed_edition_is_reported_and_moves_inside_its_cycle_never_doubled(tmp_path):
    from li import li_jobs
    a = make_account(tmp_path)
    assert li_jobs.newsletter_missed(a.ig, datetime.fromisoformat("2026-12-29T05:00:00+00:00")) == ""   # its Tuesday
    line = li_jobs.newsletter_missed(a.ig, datetime.fromisoformat("2026-12-31T05:00:00+00:00"))
    assert "2026-12-28/2026-12-29" in line and "2027-01-10" in line
    pack_post(a, "newsletter", n=3, day="2026-12-31")
    approve_all(a, "2026-12-31T05:00:00+00:00")
    _hand(a, "2026-12-31T05:30:00+00:00")
    assert _nl_slots(a) == ["2026-12-31"]                                         # the next free weekday, same cycle
    assert li_jobs.newsletter_missed(a.ig, datetime.fromisoformat("2027-01-01T05:00:00+00:00")) == ""
    pack_post(a, "newsletter", n=2, day="2027-01-05")
    approve_all(a, "2027-01-05T05:00:00+00:00")
    _hand(a, "2027-01-05T05:30:00+00:00")
    got = _nl_slots(a)
    assert got == ["2026-12-31", "2027-01-11"], got                               # 11 days later: cycle 2, never doubled


def test_r6_a_draft_is_aged_by_the_date_in_its_name_not_a_reset_mtime(tmp_path, monkeypatch):
    """21-day run, round 6: the 17 Jan newsletter draft looked 'older than 7 days' by its file time (copied folder),
    so the cycle-2 edition was never packed. The date in the name counts; a future date never does."""
    import os
    from li import li_jobs
    from smm_core import fileio
    a = make_account(tmp_path)
    (a.ig / "scripts").mkdir(parents=True, exist_ok=True)
    f = a.ig / "scripts" / "LI_newsletter_2027-01-17_edition.md"
    f.write_text("x")
    os.utime(f, (1.0e9, 1.0e9))                                                  # 2001
    monkeypatch.setattr(fileio, "utcnow", lambda: datetime.fromisoformat("2027-01-18T05:00:00+00:00"))
    assert "scripts/LI_newsletter_2027-01-17_edition.md" in li_jobs.unpacked_drafts(a)
    g = a.ig / "scripts" / "LI_newsletter_2027-03-01_edition.md"
    g.write_text("x")
    os.utime(g, (1.0e9, 1.0e9))
    assert "scripts/LI_newsletter_2027-03-01_edition.md" not in li_jobs.unpacked_drafts(a)
