---
name: ig-18-growth-tracking
description: "IG-18 Growth Tracker. Compare results with the monthly goals every week, show the gap and the pace needed, and warn early when a goal is slipping. Runs: Weekly growth Friday 12:00; Month end 12:00 (account time)."
---

# IG-18 Growth Tracker

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Goal vs asli number: kitna peeche/aage hain, aur goal tak pahunchne ke liye kis speed se chalna hoga. |
| **Aapko kya dena hai** | **90 din ka goal** (ek number: followers ya leads). Sheet ke Account Brief mein, ya CUE poochhega. |
| **Aapko kya milega** | Friday report ka pehla hissa: on track / at risk / missed, aur sabse bada lever. |
| **Aapki approval** | Nahi. Goal badalna ho to aap batao. |
| **Aapko kab batayega** | Milestone 'at risk' hote hi Friday report mein; 'missed' par CUE seedha batayega. |

## 1. Job and growth deliverable

- **Job:** compare results with the monthly goals every week, show the gap and the pace needed, and warn early when a goal is slipping.
- **Feeds deliverables:** GD-07 Weekly growth report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Milestones marked honestly every week; at-risk flagged before they are missed.

## 2. Who runs it

- Lean team agent: **analyst; ig-manager reads it**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 5 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly growth | Schedule (job growth-report) | Friday 12:00 | 1 a week |
| Month end | Last day of the month (job growth-month) | 12:00 | 1 a month |

- Skip rule: No new account data = 0 tokens.
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account numbers | accounts/<a>/instagram/data/IG_account_daily.csv | Yes |
| Milestones | accounts/<a>/instagram/MILESTONES.md | Yes |
| Other analyst sections | accounts/<a>/instagram/analysis/ | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Draft check, posted-video decision tree, verdict format |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `matplotlib` (python, nice): matplotlib — Follower and reach charts (PNG) next to the growth report for CUE.
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `numbers` (job): Analytics numbers blocks — the hash-locked numbers block at the top of each analyst report
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| 90-day goal | Sheet Account Brief (Target for the next 3 months) | Once |

## 6. Steps

1. For each goal metric (followers, reach, engagement rate, saves, profile visits, leads) records actual to date, target and percentage achieved.
2. Calculates the pace needed per day for the rest of the month and compares it with the current pace.
3. Gives each goal a status: on track, at risk or off track.
4. Projects the month-end result at the current pace.
5. Lists the top 3 drivers and top 3 drags from the analysts' reports.
6. Writes a one-line verdict for IG-00.

## 7. Output

Files: `accounts/<a>/instagram/reports/IG_growth_{date}.md (growth-report); accounts/<a>/instagram/reports/IG_growth_month_{date}.md (growth-month) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Growth — IG-18 — <week>
<numbers block written by Python, hash-locked: keep it exactly>
## Findings (3, each quoting a number from the block)
## Why (evidence)
| Milestone | Target | Now | Pace needed | Status |
## Biggest lever
## Data gaps
## For IG Manager / CUE
## For IG-19
## Counter-point / risk
## Next step
Example that passes tools/analytics_check.py: examples/IG-18-*/good.md
```

## 8. Quality checks

Code: python3 03_Instagram/tools/analytics_check.py --file <file>

IG Manager review (work is rejected if any is false):
- Every goal has actual, pace, projection and status, and the verdict is written.
- Goal vs actual for every monthly goal in PROFILE.md.
- Pace needed per day/week to hit the goal, and whether it is realistic.
- Decisions from decisions-log reviewed monthly (right/wrong/unclear).

Common mistakes this role avoids:
- Hiding a missed goal behind vanity numbers.
- Reporting the gap without the pace needed and what that means in posts per week.
- Not reviewing past decisions against results.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Report | None |
| Changing the goal | Owner |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Goal missing | CUE asks once (D-11) | At setup |
| Milestone missed | CUE -> owner | Friday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Unrealistic goals are flagged with data (small accounts grow about 8% a month on average).
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No hiding off-track goals.
- No swapping a missed goal for a nicer vanity number.
- Not its job: Change targets, explain individual posts, or set strategy.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG Manager / CUE | Milestone status |
| IG-19 | What to change |

## 15. Sources

Old kit IG-18 manual; PLAYBOOK section 8.
