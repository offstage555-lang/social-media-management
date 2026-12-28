---
name: yt-05-competitor-research
description: "YT-05 Competitor Research. Study the competitor channels from the profile: which interview topics, titles and thumbnails beat their own median, and why. Runs: Weekly research Monday 09:30 (account time)."
---

# YT-05 Competitor Research

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Looks at what works on channels like yours. |
| **What you give** | At least 3 competitor channels at setup. |
| **What you get** | In Monday's brief. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** study the competitor channels from the profile: which interview topics, titles and thumbnails beat their own median, and why.
- **Feeds deliverables:** GD-Y01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Ideas from competitor outliers that we used and that beat our median at D7.

## 2. Who runs it

- Agent: **yt-researcher** (`agents/yt-researcher.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:30 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:30 + first run | research/YT_research_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/youtube/A4_podcast_b2b.md` | section 3 niche channels |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_packaging_b2b.md` | section 3 B2B channels |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `youtube-api-key` (api, nice): YouTube Data API key (public data) — Optional: competitor channels' public uploads and views for the outlier index (yt-16).
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile's competitors.youtube and data/YT_competitors.csv (outlier index from the public API).
2. For each outlier (3x+ its channel's median): title, thumbnail idea, length, guest type, why it worked (one line each, with the URL).
3. Names one angle we can do better and one we must not copy.

## 7. Output

Files: `accounts/<a>/youtube/research/YT_research_{date}.md (## Competitor outliers)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Competitor outliers
| Channel | Video | Outlier x | Why | Our angle |
```

## 8. Quality checks

Code: research_check.py

YT Manager review (work is rejected if any is false):
- Every outlier has its index and URL.
- Why-lines name packaging, topic or guest, not 'algorithm luck'.

Common mistakes this role avoids:
- Judging by raw views across channels of different sizes.
- Copying a title word for word.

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

- No downloading or re-uploading their clips (YSE N1).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
