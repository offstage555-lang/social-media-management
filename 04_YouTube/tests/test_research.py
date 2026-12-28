"""research_check: guest research (LinkedIn identifier only, YC-04) and the weekly research."""
from pathlib import Path

import pytest
import research_check

from helpers import activate_test_profile, example


@pytest.fixture(autouse=True)
def prof(tmp_path):
    activate_test_profile(tmp_path)


def guest():
    return example("YT-08-guest-research/good.md")


def chk(text, name="YT_guest_2026-12-29_jane-doe.md"):
    return research_check.check(Path(name), text)


def test_good_examples_pass():
    assert chk(guest()) == []
    assert chk(example("YT-01-weekly-research/good.md"), "YT_research_2026-12-29.md") == []


def test_linkedin_as_source_fails():
    t = guest().replace("- LinkedIn: https://www.linkedin.com/in/jane-doe-123 (identifier only, not opened)\n", "- [S5] https://www.linkedin.com/in/jane-doe-123\n")
    assert any("identifier only" in p for p in chk(t))


@pytest.mark.parametrize("line", ["I scraped the profile for dates.", "Logged in to read the full history.", "According to her LinkedIn she ran sales."])
def test_scraping_or_linkedin_claims_fail(line):
    assert chk(guest().replace("## Missing info", line + "\n\n## Missing info"))


def test_every_claim_needs_a_source_and_three_sources():
    t = guest().replace("- Spoke at a 2026 industry conference on customer onboarding [S2]", "- Spoke at many conferences")
    assert any("without a source tag" in p for p in chk(t))
    few = guest().split("## Sources")[0] + "## Sources\n- [S1] https://example.com/about\n"
    assert any("at least 3" in p for p in chk(few))


def test_missing_info_and_identity_required():
    assert any("Missing info" in p for p in chk(guest().replace("## Missing info", "## Gaps")))
    t = guest().replace("name the same person and the same role: match.", "were read.")
    assert any("Identity check" in p for p in chk(t))
