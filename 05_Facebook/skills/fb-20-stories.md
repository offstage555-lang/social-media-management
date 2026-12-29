---
name: fb-20-stories
description: "FB-20 Stories. Plan Stories on 3-5 days a week (a photo, or a video of 60 s or less, each its own story) from the week's posts; stories cannot be scheduled in Meta's API, so Postiz posts them just in time. Runs: Drafts Tuesday 10:15; Packaging Daily 14:15 (account time)."
---

# FB-20 Stories

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Plans short Stories for 3-5 days a week. |
| **What you give** | Nothing. |
| **What you get** | Story posts in the day's pack. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** plan Stories on 3-5 days a week (a photo, or a video of 60 s or less, each its own story) from the week's posts; stories cannot be scheduled in Meta's API, so Postiz posts them just in time.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Stories on 3-5 days a week; story replies (Messenger) per story.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 4 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:15 | 1 plan a week |
| Packaging | packaging | Daily 14:15 | 1 story post a day at most |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:15 + first run | scripts/FB_text_{date}_*.md / scripts/FB_card_{date}_*.md / scripts/FB_story_{date}_*.md | script_check |
| packaging | ai | daily 14:15 | pack/{week}/{date}/post_*.md | pack_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick). Facebook jobs run at :15/:45 (Instagram :00, YouTube :30).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, Page, episode link) | Yes |
| Rules | 05_Facebook/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/facebook/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 9 cadence |
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | stories 3-5 days |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Writes scripts/FB_story_<date>_<slug>.md: 'Media: photo|video', '## Frames' (1-5 items, 10 words or fewer each).
2. Packaging: one post per story (Kind story, one media, ## Keywords); a media file already used in a published post is not reused as a story (FF-05).
3. Stories do not count in the ramp's feed posts; one story slot a day.

## 7. Output

Files: `accounts/<a>/facebook/scripts/FB_story_{date}_<slug>.md; accounts/<a>/facebook/pack/{week}/{date}/post_<n>.md (Kind: story)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
Media: photo
## Frames
- <10 words or fewer>
```

## 8. Quality checks

Code: script_check.py

FB Manager review (work is rejected if any is false):
- script_check.py passes.
- Video stories 60 s or less.

Common mistakes this role avoids:
- A story with a link sticker to an external site (FD-05).
- Reusing a published post's media.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the FB Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | FB Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy strike, token leak, a crisis comment) | FB Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the FB Manager or the owner clears it (`smm.runner clear --platform facebook`).
- A platform limit (Reels API 30 a day, rate limit, link allowance, App Review) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No story links outside the allowance.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
