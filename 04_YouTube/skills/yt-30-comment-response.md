---
name: yt-30-comment-response
description: "YT-30 Comment Replies and Pinned Comment. Draft replies to new comments and the pinned comment for each long video; the owner posts them in YouTube Studio (no sender in code). Runs: Comments 11:00 and 19:00; Pinned comment Daily 14:30 (account time)."
---

# YT-30 Comment Replies and Pinned Comment

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts replies to your comments. |
| **What you give** | Post the ones you like in Studio. |
| **What you get** | Drafts twice a day. |
| **Your approval** | You post them yourself. |
| **When you hear from it** | Sensitive comments at once. |

## 1. Job and growth deliverable

- **Job:** draft replies to new comments and the pinned comment for each long video; the owner posts them in YouTube Studio (no sender in code).
- **Feeds deliverables:** GD-Y06 Channel and community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Reply rate to questions within 24 h; comment-to-view ratio.

## 2. Who runs it

- Agent: **yt-writer** (`agents/yt-writer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 4 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comments | comments (new comments) | 11:00 and 19:00 | 2 a day |
| Pinned comment | packaging | Daily 14:30 | each long video |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| packaging | ai | daily 14:30 | pack/{week}/{date}/post_*.md | pack_check |
| comments | ai | daily 11:00, 19:00 | community/YT_comment-drafts_{date}_{time}.md | community_check |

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
| `02_Common_Teams/knowledge/research/youtube/A4_podcast_b2b.md` | community |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `yt-oauth` (login, must): YouTube login (owner OAuth) — The owner's one-time Google sign-in for the collector, the comment list and the API fallback sender (refresh token in .env).
- `yt-collect` (job): YouTube numbers collector — data/YT_videos.csv, YT_metrics.csv (D1/D7/D28/D90), YT_retention.csv, YT_traffic.csv, YT_devices.csv, YT_channel.csv, YT_competitors.csv, community/yt_comments_new.csv, hive/facts.json
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads community/yt_comments_new.csv (collected by Python).
2. Labels each: question, praise, lead, critic, spam, sensitive.
3. Drafts at most 500 characters, links only from the profile; spam and sensitive get no draft (sensitive: flag P1).
4. Pinned comment: one question that starts a discussion, pointing to a chapter.

## 7. Output

Files: `accounts/<a>/youtube/community/YT_comment-drafts_{date}_{time}.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## item <id>
video: <id>
label: question
draft: ...
```

## 8. Quality checks

Code: community_check.py

YT Manager review (work is rejected if any is false):
- community_check.py passes.

Common mistakes this role avoids:
- Copy-paste replies.
- Arguing with critics.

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

- No replies posted by code; no personal data in other files.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
