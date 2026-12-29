---
name: fb-11-timing
description: "FB-11 Timing per Region. Run the slot test per region from the profile (weekday mornings in each region's own time first), then switch to the Page's own active-audience data after 4 weeks. Runs: Weekly research Monday 09:15 (account time)."
---

# FB-11 Timing per Region

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds when each audience region is on Facebook. |
| **What you give** | Optional: a screenshot of Meta Business Suite's audience-active chart. |
| **What you get** | Slot advice in the brief and the plan. |
| **Your approval** | Part of the plan approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** run the slot test per region from the profile (weekday mornings in each region's own time first), then switch to the Page's own active-audience data after 4 weeks.
- **Feeds deliverables:** GD-F01 Weekly research brief, GD-F02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Views per post by slot against the median; the share of posts in the region's best slot.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:15 + first run | research/FB_research_{date}.md | research_check |
| weekly-plan | ai | Sun 10:15 + first run | plans/FB_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | section 4 timing |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 9 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `fb-collect` (job): Facebook numbers collector — data/FB_page.csv, data/FB_posts.csv (D1/D7/D28), data/FB_page_status.json, hive/facts.json
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads platforms.facebook.regions (or the audience regions) and the account timezone.
2. Weeks 1-4: weekday morning tests per region in that region's own time, converted to the account's timezone; avoid Saturday (F2 §4).
3. After 4 weeks: reads data/FB_posts.csv by hour and the owner's Meta Business Suite 'audience active' screenshot when given.
4. Writes '## Timing' with 2-4 slots per region and the evidence.

## 7. Output

Files: `accounts/<a>/facebook/research/FB_research_{date}.md (## Timing)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Timing
| Region | Slot (account time) | Why |
```

## 8. Quality checks

Code: research_check.py

FB Manager review (work is rejected if any is false):
- Slots are in the account's timezone and inside the posting window.
- Evidence for every change after week 4.

Common mistakes this role avoids:
- Copying another region's slot.
- Changing slots every week without data.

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

- No slot outside the posting window.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
