#!/usr/bin/env python3
"""Golden tests for the Research team Master v1 (research_check.py + hive gate). Run: python3 03_Instagram/install/tests/test_research_check.py"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent
sys.path.insert(0, str(KIT / "tools"))
import research_check as rc  # noqa: E402

AGENTS = sorted((KIT / "examples").glob("IG-0[1-8]-*"))
MUST = {  # the role-specific reason each bad example must fail for
    "IG-01": "early/rising/peak/late", "IG-02": "ISO date", "IG-03": "archetype", "IG-04": "Sound Collection",
    "IG-05": "max 5", "IG-06": "instagram.com link", "IG-07": "11 scores", "IG-08": "numeric count",
}


class Golden(unittest.TestCase):
    def test_every_research_agent_has_examples(self):
        self.assertEqual(len(AGENTS), 8)
        for d in AGENTS:
            self.assertTrue((d / "good.md").exists(), d.name)
            self.assertTrue((d / "bad.md").exists(), d.name)

    def test_good_examples_pass(self):
        for d in AGENTS:
            f, _ = rc.check((d / "good.md").read_text(encoding="utf-8"), niche="igaming")
            self.assertEqual(f, [], f"{d.name}: {f}")

    def test_bad_examples_fail_for_their_role_rule(self):
        for d in AGENTS:
            f, _ = rc.check((d / "bad.md").read_text(encoding="utf-8"), niche="igaming")
            self.assertTrue(f, d.name)
            self.assertIn(MUST[d.name[:5]], " | ".join(f), d.name)

    def test_old_news_fails(self):
        t = (KIT / "examples" / "IG-02-trending-news-scout" / "good.md").read_text(encoding="utf-8")
        f, _ = rc.check(t.replace("| 2026-12-20 |", "| 2026-11-01 |"), niche="igaming")
        self.assertTrue(any("over 7 days" in x for x in f), f)

    def test_rumour_in_top3_fails(self):
        t = (KIT / "examples" / "IG-02-trending-news-scout" / "good.md").read_text(encoding="utf-8")
        f, _ = rc.check(t.replace("1. Item 1 (verified by the regulator's own notice).", "1. Item 2 (unverified, one source)."), niche="igaming")
        self.assertTrue(any("Top 3" in x for x in f), f)

    def test_rejected_section_may_name_blocked_tags(self):
        t = (KIT / "examples" / "IG-05-keyword-and-hashtag-researcher" / "good.md").read_text(encoding="utf-8")
        f, _ = rc.check(t, niche="igaming")
        self.assertEqual(f, [])                      # '#casino' only appears under 'Retired tags'

    def test_audit_total_must_match(self):
        t = (KIT / "examples" / "IG-07-own-content-quality-auditor" / "good.md").read_text(encoding="utf-8")
        f, _ = rc.check(t.replace("| 18 |", "| 20 |"), niche="igaming")
        self.assertTrue(any("!= sum" in x for x in f), f)


if __name__ == "__main__":
    unittest.main(verbosity=2)
