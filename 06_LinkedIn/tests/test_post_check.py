"""li.post_check: the pack rules (LC, LP, LD) on the good examples and on each broken rule."""
import pytest

from helpers import activate_test_profile, example
from li import post_check

GOOD = {"text": ("LI-14-host-text-posts/good_text.md", "none"), "document": ("LI-15-document-carousels/good_doc.md", "deck.pdf"),
        "video": ("LI-16-video-posts/good_video.md", "clip.mp4"), "page": ("LI-17-page-posts/good_page.md", "none"),
        "poll": ("LI-19-polls/good_poll.md", "none"), "newsletter": ("LI-18-newsletter/good_newsletter.md", "none")}


@pytest.fixture(autouse=True)
def prof(tmp_path):
    activate_test_profile(tmp_path)


def good(kind="text", **kw):
    rel, m = GOOD[kind]
    return example(rel, MEDIA=m, **kw)


@pytest.mark.parametrize("kind", list(GOOD))
def test_good_examples_pass(kind):
    assert post_check.check(good(kind), None) == []


def test_the_bad_example_fails_on_every_rule_it_breaks():
    p = " ".join(post_check.check(example("LI-14-host-text-posts/bad_text.md"), None))
    for want in ("900-2200", "line 1 has", "line 1 is a question", "first 140", "## Specific", "## Host line", "stock AI",
                 "banned CTA", "topic hashtags", "only on a PAGE", "host name keywords", "host name missing"):
        assert want in p, want


def test_author_is_required_and_never_mixed():
    t = good().replace("Author: HOST\n", "")
    assert any("Author: HOST|PAGE" in x for x in post_check.check(t, None))
    nl = good("newsletter").replace("Author: HOST", "Author: PAGE")
    assert any("newsletter is published from the host" in x for x in post_check.check(nl, None))
    assert post_check.slot_group(good()) == "host" and post_check.slot_group(good("page")) == "page"
    assert post_check.slot_group(good("newsletter")) == "newsletter"


@pytest.mark.parametrize("bad, why", [
    ("Are new accounts quiet in week one?", "question"),
    ("This sentence is far too long for the first line of a LinkedIn post today", "words"),
    ("🚀 One setting cut churn by 30%.", "emoji"),
    ("Hello everyone, one setting cut churn by 30%.", "greeting"),
])
def test_line_one_rules(bad, why):
    t = good().replace("One setting cut week-one customer onboarding churn by 30%.", bad)
    assert post_check.check(t, None), why


def test_specific_topic_and_host_line_are_required():
    t = good().replace("[00:15:42] ", "")
    assert any("## Specific" in x for x in post_check.check(t, None))
    t2 = good().replace("My take as Alex Rivera: we treat onboarding as a design problem when it is often a defaults problem.", "My take: interesting.")
    assert any("## Host line must appear" in x or "host name missing" in x for x in post_check.check(t2, None))


@pytest.mark.parametrize("phrase", ["Here's the thing", "Let that sink in.", "a game-changer", "We delve into it", "unlock growth",
                                    "the onboarding landscape"])
def test_stock_ai_phrasing_is_blocked(phrase):
    t = good().replace("The fix took one afternoon", f"{phrase}. The fix took one afternoon")
    assert any("stock AI" in x for x in post_check.check(t, None)), phrase


def test_em_dashes_unicode_bold_emojis_and_contrast_frames():
    assert any("em dashes" in x for x in post_check.check(good().replace("The fix took", "The fix — fast — took"), None))
    assert any("Unicode bold" in x for x in post_check.check(good().replace("The fix took", "𝗧𝗵𝗲 fix took"), None))
    assert any("emojis" in x for x in post_check.check(good().replace("The fix took", "🙂🙂🙂🙂 The fix took"), None))
    t = good().replace("The fix took", "It's not the product, it's the defaults. This is not about screens: it's about defaults. The fix took")
    assert any("'it's not X, it's Y'" in x for x in post_check.check(t, None))


@pytest.mark.parametrize("bait", ["Comment ONBOARD to get the checklist.", "DM me for the deck.", "Like and repost if you agree.",
                                  "Agree?", "Follow us for more.", "Win a free ticket in our giveaway."])
def test_bait_and_banned_ctas(bait):
    t = good().replace("Which default in your product does the most damage in week one?", bait)
    assert any("bait" in x or "CTA" in x for x in post_check.check(t, None)), bait


