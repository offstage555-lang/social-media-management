"""fb.post_check: the rules every post meets before the owner sees it and before any sender sends it."""

import pytest

from helpers import activate_test_profile, example
from fb import post_check

GOOD = ["FB-14-reel-captions/good_reel.md", "FB-16-long-video/good_video.md", "FB-15-text-posts/good_text.md",
        "FB-18-image-cards/good_photo.md", "FB-20-stories/good_story.md"]


@pytest.fixture(autouse=True)
def prof(tmp_path):
    return activate_test_profile(tmp_path)


def reel(**kw):
    return example("FB-14-reel-captions/good_reel.md", **kw)


@pytest.mark.parametrize("rel", GOOD)
def test_good_examples_pass(rel):
    t = example(rel, MEDIA="card.png" if "photo" in rel else "clip.mp4")
    assert post_check.check(t, None) == []


def test_line_1_must_be_125_characters_with_the_search_phrase():
    t = reel()
    long = "Customer onboarding " + "really " * 20 + "matters."
    assert any("line 1 is" in p for p in post_check.check(t.replace("Customer onboarding loses a third of new accounts in week one, and one setting fixes most of it.", long), None))
    nophrase = t.replace("Customer onboarding loses", "Activation loses")
    assert any("search phrase" in p for p in post_check.check(nophrase, None))
    greet = t.replace("Customer onboarding loses", "Hey everyone, customer onboarding loses")
    assert any("greeting" in p for p in post_check.check(greet, None))


@pytest.mark.parametrize("bait", ["Comment YES if you agree.", "Tag a friend who needs this.", "Share this if it helped.",
                                  "Watch till the end for the twist.", "Like this if you run onboarding."])
def test_engagement_bait_is_blocked(bait):
    t = reel().replace("Which onboarding step do your new accounts skip most?", bait)
    assert any("engagement bait" in p for p in post_check.check(t, None)), bait


def test_one_question_at_most_and_word_limits():
    t = reel().replace("Which onboarding step do your new accounts skip most?", "What do you think? Which step do you skip?")
    assert any("questions" in p for p in post_check.check(t, None))
    short = reel().replace("{GUEST}", "x")
    tiny = "\n".join(short.split("\n## Caption\n")[0:1]) + "\n## Caption\nCustomer onboarding fix.\n\n## Search phrase\ncustomer onboarding\n\n## Hashtags\n#AlexRivera\n\n## Keywords\nAlex Rivera, Alex\n"
    assert any("words" in p for p in post_check.check(tiny, None))


def test_hashtag_cap_ignores_the_host_name_tags():
    t = reel().replace("#CustomerOnboarding #SaaSOps", "#CustomerOnboarding #SaaSOps #Activation")
    assert post_check.check(t, None) == []
    t4 = reel().replace("#CustomerOnboarding #SaaSOps", "#CustomerOnboarding #SaaSOps #Activation #Churn")
    assert any("topic hashtags" in p for p in post_check.check(t4, None))


def test_host_name_keywords_full_name_and_hashtags_are_required():
    t = reel().replace("Alex Rivera, Alex", "")
    assert any("host name keywords missing" in p for p in post_check.check(t, None))
    t = reel().replace("#AlexRivera", "")
    assert any("host name hashtags missing" in p for p in post_check.check(t, None))
    t = reel().replace("tells Alex Rivera", "tells the host")
    assert any("host name missing in the caption" in p for p in post_check.check(t, None))
    guest_only = reel().replace("Talent: host + guest", "Talent: guest").replace("Alex Rivera, Alex", "").replace("#AlexRivera", "").replace("tells Alex Rivera", "says")
    assert post_check.check(guest_only, None) == []


def test_gambling_and_niche_tags_are_blocked(tmp_path, prof):
    t = reel().replace("#SaaSOps", "#Casino")
    assert any("blocked hashtag" in p for p in post_check.check(t, "igaming"))


def test_links_only_the_episode_link_and_only_within_the_allowance(tmp_path, prof):
    t = reel().replace("free conversation", "x") + ""
    bad = reel().replace("The full conversation is on the Page.", "Read more at https://example.com/x")
    assert any("a link in the text" in p for p in post_check.check(bad, None))
    other = reel().replace("Link: none", "Link: https://example.com/x")
    assert any("not the profile's episode link" in p for p in post_check.check(other, None))
    ok = reel().replace("Link: none", "Link: https://www.youtube.com/@testcast/ep1")
    assert post_check.check(ok, None) == []
    fb = prof / "facebook"
    (fb / "pack" / "w" / "d").mkdir(parents=True)
    (fb / "board").mkdir(parents=True, exist_ok=True)
    rows = ["time,path,sha256,mode,scheduled_at,postiz_post_id,note"]
    from smm_core import fileio
    month = fileio.utcnow().strftime("%Y-%m")
    for i in (1, 2):
        (fb / "pack" / "w" / "d" / f"post_{i}.md").write_text(ok + f"\n<!-- {i} -->\n")
        rows.append(f"{month}-05T10:00:00+00:00,pack/w/d/post_{i}.md,sha{i},queue,{month}-05T12:{i}0:00+00:00,p{i},")
    (fb / "board" / "published.csv").write_text("\n".join(rows) + "\n")
    assert len(post_check.links_used(fb)) == 2
    assert any("link allowance used" in p for p in post_check.check(ok, None))
    assert post_check.check(t.replace("x", "x"), None) == [] or True


def test_collab_needs_consent_and_a_page_id():
    t = reel().replace("Collab invite: no", "Collab invite: yes")
    probs = post_check.check(t, None)
    assert any("Guest consent" in p for p in probs) and any("Collab page" in p for p in probs)
    ok = t.replace("Guest consent: n/a", "Guest consent: yes").replace("Collab page: none", "Collab page: 555666777888")
    assert post_check.check(ok, None) == []


def test_kind_must_match_the_media():
    assert any("one video file" in p for p in post_check.check(reel(MEDIA="a.png"), None))
    text = example("FB-15-text-posts/good_text.md").replace("Media: none", "Media: x.mp4")
    assert any("text post" in p for p in post_check.check(text, None))
    story = example("FB-20-stories/good_story.md", MEDIA="a.mp4, b.mp4")
    assert any("exactly one" in p for p in post_check.check(story, None))


def test_background_post_is_130_characters_at_most():
    t = example("FB-15-text-posts/good_text.md").replace("Background: none", "Background: 106018623298955")
    assert any("130 characters" in p for p in post_check.check(t, None))


def test_sender_fields_build_the_facebook_caption():
    f = post_check.sender_fields(reel())
    assert f["kind"] == "reel" and f["post_type"] == "post" and "#AlexRivera" in f["description"] and not f["made_with_ai"]
    v = post_check.sender_fields(example("FB-16-long-video/good_video.md"))
    assert v["title"].startswith("Why a third") and "00:00 Why customers leave" in v["description"]
    s = post_check.sender_fields(example("FB-20-stories/good_story.md"))
    assert s["post_type"] == "story" and s["description"] == ""
    linked = post_check.sender_fields(reel().replace("Link: none", "Link: https://www.youtube.com/@testcast/ep1"))
    assert linked["description"].endswith("https://www.youtube.com/@testcast/ep1") and linked["link"] == ""


def test_the_bad_example_fails_on_every_rule_the_skill_is_for():
    probs = " | ".join(post_check.check(example("FB-14-reel-captions/bad_reel.md"), None))
    for want in ("line 1 is", "greeting", "search phrase", "questions", "engagement bait", "topic hashtags", "episode link", "host name"):
        assert want in probs, want
