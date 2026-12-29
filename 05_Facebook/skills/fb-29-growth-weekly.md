---
name: fb-29-growth-weekly
description: "FB-29 Growth Tracker (weekly and 28-day). Report the week's and every 28 days' growth: views per post by kind, follows, the ramp's stage, topics judged against competitor outliers first; feeds the plan and the pillars. Runs: Growth Friday 10:15; 28-day review every 28 days (account time)."
---

# FB-29 Growth Tracker (weekly and 28-day)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Reports your Facebook growth every Friday and every 28 days. |
| **What you give** | Nothing. |
| **What you get** | The Friday report through CUE. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** report the week's and every 28 days' growth: views per post by kind, follows, the ramp's stage, topics judged against competitor outliers first; feeds the plan and the pillars.
- **Feeds deliverables:** GD-F07 Weekly Facebook report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** The ramp moves up only while views per post hold (FD-01); the 90-day goal on track.

## 2. Who runs it

- Agent: **fb-analyst** (`agents/fb-analyst.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Growth | growth-weekly | Friday 10:15 | 1 a week |
| 28-day review | review-28 | every 28 days | 1 |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| growth-weekly | ai | Fri 10:15 | reports/FB_growth_{date}.md | analytics_check |
| review-28 | ai | every 28 days | reports/FB_review28_{date}.md | analytics_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick). Facebook jobs run at :15/:45 (Instagram :00, YouTube :30).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, Page, episode link) | Yes |
| Rules | 05_Facebook/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/facebook/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/research/facebook/R2_fb_deeper.md` | N16 28-day cycle |
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | growth |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `fb-collect` (job): Facebook numbers collector — data/FB_page.csv, data/FB_posts.csv (D1/D7/D28), data/FB_page_status.json, hive/facts.json
- `numbers` (job): Analytics numbers blocks — the hash-locked numbers block at the top of each analyst report (C-67)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Starts from the Python numbers block (page, posts, competitors, lengths).
2. Findings, why, data gaps, '## For FB-08' and '## For FB-10', '## Feedback into captions', counter-point, next step.

## 7. Output

Files: `accounts/<a>/facebook/reports/FB_growth_{date}.md; accounts/<a>/facebook/reports/FB_review28_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# Growth weekly — FB-29 — <date>
<numbers block>
## Findings
## Feedback into captions
```

## 8. Quality checks

Code: analytics_check.py

FB Manager review (work is rejected if any is false):
- analytics_check.py passes.

Common mistakes this role avoids:
- Growth claims without the block's numbers.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the FB Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | FB Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy strike, token leak, a crisis comment) | FB Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the FB Manager or the owner clears it (`smm.runner clear --platform facebook`).
- A platform limit (Reels API 30 a day, rate limit, link allowance, App Review) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No numbers outside the block.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
