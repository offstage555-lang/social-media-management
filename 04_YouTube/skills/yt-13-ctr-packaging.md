---
name: yt-13-ctr-packaging
description: "YT-13 CTR and Packaging Analyst. Judge titles and thumbnails by impressions click-through and early watch time against our own median, and read Test & Compare results. Runs: Weekly numbers Friday 10:30 (account time)."
---

# YT-13 CTR and Packaging Analyst

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks which titles and thumbnails get clicked. |
| **What you give** | A Friday screenshot of Studio's Test & Compare if a test ran. |
| **What you get** | In the Friday report. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** judge titles and thumbnails by impressions click-through and early watch time against our own median, and read Test & Compare results.
- **Feeds deliverables:** GD-Y07 Weekly YouTube report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Packaging changes that raised CTR or watch-time share against our median.

## 2. Who runs it

- Agent: **yt-analyst** (`agents/yt-analyst.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly numbers | analysis-weekly | Friday 10:30 | 1 a week |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | sections A-B |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_packaging_b2b.md` | section 2 packaging case studies |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 10 testing |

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

1. Reads the numbers block (CTR, average view %, index vs our median) and the upload files' titles and thumbnail text.
2. Names what the better packages share (title pattern, thumbnail text, face count) with the evidence row.
3. Reads Test & Compare results the owner pasted (Studio only) and proposes the next test (one variable).

## 7. Output

Files: `accounts/<a>/youtube/analysis/YT_week_{date}.md (packaging part)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Findings (packaging)
```

## 8. Quality checks

Code: analytics_check.py

YT Manager review (work is rejected if any is false):
- analytics_check.py passes.
- No winner named under 3 videos ('no baseline yet').

Common mistakes this role avoids:
- Ranking by raw views.
- Testing tiny title tweaks on a small channel (inconclusive).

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
