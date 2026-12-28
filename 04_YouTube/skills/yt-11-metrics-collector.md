---
name: yt-11-metrics-collector
description: "YT-11 Metrics Collector (Python). Pull the channel's numbers through the official YouTube Data and Analytics APIs twice a day (Python, 0 tokens) so every report quotes real numbers. Runs: Collect 06:30 and 18:30 (account time)."
---

# YT-11 Metrics Collector (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Pulls your YouTube numbers twice a day (no AI). |
| **What you give** | Your one-time YouTube login (yt_oauth.py). |
| **What you get** | Numbers in every report. |
| **Your approval** | None. |
| **When you hear from it** | If the login expires: same day. |

## 1. Job and growth deliverable

- **Job:** pull the channel's numbers through the official YouTube Data and Analytics APIs twice a day (Python, 0 tokens) so every report quotes real numbers.
- **Feeds deliverables:** GD-Y11 Data (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Data gaps per week (target: none except the documented API limits).

## 2. Who runs it

- Agent: **yt-analyst** (`agents/yt-analyst.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Collect | collect-facts | 06:30 and 18:30 | 2 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| collect-facts | py | daily 06:30, 18:30 | (Python) | - |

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
| `02_Common_Teams/knowledge/research/youtube/A2_growth.md` | section 5 analytics |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 9 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `google-cloud-project` (login, must): Google Cloud project (owner's own) — Holds the YouTube Data API v3 and YouTube Analytics API, the OAuth consent screen and the OAuth clients (one Desktop client for our collector and fallback sender, one Web client for Postiz).
- `yt-oauth` (login, must): YouTube login (owner OAuth) — The owner's one-time Google sign-in for the collector, the comment list and the API fallback sender (refresh token in .env).
- `yt-collect` (job): YouTube numbers collector — data/YT_videos.csv, YT_metrics.csv (D1/D7/D28/D90), YT_retention.csv, YT_traffic.csv, YT_devices.csv, YT_channel.csv, YT_competitors.csv, community/yt_comments_new.csv, hive/facts.json
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. tools/yt_collect.py runs with the owner's OAuth: uploads, D1/D7/D28/D90 snapshots, retention curves of long videos, traffic sources, devices, new comments, competitors (public key).
2. Writes data/YT_*.csv and hive/facts.json; a gap is written 'not available' with the reason.
3. The analyst reads these files; it never calls an API.

## 7. Output

Files: `accounts/<a>/youtube/data/YT_*.csv; accounts/<a>/youtube/hive/facts.json`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
video_id,snapshot,age_days,views,engaged_views,...
```

## 8. Quality checks

Code: -

YT Manager review (work is rejected if any is false):
- The data files exist and are fresh (pulled_at).
- Impressions and CTR are marked 'not available' when the API does not give them (owner's Studio screenshot on Friday).

Common mistakes this role avoids:
- Writing 0 for missing data.
- Comparing public views across the 24 Aug 2026 change (engaged views are the clean number).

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

- No scraping of Studio, no unofficial APIs.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
