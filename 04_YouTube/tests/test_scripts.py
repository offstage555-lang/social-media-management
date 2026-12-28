"""script_check: the interview script, host prep, Shorts, community posts, moment lists."""
from pathlib import Path

import pytest
import script_check

from helpers import activate_test_profile, example


@pytest.fixture(autouse=True)
def prof(tmp_path):
    activate_test_profile(tmp_path)


def chk(name, text):
    return script_check.check(Path(name), text)


def interview():
    return example("YT-09-interview-script/good.md")


def test_good_examples_pass():
    assert chk("YT_interview_2026-12-29_jane-doe.md", interview()) == []
    assert chk("YT_record_2026-12-29_jane-doe.md", example("YT-10-host-prep/good.md")) == []
    assert chk("YT_short_2026-12-29_x.md", example("YT-23-shorts-scripts/good.md")) == []
    assert chk("YT_community_2026-12-29_x.md", example("YT-31-community-posts/good.md")) == []
    assert script_check.check(Path("clips/ep1.md"), example("YT-22-moment-finder/good.md")) == []


@pytest.mark.parametrize("old,new,msg", [
    ("- 0:25 back to the guest", "- 0:45 back to the guest", "past 0:30"),
    ("- Hook:", "- Line:", "Hook:"),
    ("Guest speaks by 0:01", "Guest speaks by 0:20", "by 0:10"),
    ("- 0:12 host one-line frame", "- 0:12 welcome back everyone, host frame", "greeting"),
    ("- 18:00 one line", "- 0:40 one line", "before 1:00"),
    ("| 20:00 | Story: the hardest negotiation (Q8) | story beat |\n", "", "more than 5 min"),
    ("- LinkedIn: https://www.linkedin.com/in/jane-doe-123 (identifier only, not opened)", "- https://www.linkedin.com/in/jane-doe-123", "identifier only"),
    ("Length: 60 min\n", "", "Length"),
])
def test_interview_rules(old, new, msg):
    t = interview()
    assert old in t, old
    probs = chk("YT_interview_x.md", t.replace(old, new, 1))
    assert any(msg in p for p in probs), probs


def test_question_count_and_follow_ups():
    t = interview()
    head, qs = t.split("## Questions\n", 1)
    body, rest = qs.split("\n## Story prompts", 1)
    blocks = body.strip().split("\nQ")[:20]
    short = head + "## Questions\n" + "\nQ".join(blocks) + "\n## Story prompts" + rest
    assert any("20 questions" in p for p in chk("YT_interview_x.md", short))
    nofu = t.replace("   Follow-up: What did you try first that failed?", "", 1)
    assert any("without a 'Follow-up:'" in p for p in chk("YT_interview_x.md", nofu))
    assert any("tell us about yourself" in p for p in chk("YT_interview_x.md", t.replace("Q4. What does", "Q4. Tell us about yourself. What does")))


def test_host_prep_rules():
    t = example("YT-10-host-prep/good.md")
    assert any("record by" in p for p in chk("YT_record_x.md", t.replace("record by", "date")))
    assert any("subscribe" in p or "greeting" in p for p in chk("YT_record_x.md", t.replace('"Jane Doe found', '"Welcome back everyone, Jane Doe found')))


def test_short_rules():
    t = example("YT-23-shorts-scripts/good.md")
    assert any("words (3-12)" in p for p in chk("YT_short_x.md", t.replace("A third of new customers were gone in one week", "Gone")))
    assert any("in: MM:SS" in p for p in chk("YT_short_x.md", t.replace("in: 15:42 out: 16:31", "around the middle")))
    assert any("loop line OR one ask" in p for p in chk("YT_short_x.md", t.replace("Loop: back", "Loop and Ask: back")))
    long = t.replace("## On-screen text", ("word " * 500) + "\n## On-screen text")
    assert any("180 s" in p for p in chk("YT_short_x.md", long))


def test_clips_never_cut():
    t = example("YT-22-moment-finder/good.md")
    assert any("never cuts" in p for p in script_check.check(Path("clips/ep1.md"), t + "\nI cut the clip with ffmpeg.\n"))


def test_cli_exit_codes(tmp_path):
    f = tmp_path / "YT_interview_2026-12-29_jane-doe.md"
    f.write_text(interview())
    assert script_check.main(["--file", str(f), "--niche", ""]) == 0
    f.write_text(interview().replace("- Hook:", "- Line:"))
    assert script_check.main(["--file", str(f), "--niche", ""]) == 1
