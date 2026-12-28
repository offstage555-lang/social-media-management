# Weekly cycle (Instagram), account time

Fired by `smm.runner tick` (hourly on the owner's MacBook, D-15) from `team/jobs.json`, the one schedule (a test keeps this
page, `team/SCHEDULE.md` and the skills equal to it). Dependencies ("after") hold a job until the earlier one is done. The IG
Manager reviews every output against that job's own skill and the research library (`agents/ig-manager.md` section 5); the
auditor reviews the IG Manager's own plan (RR-146: nobody approves their own work).

| Day, time | Job | Agent | Skills | What comes out |
| --- | --- | --- | --- | --- |
| Mon 06:00 | collect-facts | Python | ig-09 | Competitors' public posts pulled before research |
| Mon 09:00 | research-weekly | researcher | ig-01, ig-03, ig-04, ig-05, ig-06, ig-08 | Trends, hook bank, audio, keywords, competitor log, questions (`research_check`) |
| Mon 10:00 | weekly-audit | auditor | ig-07 | Last week's posts audited (only if we posted) |
| Mon 10:30 (first Monday) | keyword-monthly | researcher | ig-05 | Full keyword refresh |
| Mon 11:00 | platform-check | researcher | ig-02 | `board/platform_watch.md` |
| Mon 12:00 | competitor-analysis | analyst | ig-15, ig-16 | Competitor outliers with verdicts |
| Mon 12:30 (first Monday, 100+ followers) | monthly-audience | analyst | ig-17, ig-28 | Audience and timing |
| Mon 14:00 | research-brief | ig-manager | ig-00 | One brief for the week |
| Mon 15:00 | upskill | ig-manager | ig-00 | Proposals only (`board/upskill/`); a person applies them after the owner's yes |
| Tue 10:00 | scripts | writer | ig-22 | Reel and carousel scripts + recording brief (`script_check`); waits for the plan yes; re-runs when new clips land |
| Tue 12:00 | draft-review | auditor | ig-07 (reviews ig-22) | Part A + PREDICTED verdict (`verdict_check`); FAIL = one rewrite of the script (the clip captions do not wait for it, H3) |
| Daily 14:00 | captions | writer | ig-26, ig-27 | Daily batch (D-23), after research and the plan only (H3): one post pack file per post for the next day, `pack/<week>/<date>/post_<n>.md` with `Media:` (`pack_check`); up to 16-17 posts a day |
| Wed 16:00 | designs | writer | ig-23, ig-24, ig-25 | Carousel, cover and story briefs for the editor or Canva |
| Wed 20:00 | (owner) | - | - | Recording deadline; editor drops the edited reels and covers in Drive `INPUT/02_EDITED` |
| Thu 09:00 | trend-refresh | researcher | ig-01, ig-04 | Refresh of early or rising trends and audio |
| Daily 16:00 | pack | ig-manager | ig-00 (reviews ig-22 to ig-27) | `checks/IG_pack_<date>.md`: PASS or REJECT per post; a REJECT gets one rewrite (captions redo) |
| Daily, after pack | (owner) | CUE | - | The pack is in CUE's report; the owner approves each post, or the whole day's pack with `smm.approve yes --pack <id>` (each post still recorded with its own hash; skip or reject single posts) |
| Fri 10:00 | analysis-weekly | analyst | ig-10, ig-11, ig-13, ig-14 | Performance and retention verdicts |
| Fri 12:00 | growth-report | analyst | ig-18 | Goal vs actual, pace needed |
| Sun 10:00 | weekly-plan | ig-manager | ig-19, ig-20, ig-21 | Verdicts, next week's plan, one experiment (`plan_check`) |
| Sun 12:00 | plan-review | auditor | reviews ig-19, ig-20, ig-21 | `Verdict: PASS/FAIL` (`verdict_check`); FAIL = one rewrite of the plan |
| Sun 14:00 (last Sunday) | pillars-monthly | ig-manager | ig-19 | Monthly pillars for the owner's yes |
| Last day 12:00 | growth-month | analyst | ig-18 | Month-end growth |
| Every 90 days | audit-90, then workflow-build | auditor, ig-manager | ig-07, ig-00 | New audit, then WORKFLOW.md, MILESTONES.md, ROADMAP.md |

## What the strategist adds every week (IG-19)

1. A verdict for every reel posted last week in the `DIAGNOSIS_CHECKLIST.md` Part C format: GOOD, BAD or MIXED, the second viewers left, why, the fix, rule IDs.
2. For every planned slot, one GOOD and one BAD example from `02_Common_Teams/knowledge/library/` to copy and to avoid.
3. One experiment with one variable, how it is judged and when.

## Approvals and posting (D-17)

The owner answers in chat with CUE; CUE records each answer with `python3 -m smm.approve` (one ledger). The plan yes on Sunday
is a 7-day pass and the scripts wait for it. Each post is approved as one exact version (file and media sha256); an unanswered
item expires after 48 h. Only `smm.publisher` + `tools/postiz_publish.py` send, and only that version, to Postiz (D-14, D-20); the owner never presses
publish. Under `board/PAUSE` nothing is sent and the posts already waiting in Postiz are listed (`board/postiz_to_cancel.csv`) for the owner to cancel (`postiz_publish.py cancel`).

## Run by hand (no fixed slot)

ig-03 hook research on request, ig-20 new-series check and ig-21 re-plan (the IG Manager folds them into the next weekly plan,
or CUE asks for them), ig-25 highlight covers (inside the next designs job). Everything else above has a job.
