---
name: yt-24-thumbnail-brief
description: "YT-24 Thumbnail Brief. Brief every long video's thumbnail from REAL frames of the episode (both guest and host, idle and lightly smiling, shoulders in view, faces never changed), with 3 words at most, and hand the owner the YouTube Studio suggestion step. Runs: Thumbnails Daily 13:00 (account time)."
---

# YT-24 Thumbnail Brief

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Plans each thumbnail from real frames of your episode. |
| **What you give** | Check the faces in Studio when you make it. |
| **What you get** | A brief with the frames and the exact Studio prompt. |
| **Your approval** | Part of the upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** brief every long video's thumbnail from REAL frames of the episode (both guest and host, idle and lightly smiling, shoulders in view, faces never changed), with 3 words at most, and hand the owner the YouTube Studio suggestion step.
- **Feeds deliverables:** GD-Y03 Daily upload pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Thumbnail CTR against our own median; zero face complaints.

## 2. Who runs it

- Agent: **yt-seo** (`agents/yt-seo.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 4 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Thumbnails | thumbnails (new frames) | Daily 13:00 | 1 per long video |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| thumb-frames | py | every 3 h | (Python) | - |
| thumbnails | ai | daily 13:00 | designs/YT_thumbs_{date}.md | compliance_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section B thumbnails, 4.2 brief template |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_packaging_b2b.md` | thumbnail text 1-3 words |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (length, ratio, Short or long), thumbnail candidate frames from the episode.
- `youtube-verified` (login, must): Channel phone verification — Videos over 15 minutes, custom thumbnails and live need a verified channel (1-hour episodes!).
- `drive-folders-youtube` (login, must): Drive INPUT folders for YouTube — INPUT/01_VIDEO (raw episode, shared with Instagram), INPUT/02_EDITED/youtube (the owner's model's long cut, Shorts, thumbnails, caption files; D-21), INPUT/04_GUESTS (the owner's own files about a guest).
- `thumb-frames` (job): Thumbnail candidate frames — media/<video>/frames/*.jpg and media/<video>/INDEX.md (real frames only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads media/<video>/INDEX.md (frames from tools/thumb_frames.py) and the upload's title.
2. Picks one frame per person: idle, professional, lightly smiling, not mid-speech, shoulders not cut; writes the frame file names.
3. Layout: guest and host side by side, podcast style, plain background, 16:9, 1280x720.
4. Text: 3 words at most, not repeating 3 words of the title.
5. Writes the owner's Studio step: the exact prompt for YouTube Studio's own 'Get suggestions' / 'Ask something' box (keep both faces exactly as in the frames), then check the faces.
6. Shorts covers: the owner picks the frame in the app; the brief names the best idle frame from the long video.

## 7. Output

Files: `accounts/<a>/youtube/designs/YT_thumbs_{date}.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# Thumbnail brief — <date>
## Frames picked
## Layout
## Text (3 words at most)
## YouTube Studio step (owner)
```

## 8. Quality checks

Code: compliance_check.py

YT Manager review (work is rejected if any is false):
- Frames named, both people in view.
- compliance_check.py passes (no face change wording).
- Text 3 words or fewer.

Common mistakes this role avoids:
- A face from another episode or a stock photo.
- Mid-speech frames.
- Text that repeats the title.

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

- Never change, invent or swap a face.
- Never use AI to make a person.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
