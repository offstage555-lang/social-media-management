---
name: yt-02-news-scout
description: "YT-02 News and Platform Watch. Watch YouTube's own changes (policy, features, API, quota) and the niche's news, so the plan and the code stay correct. Runs: Platform check Monday 11:30 (account time)."
---

# YT-02 News and Platform Watch

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Watches YouTube's own changes and the niche's news. |
| **What you give** | Nothing. |
| **What you get** | A line in the brief when something changes for us. |
| **Your approval** | A rule change needs your yes. |
| **When you hear from it** | Same day if a change breaks uploads. |

## 1. Job and growth deliverable

- **Job:** watch YouTube's own changes (policy, features, API, quota) and the niche's news, so the plan and the code stay correct.
- **Feeds deliverables:** GD-Y01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Platform changes caught within one week of YouTube's announcement (target 100%).

## 2. Who runs it

- Agent: **yt-researcher** (`agents/yt-researcher.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 6 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Platform check | Schedule (platform-check) | Monday 11:30 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| platform-check | ai | Mon 11:30 | board/platform_watch.md | - |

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
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | verified platform facts (V #7 quota) |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 11-12 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads YouTube Official Blog, Creator Insider, the Help Center change log and the Data API revision history (public pages).
2. Lists each change with its date and source, and what it changes for us (a rule, a checker limit, an owner step).
3. Flags a change that touches a hard limit in rules/PLATFORM_FACTS.md (title length, tags, Shorts length, quota) as a proposal for the YT Manager.
4. Reads the niche's news for interview angles (two lines each, source URL).

## 7. Output

Files: `accounts/<a>/youtube/board/platform_watch.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## YouTube changes
| Date | Change | Source | What it changes for us |
```

## 8. Quality checks

Code: -

YT Manager review (work is rejected if any is false):
- Each change has a date and an official URL.
- A limit change is marked 'proposal for PLATFORM_FACTS'.
- Nothing older than 30 days is listed as new.

Common mistakes this role avoids:
- Treating a creator rumour as a platform fact.
- Missing the API revision history (quota and endpoint changes break the sender).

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

- No editing rules or code: proposals only.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