def test_hashtags_cap_and_name_tags_do_not_count():
    t = good().replace("#CustomerOnboarding #AlexRivera", "#CustomerOnboarding #Churn #AlexRivera")
    assert post_check.check(t, None) == []
    t3 = good().replace("#CustomerOnboarding #AlexRivera", "#CustomerOnboarding #Churn #SaaS #AlexRivera")
    assert any("topic hashtags" in x for x in post_check.check(t3, None))
    t4 = good().replace("#CustomerOnboarding #AlexRivera", "#CustomerOnboarding")
    assert any("host name hashtags missing" in x for x in post_check.check(t4, None))


def test_links_only_on_the_page_episode_post():
    t = good().replace("before you change any screen.", "before you change any screen. https://example.com/x")
    assert any("a link in the post" in x for x in post_check.check(t, None))
    p = good("page").replace("Link: none", "Link: https://www.youtube.com/@testcast")
    assert post_check.check(p, None) == []
    assert "https://www.youtube.com/@testcast" in post_check.sender_fields(p)["description"]
    p2 = good("page").replace("Link: none", "Link: https://other.example/ep")
    assert any("not the profile's episode link" in x for x in post_check.check(p2, None))
    h = good().replace("Link: none", "Link: https://www.youtube.com/@testcast")
    assert any("only on a PAGE" in x for x in post_check.check(h, None))
    assert post_check.check(good("newsletter"), None) == []          # links inside a newsletter are fine (LF-06)


def test_mentions_need_the_header_the_guest_yes_and_no_person_urns():
    t = good().replace("Most teams blame", "@[Acme Payments](urn:li:organization:555) teams blame")
    assert any("not in the 'Mentions:' header" in x for x in post_check.check(t, None))
    t2 = t.replace("Mentions: none", "Mentions: Acme Payments=555").replace("Guest: none", "Guest: Jane Doe").replace("Guest consent: n/a", "Guest consent: pending")
    assert any("needs 'Guest consent: yes'" in x for x in post_check.check(t2, None))
    t3 = t2.replace("Guest consent: pending", "Guest consent: yes")
    assert post_check.check(t3, None) == []
    t4 = good().replace("Most teams blame", "@[Jane](urn:li:person:x1) teams blame")
    assert any("person mention" in x for x in post_check.check(t4, None))
    t5 = good().replace("Most teams blame", "@jane teams blame")
    assert any("a mention is @[Exact Page name]" in x for x in post_check.check(t5, None))


def test_poll_limits():
    p = good("poll")
    assert post_check.sender_fields(p)["poll"] == {"question": "Where do new accounts drop off first?",
                                                   "options": ["Day 1: setup", "Days 2-3: first report", "Days 4-7: inviting the team", "After week one"],
                                                   "days": "7"}
    assert any("Duration" in x for x in post_check.check(p.replace("Duration: 7", "Duration: 5"), None))
    assert any("poll options" in x for x in post_check.check(p.replace("- After week one\n", "- After week one\n- Never\n"), None))
    assert any("sensitive" in x for x in post_check.check(p.replace("Where do new accounts drop off first?", "Which party wins the election?"), None))
    assert any("characters (max 30)" in x for x in post_check.check(p.replace("- Day 1: setup", "- Day 1: the whole setup and onboarding call"), None))


def test_publish_at_must_be_on_the_lane_and_length_bands():
    t = good().replace("Episode: ", "Publish at: 2026-12-30 14:00\nEpisode: ", 1)
    assert any(":45 lane" in x for x in post_check.check(t, None))
    assert post_check.check(good().replace("Episode: ", "Publish at: 2026-12-30 14:45\nEpisode: ", 1), None) == []
    short = good("page").replace("We asked the guest", "X").split("## Topic")[0]
    assert post_check.check(short, None)


def test_routes_one_sender_per_post(tmp_path):
    from conftest import PROFILE
    import json
    assert post_check.route(good()) == "postiz" and post_check.route(good("page")) == "postiz"
    assert post_check.route(good("newsletter")) == "hand" and post_check.route(good("poll")) == "hand"
    prof = json.loads(json.dumps(PROFILE))
    prof["platforms"]["linkedin"].update(sender="api", page_sender="hand", polls="api")
    activate_test_profile(tmp_path / "x", prof)
    assert post_check.route(good()) == "api" and post_check.route(good("page")) == "hand" and post_check.route(good("poll")) == "api"
    assert post_check.route(good("newsletter")) == "hand"


def test_niche_pack_blocks_promo_words(tmp_path):
    from conftest import PROFILE
    import json
    prof = json.loads(json.dumps(PROFILE))
    prof["niche_pack"] = "igaming"
    activate_test_profile(tmp_path / "ig", prof)
    t = good().replace("The fix took one afternoon", "Use bonus code WIN50 for free spins. The fix took one afternoon")
    assert post_check.check(t, "igaming")
