---
name: yt-31-community-posts
description: "YT-31 Community Posts. Write the week's community posts (poll, text or image) from the episode, to bring viewers back between uploads. Runs: Scripts Tuesday 10:30 (account time)."
---

# YT-31 Community Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the community tab posts. |
| **What you give** | Post them in Studio (or the app). |
| **What you get** | With the scripts. |
| **Your approval** | Part of the plan. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the week's community posts (poll, text or image) from the episode, to bring viewers back between uploads.
- **Feeds deliverables:** GD-Y03 Daily upload pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Community post engagement; returning viewers.

## 2. Who runs it

- Agent: **yt-writer** (`agents/yt-writer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Scripts | scripts | Tuesday 10:30 | 1-2 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:30 + first run | scripts/YT_short_{date}_*.md / scripts/YT_community_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/research/youtube/A2_growth.md` | growth |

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

1. Reads the plan's community slots.
2. Type text, poll (2-5 options) or image; under 1,500 characters.
3. Ties the post to the episode.

## 7. Output

Files: `accounts/<a>/youtube/scripts/YT_community_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
Type: poll
## Post
## Options
```

## 8. Quality checks

Code: script_check.py

YT Manager review (work is rejected if any is false):
- script_check.py passes.

Common mistakes this role avoids:
- Posts with no link to an upload.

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

- No blocked niche phrases.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
