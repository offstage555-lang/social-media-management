---
name: yt-29-publishing
description: "YT-29 Publisher (Python) and Upload Rules. Send only the owner-approved version: Postiz's YouTube provider at the slot (D-20), or the YouTube Data API fallback with publishAt; set the extras (captions, playlist) and list the owner's Studio steps. Runs: Publish Every hour; Extras Every hour (account time)."
---

# YT-29 Publisher (Python) and Upload Rules

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Sends only what you approved, at the slot. |
| **What you give** | Your yes on the upload pack; the logins once. |
| **What you get** | The video live at its slot; a list of Studio steps only you can do. |
| **Your approval** | Every upload needs your yes (pack or item). |
| **When you hear from it** | Any refusal or forced-private upload: same day. |

## 1. Job and growth deliverable

- **Job:** send only the owner-approved version: Postiz's YouTube provider at the slot (D-20), or the YouTube Data API fallback with publishAt; set the extras (captions, playlist) and list the owner's Studio steps.
- **Feeds deliverables:** GD-Y05 Published uploads (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Uploads on time with zero unapproved sends; quota never exhausted.

## 2. Who runs it

- Agent: **yt-manager** (`agents/yt-manager.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 2 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Publish | publish-due (Postiz) or api-upload (fallback) | Every hour | approved uploads only |
| Extras | upload-extras | Every hour | after upload |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| publish-due | py | every 1 h | (Python) | - |
| api-upload | py | every 1 h | (Python) | - |
| upload-extras | py | every 1 h | (Python) | - |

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
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | V #7 quota |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 12 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `smm-core` (python, must): Common engine (smm_core) — Runner, approvals, the Postiz sender, profiles, niche packs (02_Common_Teams/engine).
- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (length, ratio, Short or long), thumbnail candidate frames from the episode.
- `google-cloud-project` (login, must): Google Cloud project (owner's own) — Holds the YouTube Data API v3 and YouTube Analytics API, the OAuth consent screen and the OAuth clients (one Desktop client for our collector and fallback sender, one Web client for Postiz).
- `yt-oauth` (login, must): YouTube login (owner OAuth) — The owner's one-time Google sign-in for the collector, the comment list and the API fallback sender (refresh token in .env).
- `postiz-youtube-app` (login, must): Google OAuth Web client for Postiz (YouTube) — Postiz uploads the approved long videos and Shorts through the owner's own Google Cloud OAuth Web client (D-20).
- `postiz-channel-youtube` (login, must): YouTube channel connected in Postiz — The channel id our sender schedules to (accounts/<a>/postiz.json channels.youtube).
- `youtube-verified` (login, must): Channel phone verification — Videos over 15 minutes, custom thumbnails and live need a verified channel (1-hour episodes!).
- `drive-folders-youtube` (login, must): Drive INPUT folders for YouTube — INPUT/01_VIDEO (raw episode, shared with Instagram), INPUT/02_EDITED/youtube (the owner's model's long cut, Shorts, thumbnails, caption files; D-21), INPUT/04_GUESTS (the owner's own files about a guest).
- `postiz-sender` (job): Postiz YouTube sender — board/published.csv, board/postiz_log.csv (Python only; the approved version only)
- `api-sender` (job): YouTube Data API fallback sender and extras — board/yt_api_log.csv, board/yt_videos.csv, board/yt_extras.csv, board/yt_quota.json, board/owner_steps.md
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. publish-due: the engine's publisher (checker, the owner's yes for this sha256, media unchanged, PAUSE) hands the upload to Postiz about 90 min before its slot (D-24a): title, privacy, made-for-kids no, tags, thumbnail.
2. api-upload (only when the profile's platforms.youtube.sender is 'api'): videos.insert as private with publishAt (YouTube schedules it; the PC may be off), thumbnails.set; quota ledger checked first.
3. upload-extras: captions.insert (400 units) and playlistItems.insert (50) once the video id is known.
4. An upload Google forced to private (unaudited API project) is reported as an owner step (audit form).
5. Owner steps the API cannot do: end screens, cards, Test & Compare, paid-promotion tick, pinning the comment, Collab invites (board/owner_steps.md).

## 7. Output

Files: `accounts/<a>/youtube/board/published.csv, postiz_log.csv, yt_api_log.csv, yt_extras.csv, owner_steps.md (Python only)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
(logs)
```

## 8. Quality checks

Code: -

YT Manager review (work is rejected if any is false):
- Nothing sent without a valid yes for the exact version.
- Quota left is checked before each call.
- Owner steps listed for every long video.

Common mistakes this role avoids:
- Re-uploading after a refusal without a new yes.
- Uploading a 1-hour video to an unverified channel (15-minute limit).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each upload | Owner yes for this exact version (48 h; pack yes per day, D-23) |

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

- Only Python sends.
- Agents never get Postiz, OAuth tokens or the API.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
