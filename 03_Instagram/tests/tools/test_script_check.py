#!/usr/bin/env python3
"""Golden tests for IG-22 Master v1 (script_check.py + runner quality gate). Run: python3 -m pytest -q from 03_Instagram"""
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

    # Decision 1: main payoff after 30% and before the last 2 s (RR-68)
    def test_late_payoff_fails(self):
        t = GOOD.replace("| 0:21-0:30 | PAYOFF |", "| 0:21-0:34 | VALUE |").replace("| 0:30-0:35 | END |", "| 0:34-0:35 | PAYOFF |")
        f, _ = run(t)
        self.assertTrue(any("last 2 s" in x and "RR-68" in x for x in f), f)

    def test_early_payoff_fails(self):
        t = GOOD.replace("| 0:09-0:14 | VALUE |", "| 0:09-0:14 | PAYOFF |").replace("| 0:21-0:30 | PAYOFF |", "| 0:21-0:30 | VALUE |")
        f, _ = run(t)
        self.assertTrue(any("after 30%" in x for x in f), f)

    def test_payoff_at_80_percent_passes(self):
        # RR-68 allows a late payoff as long as it starts before length - 2 s (the old 70% rule is gone)
        t = GOOD.replace("| 0:21-0:30 | PAYOFF |", "| 0:21-0:28 | VALUE |").replace("| 0:30-0:35 | END |", "| 0:28-0:35 | PAYOFF |")
        f, _ = run(t)
        self.assertFalse(any("payoff" in x.lower() for x in f), f)

    def test_long_onscreen_text_fails(self):
        t = GOOD.replace("| Every week, same reason |", "| Every single week it happens and the reason is the same |")
        f, _ = run(t)
        self.assertTrue(any("max 7" in x for x in f), f)

    def test_reel_over_180s_fails(self):
        t = GOOD.replace("| 0:30-0:35 | END |", "| 0:30-3:05 | END |")
        f, _ = run(t)
        self.assertTrue(any("180" in x for x in f), f)

    def test_consumer_gambling_line_fails(self):
        t = GOOD.replace("Fix those three, and the gateway says yes.", "Use bonus code OFF50 and bet now.")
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

    # Round 3 research rules (02_Common_Teams/knowledge/retention/)
    def test_consumer_gambling_hook_fails(self):
        t = GOOD.replace('"You have the licence, and the bank still closed your account."', '"Best odds and a jackpot every week."', 1)
        t = t.replace("| 0:00-0:03 | HOOK | \"You have the licence, and the bank still closed your account.\"", "| 0:00-0:03 | HOOK | \"Best odds and a jackpot every week.\"")
        f, _ = run(t)
        self.assertTrue(any("consumer-gambling" in x for x in f), f)

    def test_context_free_curiosity_hook_fails(self):
        t = GOOD.replace("| 0:00-0:03 | HOOK | \"You have the licence, and the bank still closed your account.\"", "| 0:00-0:03 | HOOK | \"You won't believe what our guest said.\"")
        f, _ = run(t)
        self.assertTrue(any("curiosity without context" in x for x in f), f)

    def test_sign_off_ending_fails(self):
        t = GOOD.replace('"Fix those three, and the gateway says yes."', '"Thanks for watching, see you next week."')
        f, _ = run(t)
        self.assertTrue(any("sign-off" in x for x in f), f)

    # Decision 3: exactly one of a loop line or one ask (RR-72)
    def test_loop_and_ask_both_fails(self):
        t = GOOD.replace("Re-hooks at: 0:09", "CTA: save\nRe-hooks at: 0:09")
        f, _ = run(t)
        self.assertTrue(any("both" in x and "RR-72" in x for x in f), f)

    def test_neither_loop_nor_ask_fails(self):
        t = GOOD.replace("Loop: the last line", "Note: the last line")
        f, _ = run(t)
        self.assertTrue(any("neither" in x for x in f), f)

    def test_ask_only_passes_without_loop_warning(self):
        t = GOOD.replace("End type: loop", "End type: ask").replace("Loop: the last line", "Note: the last line")
        t = t.replace("Re-hooks at: 0:09", "CTA: save\nRe-hooks at: 0:09")
        f, w = run(t)
        self.assertEqual(f, [], f)
        self.assertFalse(any("loop" in x.lower() for x in w), w)

    def test_end_type_missing_fails(self):
        f, _ = run(GOOD.replace("End type: loop\n", ""))
        self.assertTrue(any("End type" in x for x in f), f)

    # Decision 5: "payout" is B2B, gambling-play words stay banned
    def test_payout_hook_is_allowed(self):
        t = GOOD.replace('| 0:00-0:03 | HOOK | "You have the licence, and the bank still closed your account."',
                         '| 0:00-0:03 | HOOK | "Your payout queue froze again, and the bank closed your account."')
        f, _ = run(t)
        self.assertFalse(any("consumer-gambling" in x for x in f), f)

    def test_free_spins_hook_fails(self):
        t = GOOD.replace('| 0:00-0:03 | HOOK | "You have the licence, and the bank still closed your account."',
                         '| 0:00-0:03 | HOOK | "Free spins for every payment gateway user."')
        f, _ = run(t)
        self.assertTrue(any("consumer-gambling" in x for x in f), f)

    # Decision 6: archetypes map to HK-IDs; Hook source needs an HK-ID or "own"
    def test_archetype_map_covers_every_hook_bank_id_once(self):
        ids = sorted(sum(sc.ARCHETYPE_HK.values(), []))
        self.assertEqual(ids, list(range(1, 51)))
        self.assertEqual(set(sc.ARCHETYPE_HK), sc.ARCHETYPES)
        bank = (KIT.parent / "02_Common_Teams" / "knowledge" / "hooks" / "HOOK_BANK.md").read_text(encoding="utf-8")
        for arch, nums in sc.ARCHETYPE_HK.items():
            row = next(l for l in bank.splitlines() if l.startswith(f"| {arch}"))
            for n in nums:
                self.assertIn(f"HK-{n:02d}", row, (arch, n))

    def test_hook_source_without_hk_id_warns(self):
        _, w = run(GOOD.replace("Hook source: HK-01 (HOOK_BANK villain first / pain, archetype MISTAKE)", "Hook source: pain pattern"))
        self.assertTrue(any("Hook source" in x for x in w), w)
        _, w = run(GOOD.replace("Hook source: HK-01 (HOOK_BANK villain first / pain, archetype MISTAKE)", "Hook source: own (new, untested)"))
        self.assertFalse(any("Hook source" in x for x in w), w)

    # Decision 7: Job, guest lower third by 0:05, link in bio, topic word in spoken line 1, time format
    def test_job_missing_fails(self):
        f, _ = run(GOOD.replace("Job: reach\n", ""))
        self.assertTrue(any("'Job:'" in x for x in f), f)

    def test_guest_lower_third_missing_warns(self):
        _, w = run(GOOD.replace("Lower third: Guest Name, Head of Payments; host nods", "Host nods"))
        self.assertTrue(any("0:05" in x and "RR-28" in x for x in w), w)

    def test_link_in_bio_fails(self):
        f, _ = run(GOOD.replace("## Counter-point / risk", "Caption note: link in bio\n\n## Counter-point / risk"))
        self.assertTrue(any("link in bio" in x and "RR-75" in x for x in f), f)

    def test_spoken_line_without_topic_word_warns(self):
        t = GOOD.replace('| 0:00-0:03 | HOOK | "You have the licence, and the bank still closed your account."',
                         '| 0:00-0:03 | HOOK | "Nobody warned you about this one."')
        _, w = run(t)
        self.assertTrue(any("spoken line 1" in x for x in w), w)

    def test_en_dash_and_seconds_suffix_accepted(self):
        f, _ = run(GOOD.replace("| 0:00-0:03 | HOOK |", "| 0:00–0:03 s | HOOK |"))
        self.assertFalse(any("bad time" in x for x in f), f)

    def test_ai_slop_warns(self):
        t = GOOD.replace("Send reason: An operator's", "Send reason: Here's the thing, an operator's")
        _, w = run(t)
        self.assertTrue(any("AI writing" in x for x in w), w)


if __name__ == "__main__":
    unittest.main(verbosity=2)
