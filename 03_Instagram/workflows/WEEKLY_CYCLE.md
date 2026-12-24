# Weekly cycle (Instagram), IST

Fired by `smm.runner tick` from `team/jobs.json`. Dependencies ("after") hold a job until the earlier one is done. The IG Manager
reviews every output against that job's own skill and the research library (`agents/ig-manager.md` section 5, review map).

| Day, time | Job | Agent | Skills | What comes out |
| --- | --- | --- | --- | --- |
| Mon 09:00 | research-weekly | researcher | ig-01, ig-03, ig-04, ig-05, ig-06, ig-08 | Trends, hook bank update, audio, keywords, competitor log, audience questions (checked by `research_check`) |
| Mon 14:00 | research-brief | ig-manager | ig-00 | One brief for the week, after research-weekly |
| Mon 15:00 | upskill | ig-manager | ig-00 | New lessons, platform facts re-check, knowledge updates |
| Tue 10:00 | scripts | writer | ig-22 | Reel scripts + the owner's recording brief (checked by `script_check`) |
| Wed 14:00 | captions | writer | ig-26, ig-27 | Captions, keywords, alt text |
| Thu 10:00 | pack | ig-manager | ig-00 | Post pack for the owner's approval (compliance check, score 8+/10) |
| Fri 10:00 | analysis-weekly | analyst | ig-10, ig-11, ig-13, ig-14, ig-15, ig-16 | Performance, retention verdicts, competitor verdicts |
| Fri 12:00 | growth-report | analyst | ig-18 | Goal vs actual, pace needed |
| Sun 10:00 | weekly-plan | ig-manager | ig-19, ig-20, ig-21 | Last week's verdicts, next week's plan, one experiment |

## What the strategist adds every week (IG-19)

1. A verdict for every reel posted last week in the `DIAGNOSIS_CHECKLIST.md` Part C format: GOOD, BAD or MIXED, the second viewers left, why, the fix, rule IDs.
2. For every planned slot, one GOOD and one BAD example from `02_Common_Teams/knowledge/library/` to copy and to avoid.
3. One experiment with one variable, how it is judged and when.

## Approvals and posting

The owner approves the plan on Sunday (7-day pass) and each post from the pack. Only `smm.publisher` sends, and only the
approved version (sha256 in the approval ledger) to the Buffer queue (D-14). The owner never presses publish.

## Monthly (last Sunday)

- IG-19 sets pillars and format mix; IG-02 re-checks every row of `rules/PLATFORM_FACTS.md`.
- IG-00 checks account settings (PLAYBOOK section 15) and proposes any lesson that held for 4 weeks as a new rule in the shared library.

Not scheduled yet (run by the IG Manager when needed, through the queue): ig-07 audit of drafts, ig-12 spikes, ig-17 audience,
ig-23 to ig-25 designs, ig-28 timing.
