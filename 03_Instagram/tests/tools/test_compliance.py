#!/usr/bin/env python3
"""Tests for compliance_check.py and its hook in hive.py (run: python3 03_Instagram/install/tests/test_compliance.py)."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "tools"
sys.path.insert(0, str(SCRIPTS))
import compliance_check as cc  # noqa: E402

RULES = cc.load_rules("", "")
GOOD = """Caption: Why do licensed operators still get blocked by banks? Our guest explains the 3 fixes.
#igaming #paymentsindustry #fintech #podcastclips
18+ | Industry discussion, not gambling advice.
Duration: 45 s
"""


class Gate(unittest.TestCase):
    def run_check(self, text, niches=("igaming",)):
        return cc.check(text, RULES, list(niches))

    def test_clean_b2b_post_passes(self):
        f, w, _ = self.run_check(GOOD)
        self.assertEqual(f, [])

    def test_more_than_five_hashtags_fails(self):
        f, _, _ = self.run_check("x #a #b #c #d #e #f 18+", ())
        self.assertTrue(any("6 hashtags" in x for x in f))

    def test_casino_hashtag_fails(self):
        f, _, _ = self.run_check(GOOD + "#casino")
        self.assertTrue(any("#casino" in x for x in f))

    def test_bonus_code_phrase_fails(self):
        f, _, _ = self.run_check(GOOD + "Use bonus code OFF50 today")
        self.assertTrue(any("bonus code" in x for x in f))

    def test_gambling_word_needs_disclaimer(self):
        f, _, _ = self.run_check("How sportsbook payments work #igaming")
        self.assertTrue(any("disclaimer" in x for x in f))

    def test_reel_over_three_minutes_fails(self):
        f, _, _ = self.run_check(GOOD.replace("Duration: 45 s", "Duration: 200 s"))
        self.assertTrue(any("200 s" in x for x in f))

    def test_ai_media_needs_label(self):
        f, _, _ = self.run_check(GOOD + "AI media: yes\n")
        self.assertTrue(any("AI label" in x for x in f))
        f2, _, _ = self.run_check(GOOD + "AI media: yes\nAI label: yes\n")
        self.assertEqual(f2, [])

    def test_own_youtube_link_as_comment_fails(self):
        f, _, _ = self.run_check(GOOD + "First comment: full episode https://youtu.be/abc\n")
        self.assertTrue(any("R73" in x for x in f))

    def test_engagement_bait_is_warning_only(self):
        f, w, _ = self.run_check(GOOD + "Tag 3 friends who need this")
        self.assertEqual(f, [])
        self.assertTrue(w)

    def test_non_regulated_account_ignores_gambling_list(self):
        f, _, _ = self.run_check("Our casino night photos #casino", niches=())
        self.assertEqual(f, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
