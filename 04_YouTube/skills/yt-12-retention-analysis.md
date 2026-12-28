---
name: yt-12-retention-analysis
description: "YT-12 Retention Analyst. Read the retention curve of every long video and map each drop to the segment of the interview script at that time, so the next script fixes it. Runs: Weekly numbers Friday 10:30; Episode review 13:30 when due (account time)."
---

# YT-12 Retention Analyst

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Shows where viewers leave each episode and what to change. |
| **What you give** | Nothing. |
| **What you get** | In the Friday report. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** read the retention curve of every long video and map each drop to the segment of the interview script at that time, so the next script fixes it.
- **Feeds deliverables:** GD-Y07 Weekly YouTube report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Drops matched to a script segment (target: every drop over 3 points); next scripts that changed because of it.

## 2. Who runs it

- Agent: **yt-analyst** (`agents/yt-analyst.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly numbers | analysis-weekly | Friday 10:30 | 1 a week |
| Episode review | episode-review (D7, D28, D90) | 13:30 when due | each episode |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| episode-review | ai | daily 13:30 | analysis/YT_episode_{date}.md | analytics_check |
| analysis-weekly | ai | Fri 10:30 | analysis/YT_week_{date}.md | analytics_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, timezone, posting window, channel) | Yes |
| Rules | 04_YouTube/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/youtube/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | diagnosis checklist |
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section D reading the graph |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `yt-oauth` (login, must): YouTube login (owner OAuth) — The owner's one-time Google sign-in for the collector, the comment list and the API fallback sender (refresh token in .env).
- `yt-collect` (job): YouTube numbers collector — data/YT_videos.csv, YT_metrics.csv (D1/D7/D28/D90), YT_retention.csv, YT_traffic.csv, YT_devices.csv, YT_channel.csv, YT_competitors.csv, community/yt_comments_new.csv, hive/facts.json
- `numbers` (job): Analytics numbers blocks — the hash-locked numbers block at the top of each analyst report (C-67)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the Python numbers block (retention at 0:30, end, biggest drops with times) and the episode's interview script.
2. For each drop: the script segment at that time, the likely cause (DIAGNOSIS_CHECKLIST), one fix for the next script.
3. Writes '## Feedback into scripts' with lines for YT-09 (interview script) and YT-23 (Shorts).

## 7. Output

Files: `accounts/<a>/youtube/analysis/YT_week_{date}.md; accounts/<a>/youtube/analysis/YT_episode_{date}.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Findings
## Why (evidence)
## Data gaps
## Feedback into scripts
## For YT-09
## Counter-point / risk
## Next step
```

## 8. Quality checks

Code: analytics_check.py

YT Manager review (work is rejected if any is false):
- analytics_check.py passes (numbers only from the block).
- Every drop has a segment and a fix.
- '## Feedback into scripts' exists.

Common mistakes this role avoids:
- Guessing a drop second the data does not have.
- Blaming the algorithm.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the YT Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | YT Manager (NEED, never guessed) | Same run |
| P1 (legal, policy strike, token leak) | YT Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the YT Manager or the owner clears it (`smm.runner clear --platform youtube`).
- A platform limit (quota, upload bucket, audit lock) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (YT-33) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No numbers that are not in the block.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
