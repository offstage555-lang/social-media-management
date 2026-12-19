#!/usr/bin/env python3
"""Golden tests for IG-22 Master v1 (script_check.py + hive gate). Run: python3 03_Instagram/install/tests/test_script_check.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent
sys.path.insert(0, str(KIT / "tools"))
import script_check as sc  # noqa: E402

EX = KIT / "examples" / "IG-22-script-writer"
GOOD = (EX / "good_reel.md").read_text(encoding="utf-8")


def run(text, niche="igaming"):
    return sc.check(text, "", ".", niche)


class Golden(unittest.TestCase):
    def test_good_reel_passes(self):
        f, w = run(GOOD)
        self.assertEqual(f, [], f)

    def test_good_carousel_passes(self):
        f, _ = run((EX / "good_carousel.md").read_text(encoding="utf-8"))
        self.assertEqual(f, [], f)

    def test_bad_reel_fails_for_the_right_reasons(self):
        f, _ = run((EX / "bad_reel.md").read_text(encoding="utf-8"))
        joined = " | ".join(f)
        for must in ("greeting", "land by 3 s", "max 12", "3 different archetypes", "Send reason", "one CTA", "trending"):
            self.assertIn(must, joined)

    def test_late_payoff_fails(self):
        t = GOOD.replace("| 0:21-0:30 | PAYOFF |", "| 0:21-0:30 | VALUE |").replace("| 0:30-0:35 | END |", "| 0:30-0:35 | PAYOFF |")
        f, _ = run(t)
        self.assertTrue(any("70%" in x for x in f), f)

    def test_long_onscreen_text_fails(self):
        t = GOOD.replace("| Har hafte, same reason |", "| Har hafte yahi hota hai aur reason hamesha same |")
        f, _ = run(t)
        self.assertTrue(any("max 7" in x for x in f), f)

    def test_reel_over_180s_fails(self):
        t = GOOD.replace("| 0:30-0:35 | END |", "| 0:30-3:05 | END |")
        f, _ = run(t)
        self.assertTrue(any("180" in x for x in f), f)

    def test_consumer_gambling_line_fails(self):
        t = GOOD.replace("Ye teen theek karo, gateway khud bolega haan.", "Use bonus code OFF50 and bet now.")
        f, _ = run(t)
        self.assertTrue(any("compliance" in x for x in f), f)

    def test_missing_keyword_in_hook_fails(self):
        t = GOOD.replace("Main keyword: payment gateway", "Main keyword: chargeback ratio")
        f, _ = run(t)
        self.assertTrue(any("keyword" in x for x in f), f)

    def test_carousel_without_save_ask_fails(self):
        t = (EX / "good_carousel.md").read_text(encoding="utf-8").replace("Save this before your next gateway call.", "Thanks for reading.")
        f, _ = run(t)
        self.assertTrue(any("save or a send" in x for x in f), f)


if __name__ == "__main__":
    unittest.main(verbosity=2)
