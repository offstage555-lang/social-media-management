"""The upload-pack checker (yt.post_check): YouTube limits, owner rules, niche pack."""
import pytest

from helpers import activate_test_profile, example
from yt import post_check


@pytest.fixture(autouse=True)
def prof(tmp_path):
    activate_test_profile(tmp_path)


def long_post(**kw):
    return example("YT-26-upload-pack/good_long.md", **kw)


def test_good_long_and_short_pass():
    assert post_check.check(long_post(), None) == []
    assert post_check.check(example("YT-26-upload-pack/good_short.md"), None) == []


def test_engine_checker_dispatches_to_youtube():
    from smm_core import checker
    assert checker.check(long_post(), regulated=None) == []                # bridged or patched: never Instagram's rules


@pytest.mark.parametrize("old,new,msg", [
    ("Kind: long", "Kind: video", "Kind: long|short"),
    ("Made for kids: no", "Made for kids: yes", "Made for kids: no"),
    ("AI media: no", "AI media: yes", "AI label"),
    ("Paid promotion: no", "Paid promotion: maybe", "Paid promotion"),
    ("Guest consent: yes\nCollab invite: no", "Guest consent: pending\nCollab invite: yes", "Guest consent"),
    ("Cover: ep1_thumb.png", "Cover: none", "needs 'Cover"),
    ("Media: ep1.mp4", "Media: ../ep1.mp4", "plain file name"),
    ("## Title\nWhy a third", "## Title\n<b>Why</b> a third", "'<' or '>'"),
    ("## Title\nWhy a third of new customers leave in week one", "## Title\n" + "x" * 101, "characters (1-100)"),
    ("## Title\nWhy a third of new customers leave in week one", "## Title\nWhy customers leave #churn", "hashtag"),
    ("THIRD GONE FAST", "ONE IN THREE CUSTOMERS GONE", "thumbnail text has 5 words"),
    ("00:00 Why customers leave in week one\n04:00", "00:05 Why customers leave in week one\n04:00", "first chapter must start at 00:00"),
    ("04:00 The decision that cost the most\n12:00", "04:00 Intro\n12:00", "says nothing"),
])
def test_rules_block(old, new, msg):
    text = long_post()
    assert old in text, old
    probs = post_check.check(text.replace(old, new), None)
    assert any(msg in p for p in probs), probs


def test_chapters_need_three_and_ten_seconds():
    assert any("at least 3" in p for p in post_check.chapter_problems("00:00 A\n01:00 B"))
    assert any("under 10 s" in p for p in post_check.chapter_problems("00:00 A\n00:05 B\n01:00 C"))
    assert post_check.chapter_problems("00:00 A\n01:00 B\n1:02:00 C") == []


def test_tags_500_characters_with_quote_rule():
    assert post_check.tags_chars(["a b"]) == 5
    text = long_post().replace("## Tags\n", "## Tags\n" + ", ".join(["long tag words"] * 40) + ", ")
    assert any("characters in all" in p for p in post_check.check(text, None))


def test_host_name_rule_from_the_profile_blocks():
    text = long_post()
    no_kw = text.replace(", Alex Rivera, Alex", "")
    assert any("host name keywords missing" in p for p in post_check.check(no_kw, None))
    no_tag = text.replace(" #AlexRivera", "")
    assert any("host name hashtags missing" in p for p in post_check.check(no_tag, None))
    no_name = text.replace("in conversation with Alex Rivera.", "in conversation.")
    assert any("host name missing in ## Description" in p for p in post_check.check(no_name, None))
    guest_only = no_kw.replace("Talent: host + guest", "Talent: guest").replace(" #AlexRivera", "")
    assert not any("host name" in p for p in post_check.check(guest_only, None))


def test_no_hosts_in_profile_means_no_name_rule(tmp_path):
    from conftest import PROFILE
    p = dict(PROFILE, hosts=[])
    activate_test_profile(tmp_path / "x", p)
    text = long_post().replace(", Alex Rivera, Alex", "").replace(" #AlexRivera", "")
    assert post_check.check(text, None) == []


def test_niche_pack_applies():
    text = long_post().replace("## Pinned comment\n", "## Pinned comment\nUse bonus code X. ")
    assert any("bonus code" in p.lower() for p in post_check.check(text, "igaming"))
    assert any("blocked hashtag" in p for p in post_check.check(long_post().replace("#Onboarding", "#CasinoNews"), "igaming"))


def test_sender_fields_for_postiz_and_api():
    f = post_check.youtube_fields(long_post())
    assert f["kind"] == "long" and f["privacy"] == "public" and f["thumbnail"] == "ep1_thumb.png"
    assert "Alex" in f["tags"] and f["title"].startswith("Why a third")
    assert "00:00 Why customers leave" in f["description"] and "#AlexRivera" in f["description"]
    assert f["titles_ab"] and f["playlist"] == "Interviews"


def test_warnings_never_block():
    w = post_check.warnings(long_post().replace("## Title\nWhy a third of new customers leave in week one",
                                                 "## Title\nWhy do a third of all our new customers leave in the very first week, and what fixes it?"))
    assert any("question" in x for x in w) and any("aim" in x for x in w)
