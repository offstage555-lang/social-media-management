---
name: yt-26-description-chapters
description: "YT-26 Description and Chapters. Write the description (line 1: main keyword, guest and credential; the host's full name from the profile), the chapters from the real transcript times, and 2-3 hashtags at the end. Runs: Packaging Daily 14:30 (account time)."
---

# YT-26 Description and Chapters

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the description and chapters. |
| **What you give** | Nothing. |
| **What you get** | In the upload pack. |
| **Your approval** | Part of the upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the description (line 1: main keyword, guest and credential; the host's full name from the profile), the chapters from the real transcript times, and 2-3 hashtags at the end.
- **Feeds deliverables:** GD-Y03 Daily upload pack, GD-Y05 Published uploads (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Search share of traffic; chapters shown on every long video.

## 2. Who runs it

- Agent: **yt-writer** (`agents/yt-writer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:30 | each upload |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| packaging | ai | daily 14:30 | pack/{week}/{date}/post_*.md | pack_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section F, 4.3 description template, 4.4 chapters |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 4-5 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, should): faster-whisper — Episode transcripts (moments, chapters, Shorts) when the Instagram team has not transcribed the episode already.
- `transcribe` (job): Episode transcripts — episodes/<video>/transcript.txt
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Line 1-2: the main keyword, the guest's name and credential, the host's full name (profile).
2. Short summary, links only from the profile (episode link).
3. Chapters: from the moment list / transcript, 00:00 first, at least 3, each 10 s or more, keyword-clear labels.
4. Hashtags: topic tag first, then the host's name tags (the first 3 show above the title).
5. Max 5,000 bytes; no '<' or '>'.

## 7. Output

Files: `accounts/<a>/youtube/pack/{week}/{date}/post_<n>.md (## Description, ## Chapters, ## Hashtags)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Description
## Chapters
00:00 ...
## Hashtags
```

## 8. Quality checks

Code: pack_check.py

YT Manager review (work is rejected if any is false):
- pack_check.py passes (chapters, length, host names).

Common mistakes this role avoids:
- 'Intro' or 'Part 2' chapter labels.
- Chapters guessed from the script, not the edit.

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

- No links to sites the niche pack blocks.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
