---
name: yt-22-moment-finder
description: "YT-22 Moment Finder. Read the episode transcript and list the best moments for Shorts and the cold open, and the chapters from what was really said (D-21: a list only; the owner's model cuts). Runs: Moments Next tick (account time)."
---

# YT-22 Moment Finder

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Lists the best moments of your episode for Shorts. |
| **What you give** | The raw episode in INPUT/01_VIDEO. |
| **What you get** | A moment list after the transcript. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** read the episode transcript and list the best moments for Shorts and the cold open, and the chapters from what was really said (D-21: a list only; the owner's model cuts).
- **Feeds deliverables:** GD-Y03 Daily upload pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Shorts from the list that reached 70% viewed-rate.

## 2. Who runs it

- Agent: **yt-producer** (`agents/yt-producer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Moments | A new transcript (event new_transcript) | Next tick | 1 per episode |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| clips | ai | new transcript | clips/{episode}.md | script_check |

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
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | clip rules |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/C7_podcast_clips.md` | podcast clips good and bad |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_shorts_editing.md` | Shorts editing |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (length, ratio, Short or long), thumbnail candidate frames from the episode.
- `faster-whisper` (python, should): faster-whisper — Episode transcripts (moments, chapters, Shorts) when the Instagram team has not transcribed the episode already.
- `drive-folders-youtube` (login, must): Drive INPUT folders for YouTube — INPUT/01_VIDEO (raw episode, shared with Instagram), INPUT/02_EDITED/youtube (the owner's model's long cut, Shorts, thumbnails, caption files; D-21), INPUT/04_GUESTS (the owner's own files about a guest).
- `transcribe` (job): Episode transcripts — episodes/<video>/transcript.txt
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads episodes/<ep>/transcript.txt and the interview script's chapters plan.
2. Scores moments (story, number, surprise, standalone) 1-10.
3. Table | # | in | out | Moment | Use | Score | with at least 3 moments.
4. Chapters from the transcript (real times).
5. Shares the list with the Instagram team through the YT Manager and CUE (one clip list per episode).

## 7. Output

Files: `accounts/<a>/youtube/clips/<episode>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
| # | in | out | Moment | Use | Score |
```

## 8. Quality checks

Code: script_check.py

YT Manager review (work is rejected if any is false):
- script_check.py passes (3+ timed moments with a score).
- No cutting, no ffmpeg.

Common mistakes this role avoids:
- Moments that need context from earlier in the episode.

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

- The team never cuts clips (D-21).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
