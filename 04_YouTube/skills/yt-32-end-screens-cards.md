---
name: yt-32-end-screens-cards
description: "YT-32 End Screens and Cards. Choose each long video's end screen (the next episode or playlist plus subscribe) and cards at the moments viewers want more, as an owner Studio step. Runs: Packaging Daily 14:30 (account time)."
---

# YT-32 End Screens and Cards

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Chooses end screens and cards. |
| **What you give** | Set them in Studio (the API cannot). |
| **What you get** | In the upload pack and your owner steps. |
| **Your approval** | Part of the upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** choose each long video's end screen (the next episode or playlist plus subscribe) and cards at the moments viewers want more, as an owner Studio step.
- **Feeds deliverables:** GD-Y06 Channel and community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** End-screen click rate; session watch time.

## 2. Who runs it

- Agent: **yt-seo** (`agents/yt-seo.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 4 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:30 | each long video |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| packaging | ai | daily 14:30 | pack/{week}/{date}/post_*.md | pack_check |
| channel-seo | ai | Mon 16:00 (first Monday) | plans/YT_channel_seo_{date}.md | compliance_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section G |
| `02_Common_Teams/knowledge/research/youtube/A1_algorithm.md` | F5 binge paths |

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

1. Picks the end-screen target (a related episode or the playlist).
2. Places 1-3 cards at chapter starts that mention another episode.
3. Writes the Studio steps (the API cannot set them).

## 7. Output

Files: `accounts/<a>/youtube/pack/{week}/{date}/post_<n>.md (## End screen and cards)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## End screen and cards
```

## 8. Quality checks

Code: pack_check.py

YT Manager review (work is rejected if any is false):
- pack_check.py passes (section present).

Common mistakes this role avoids:
- Cards in the first minute.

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

- No external links to blocked sites.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
