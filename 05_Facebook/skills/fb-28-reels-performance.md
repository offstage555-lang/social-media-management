---
name: fb-28-reels-performance
description: "FB-28 Reels and Length Test. Judge each reel and video by views, non-follower share where shown, watch time and shares, and run the length test (under 30 s, 30-60 s, 60-90 s, full) to tell the clip picker and the writer what to change. Runs: Reels check Thursday 13:15 (account time)."
---

# FB-28 Reels and Length Test

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Tells the team which clip lengths and openings work on your Page. |
| **What you give** | Nothing. |
| **What you get** | A Thursday report. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** judge each reel and video by views, non-follower share where shown, watch time and shares, and run the length test (under 30 s, 30-60 s, 60-90 s, full) to tell the clip picker and the writer what to change.
- **Feeds deliverables:** GD-F07 Weekly Facebook report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** A clear length winner after 6+ posts per length; changes the picker made from it.

## 2. Who runs it

- Agent: **fb-analyst** (`agents/fb-analyst.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Reels check | reels-performance | Thursday 13:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| reels-performance | ai | Thu 13:15 | analysis/FB_reels_{date}.md | analytics_check |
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
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F2, F6 |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 10 |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | diagnosis checklist |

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

1. Starts from the Python numbers block (reels, lengths, posts); explains, never retypes numbers.
2. Findings, why, data gaps, '## For FB-13' (lengths and moments) and '## For FB-14' (line 1 patterns), '## Feedback into captions'.

## 7. Output

Files: `accounts/<a>/facebook/analysis/FB_reels_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# Reels and length test — FB-28 — <date>
<numbers block>
## Findings
## Feedback into captions
```

## 8. Quality checks

Code: analytics_check.py

FB Manager review (work is rejected if any is false):
- analytics_check.py passes.
- No ranking by raw counts; index against the Page's median.

Common mistakes this role avoids:
- Naming a winner with fewer than 6 posts per length.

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
