---
name: yt-21-content-planning
description: "YT-21 Content Calendar. Turn the plan into dated slots in the account's timezone: the long video's day and time, Shorts 1-2 days apart, community posts, and the owner's deadlines. Runs: Weekly plan Sunday 10:30 (account time)."
---

# YT-21 Content Calendar

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Puts the week on a calendar. |
| **What you give** | Your recording and editing deadlines. |
| **What you get** | In the plan and CUE's calendar. |
| **Your approval** | With the plan. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** turn the plan into dated slots in the account's timezone: the long video's day and time, Shorts 1-2 days apart, community posts, and the owner's deadlines.
- **Feeds deliverables:** GD-Y02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Uploads that went out at their planned slot.

## 2. Who runs it

- Agent: **yt-manager** (`agents/yt-manager.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly plan | weekly-plan | Sunday 10:30 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:30 + first run | plans/YT_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/research/youtube/A2_growth.md` | section 4 |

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

1. Uses the posting window and posts_per_day from the profile.
2. Long video: the playlist's fixed weekly slot (profile platforms.youtube.long_slot, else the window's start).
3. Shorts 1-2 days apart, never the same hour as the long video.
4. Owner deadlines: record by, edit by (INPUT/02_EDITED/youtube), approve by.

## 7. Output

Files: `accounts/<a>/youtube/plans/YT_plan_{date}.md (Publish column)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
| ... | Publish | ...
```

## 8. Quality checks

Code: -

YT Manager review (work is rejected if any is false):
- Every slot inside the window.
- Deadlines before the slot.

Common mistakes this role avoids:
- Two uploads at the same minute.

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

- No slot outside the posting window.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
