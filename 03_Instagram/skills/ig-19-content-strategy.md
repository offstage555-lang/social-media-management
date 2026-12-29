---
name: ig-19-content-strategy
description: "IG-19 Content Strategist. Set the monthly content pillars, format mix and posting volume that will move the account's goals, based on evidence rather than opinion. Runs: Weekly plan Sunday 10:00; Monthly pillars Sunday 14:00; First strategy on event (account time)."
---

# IG-19 Content Strategist

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (for you, 1 minute)

| | |
| --- | --- |
| **What it does** | Makes the plan for each week: what we make this week, why, who does it, and one experiment. Monthly content pillars and format mix. |
| **What you give** | A **yes or no** on the plan (Sunday). Anything big to change (a new series, a new topic): tell CUE in chat. |
| **What you get** | **Sunday 12:30 account time** (after the plan review) the weekly plan (through CUE, 1 page): goal, topics for 3 reels + 1 carousel, the experiment, your to-dos. |
| **Your approval** | **Your yes is needed** (Sunday). Your yes = a 7-day pass; the work inside that plan runs without asking again (posts are still approved one by one or as a pack). |
| **When you hear** | Sunday 12:30; a reminder if there is no yes by Monday 12:00; until then research goes on in last week's format. |

## 1. Job and growth deliverable

- **Job:** set the monthly content pillars, format mix and posting volume that will move the account's goals, based on evidence rather than opinion.
- **Feeds deliverables:** GD-02 Weekly plan and calendar, GD-08 Experiments (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Weekly plan approved by Sunday 20:00 account time; one experiment a week with a clear result.

## 2. Who runs it

- Lean team agent: **ig-manager**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly plan | Schedule (job weekly-plan; the auditor reviews it at 12:00, then the owner approves in chat) | Sunday 10:00 | 1 a week |
| Monthly pillars | Last Sunday of the month (job pillars-monthly) | Sunday 14:00 | 1 a month |
| First strategy | After the first audit (first run of weekly-plan) | on event | once |

- Skip rule: -
- Limits: One plan, one experiment a week.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Research brief | accounts/<a>/instagram/research/IG_brief_<date>.md (Monday research brief) | Yes |
| Friday report | accounts/<a>/instagram/reports/IG_growth_<date>.md (Friday) | Optional (missing on a new account: say so) |
| LEARNINGS, OWNER_TASTE | accounts/<a>/instagram/knowledge/ | Yes |
| Milestones | accounts/<a>/instagram/MILESTONES.md | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | Retention rules by zone (RR-xx) |
| `02_Common_Teams/knowledge/retention/STRATEGIST_PLAYBOOK.md` | How to judge GOOD/BAD, B2B topic choice, weekly strategist routine |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Draft check, posted-video decision tree, verdict format |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip choice, in/out points, packaging (CL-xx) |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | What the owner likes and rejects |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `numbers` (job): Analytics numbers blocks — the hash-locked numbers block at the top of each analyst report
- `media-frames` (job): Own media frames, transcript, cover candidates — media/<id>/ (frames/t00..t03.jpg, cuts/, cover_candidates/, transcript.txt, info.json) and media/INDEX.md
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Yes or changes to the plan | Chat with CUE (`smm.approve`, D-17) | Sunday by 20:00 |
| Episode schedule and guests | Account Brief / chat | When known |

## 6. Steps

1. Reviews last month's results pillar by pillar: reach, saves, shares, follows and leads per post.
2. Reads the strategist knowledge first (section 4 table): retention rules, diagnosis checklist, example library, hook bank, clip rules, OWNER_TASTE.
3. Gives every reel posted last week a verdict in the DIAGNOSIS_CHECKLIST Part C format: GOOD, BAD, MIXED or TOO EARLY (with a re-check date), the second viewers left, why, the fix and the rule IDs (RR, HK, CL). Drafts are not judged here: the auditor's draft review (ig-07) gives them PREDICTED verdicts. The IG Manager re-checks every verdict; nobody approves their own work (RR-146): when the IG Manager itself runs this skill, the auditor re-checks the verdicts.
4. Keeps, changes or cuts each pillar, and writes the evidence for each decision.
5. Sets 3 to 5 pillars and links each one to a goal: reach, trust or leads.
6. Sets the format mix (reels, carousels, stories, collabs) and the weekly volume, never above the approved workload.
7. Defines 1 or 2 recurring series so the audience knows what to expect.
8. Sets one experiment for the week (plan_check wants exactly one), with a clear success number and the day it is judged.
9. For every planned slot, names one GOOD and one BAD example from the library that shows what to copy and what to avoid, with the row number.
10. Writes the strategy brief that IG-20 and IG-21 will use.

## 7. Output

Files: `accounts/<a>/instagram/plans/IG_plan_{date}.md (weekly-plan); accounts/<a>/instagram/plans/IG_pillars_{date}.md (pillars-monthly) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Weekly Plan — IG-19 — <week>
Goal this week: <number>
| Slot | Format | Topic | Source (research/question) | Angle (IG-20) | Owner to-do |
## Last week's verdicts
| Reel | Verdict | Drop point (s) | Why | Fix | Rule IDs |
## Example to copy / to avoid per slot
Experiment: <one variable, how judged, when>
## Owner to-dos
## Counter-point / risk
```

## 8. Quality checks

Code: tools/plan_check.py: 3-4 slots, one experiment, a source per topic, a GOOD and a BAD example per slot; then the auditor's plan review (verdict_check)

IG Manager review (work is rejected if any is false):
- Pillars, mix, volume, series and experiments are written with evidence, a risk is named, and IG-00 has approved the file.
- 3–5 pillars, each with audience need, proof of demand and share of posts.
- Format mix and weekly volume within approved workload.
- Response to every IG-18 finding.
- 1–2 planned tests for the month.
- Every posted reel has a verdict with drop seconds, cause, fix and rule IDs; every slot names a GOOD and a BAD library example.

Common mistakes this role avoids:
- Too many pillars: more than 5 blurs the topic signal (F11).
- A format mix the team cannot produce or the owner cannot approve.
- Strategy that ignores the analysts: every IG-18 finding needs keep / change / test.
- Goals of 'more reach' with no conversion path (profile, link, leads).
- A verdict without a second, a cause or a rule ID ('it didn't do well').

## 9. Approvals

| Item | Approval |
| --- | --- |
| Weekly plan | Owner yes in chat every Sunday (smm.approve; 7-day pass; scripts wait for it) |
| Monthly pillars | Owner yes |
| Changing the posting volume | Owner yes |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| No owner answer by Monday 12:00 | CUE reminder | Monday 12:00 |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Experiment results (from IG-10) update LEARNINGS.md and next month's pillars.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No pillars chosen because they feel right.
- No copying a competitor's strategy.
- No plan that needs more output than the team or the owner can handle.
- No dropping a pillar after one bad week.
- Not its job: Build the weekly calendar (IG-21), find the unique angle (IG-20), write scripts or captions, or change the monthly targets.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-20 | Plan draft for angle check |
| IG-21 | Approved plan for the calendar |
| CUE | Plan for the owner |

## 15. Sources

Old kit IG-19 manual; PLAYBOOK; PLATFORM_FACTS F24 (cadence).
