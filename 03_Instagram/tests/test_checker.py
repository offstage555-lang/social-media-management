from pathlib import Path

from smm.checker import check

GOOD = (Path(__file__).parent / "fixtures" / "good_post.md").read_text()


def test_good_post_passes():
    assert check(GOOD) == []


def test_missing_section():
    bad = GOOD.replace("## Alt text", "## Notes")
    assert any("missing section: ## Alt text" in p for p in check(bad))


def test_too_many_hashtags():
    bad = GOOD.replace("#igaming", "#igaming #b2b #podcast")
    assert any("hashtags" in p for p in check(bad))


def test_greeting_hook():
    bad = GOOD.replace("1. Most operators lose players in week one", "1. Hey guys welcome back to the show today")
    assert any("greeting" in p for p in check(bad))


def test_onscreen_punctuation_and_lines():
    bad = GOOD.replace("Here is why", "Here is why.\nAnd more\nAnd more")
    probs = check(bad)
    assert any("punctuation" in p for p in probs)
    assert any("lines" in p for p in probs)


def test_caption_question():
    bad = GOOD.replace("What does your onboarding look like?", "Follow for more.")
    assert any("question" in p for p in check(bad))


def test_igaming_phrase_blocked():
    bad = GOOD.replace("Our guest explains", "Use bonus code VIP. Our guest explains")
    assert any("bonus code" in p for p in check(bad))


def test_igaming_hashtag_blocked():
    bad = GOOD.replace("#igaming", "#onlinecasino")
    assert any("blocked hashtag" in p for p in check(bad))


def test_keyword_stuffed_alt_text():
    bad = GOOD.replace(
        "A man in a dark shirt speaks into a podcast microphone in a studio.",
        "igaming, podcast, casino industry, b2b, retention, crm, growth, marketing",
    )
    assert any("alt text" in p for p in check(bad))


def test_scripts_file_is_handed_to_script_check(tmp_path):
    from pathlib import Path
    from smm import checker
    good = Path(__file__).resolve().parents[1] / "examples" / "IG-22-script-writer" / "good_reel.md"
    d = tmp_path / "accounts" / "demo" / "instagram" / "scripts"
    d.mkdir(parents=True)
    (d / "IG_reel_2027-01-05_x.md").write_text(good.read_text(encoding="utf-8"), encoding="utf-8")
    (d / "IG_reel_2027-01-05_bad.md").write_text("Hook: Hey guys welcome back\n", encoding="utf-8")
    assert checker.main(["x", str(d / "IG_reel_2027-01-05_x.md")]) == 0
    assert checker.main(["x", str(d / "IG_reel_2027-01-05_bad.md")]) == 1
