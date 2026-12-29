"""FD-01: the posts-a-day ramp and the publisher's per-day slots."""
from datetime import date, datetime, timedelta, timezone

import pytest

from helpers import activate_test_profile
from fb import ramp


@pytest.fixture
def fb(tmp_path):
    d = activate_test_profile(tmp_path)
    (d / "facebook" / "board").mkdir(parents=True)
    (d / "facebook" / "data").mkdir(parents=True)
    return d / "facebook"


def published(fb, start: date):
    (fb / "board" / "published.csv").write_text("time,path,sha256,mode,scheduled_at,postiz_post_id,note\n"
                                                f"{start}T10:00:00+00:00,pack/w/d/post_1.md,s1,queue,{start}T11:15:00+00:00,p1,\n")


def posts(fb, rows):
    lines = ["post_id,created_time,kind,length_s,permalink,snapshot,views,unique_views,engagements,video_view_time_s,comments,shares,reactions,pulled_at"]
    lines += [f"p{i},{d}T10:00:00+00:00,reel,30,,D7,{v},,,,,,," for i, (d, v) in enumerate(rows)]
    (fb / "data" / "FB_posts.csv").write_text("\n".join(lines) + "\n")


def test_stages_3_then_6(fb):
    s = date(2027, 1, 4)
    assert ramp.cap(fb, s) == 3                          # no post yet: week 1
    published(fb, s)
    assert ramp.cap(fb, s + timedelta(days=13)) == 3
    assert ramp.cap(fb, s + timedelta(days=14)) == 6
    assert ramp.cap(fb, s + timedelta(days=27)) == 6
    assert ramp.cap(fb, s + timedelta(days=28)) == 6      # no numbers: unchanged


def test_up_while_views_per_post_hold_and_down_when_they_drop(fb):
    s = date(2027, 1, 4)
    published(fb, s)
    w = lambda n: s + timedelta(days=7 * n + 1)          # noqa: E731
    posts(fb, [(w(2), 100)] * 3 + [(w(3), 100)] * 3 + [(w(4), 95)] * 3 + [(w(5), 90)] * 3)
    assert ramp.cap(fb, s + timedelta(days=35)) == 8
    assert ramp.cap(fb, s + timedelta(days=42)) == 10
    posts(fb, [(w(2), 100)] * 3 + [(w(3), 100)] * 3 + [(w(4), 40)] * 3)
    assert ramp.cap(fb, s + timedelta(days=35)) == 4


def test_never_above_posts_per_day_and_off_means_posts_per_day(tmp_path):
    from conftest import PROFILE
    import json
    p = json.loads(json.dumps(PROFILE))
    p["posts_per_day"] = 5
    p["platforms"]["facebook"]["ramp"] = "off"
    d = activate_test_profile(tmp_path, p)
    assert ramp.cap(d / "facebook", date(2027, 1, 4)) == 5
    p["platforms"]["facebook"]["ramp"] = "on"
    p["posts_per_day"] = 2
    d = activate_test_profile(tmp_path / "b", p)
    assert ramp.cap(d / "facebook", date(2027, 1, 4)) == 2


def test_publisher_gives_at_most_the_days_cap_of_slots_15_min_after_the_window(fb):
    from smm_core import publisher
    times = publisher.slot_table(fb, "facebook")
    assert times[0] == "09:15" and len(times) == 16                     # window 09:00-22:00, FB offset 15 min
    now = datetime(2027, 1, 4, 8, 0, tzinfo=timezone.utc)
    taken, got = set(), []
    for _ in range(5):
        sl = publisher.next_slot(fb, now, "facebook", taken=set(taken))
        taken.add(sl.astimezone(publisher.TZ).isoformat()[:16])
        got.append(sl.astimezone(publisher.TZ))
    days = [g.date() for g in got]
    assert days.count(days[0]) == 3                                   # ramp week 1: 3 feed posts (VERIFY_FB M3, L8)
    assert days[4] > days[0]
    story = publisher.next_slot(fb, now, "facebook", taken=set(taken), group="story")
    assert story.astimezone(publisher.TZ).date() == days[0]          # the story has its own slot that day


def test_explain_says_the_week_and_the_cap(fb):
    assert "week 1" in ramp.explain(fb, date(2027, 1, 4))
