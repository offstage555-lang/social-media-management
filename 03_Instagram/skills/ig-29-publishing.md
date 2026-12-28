---
name: ig-29-publishing
description: "IG-29 Publisher (Python). Schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log. Runs: Publish Every hour (account time)."
---

# IG-29 Publisher (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Aapke approve kiye post ki video Drive (INPUT/02_EDITED) se uthata hai, Postiz mein upload karke slot par schedule karta hai; Postiz us time par khud post karta hai. Log rakhta hai. Ye Python hai, AI nahi (D-20). |
| **Aapko kya dena hai** | Setup par ek baar: Postiz mein Instagram connect, Postiz API key apne terminal mein (setup_tools), aur posting times (postiz.json slots ya Postiz time table, account time). Har post par: sirf aapki haan. |
| **Aapko kya milega** | Approve karne ke baad post Postiz mein schedule hota hai aur Postiz slot par post karta hai; live hua ya fail, CUE ki report mein dikhta hai. |
| **Aapki approval** | **Har post par sirf aapki haan** (exact version). Uske baad schedule aur post system khud karega, aapko publish nahi dabana (D-14). |
| **Aapko kab batayega** | Publish fail ho: same hour. Approval 48 ghante purani: expire. |

## 1. Job and growth deliverable

- **Job:** schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log.
- **Feeds deliverables:** GD-05 Published posts and log (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** 100% of published posts match the approved version; 0 posts without approval.

## 2. Who runs it

- Lean team agent: **publisher (Python); ig-manager starts it**, model **none (0 tokens)**.
- Appointed by: IG Manager, through the queue, priority 2 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Publish | Owner approval recorded (job publish-due, hourly) | Every hour | per post |

- Skip rule: No approved post due = nothing runs.
- Limits: Live publish limit checked before each post; board/PAUSE stops everything.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Approved post + approval ledger | accounts/<a>/instagram/board/approvals.csv | Yes |
| Edited reel and cover | INPUT/02_EDITED (config.json edited_inbox, D-16) | Yes |
| Slot | post's 'Publish at:' line, else the next free slot inside the posting window (accounts/<a>/postiz.json window/per_day or slots; default 10:00-23:00 account time, 16 a day, D-24); a slot missed while the PC was off moves to the next free one | Yes |
| Postiz API URL + key, Instagram channel id | accounts/<a>/.env (POSTIZ_API_URL, POSTIZ_API_KEY) and accounts/<a>/postiz.json | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `03_Instagram/rules/PLATFORM_FACTS.md` | Verified platform facts (F-xx) |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `python` (system, must): Python 3.10+ — Runs the runner, collectors, checkers and every Python job.
- `smm-core` (python, must): smm package (this repo) — The team's own code: runner, approvals, publisher, checkers.
- `ffmpeg` (system, must): FFmpeg and ffprobe — Frames from our reels, cover frames, video specs (ratio, size, length) and loudness.
- `pyloudnorm` (python, should): pyloudnorm — Integrated loudness (LUFS) of our reels: audit audio clarity and the publish spec warning (about -14 LUFS).
- `ffmpeg-skill-cli` (system, nice): ffmpeg-skill CLI (formatting only) — Reformats a finished clip for another platform (9:16 / 1:1 / 16:9 following the face, size, platform loudness) through our skill cm-ffmpeg-format. Never cuts (D-21).
- `skill-ffmpeg-format` (claude-skill, nice): cm-ffmpeg-format skill (ours) — Our own rules for ffmpeg-skill: reformat a finished clip for another platform, never cut (D-21).
- `docker` (system, must): Docker (Docker Desktop on Mac, Docker Engine on Linux) — Runs the self-hosted Postiz scheduler stack (Postiz, Postgres, Redis, Temporal) on this machine (D-20).
- `postiz-stack` (system, must): Postiz (self-hosted scheduler) — Every scheduled post on every platform goes through Postiz (D-20): it holds the queue and posts at the slot.
- `google-drive` (system, must): Google Drive for Desktop — Syncs the Drive INPUT folders to the Mac (video, edited media, photos).
- `rclone` (system, must): rclone (Drive on a Linux server) — Copies the Drive INPUT folders (01_VIDEO, 02_EDITED, 03_PHOTO) to a Linux server, where Drive for Desktop does not run.
- `drive-folders` (login, must): Drive INPUT folders — Tells the system where INPUT/01_VIDEO, 02_EDITED and 03_PHOTO are on this machine (D-16, D-21: finished clips from the owner's own model land in 02_EDITED; Postiz gets the file uploaded, no public link needed).
- `drive-api` (login, must): Google Drive API (cloud media) — In the Claude Code cloud (no Drive for Desktop): reads INPUT/01_VIDEO, 02_EDITED/<platform>, 03_PHOTO through the Drive API or rclone (tools/drive_fetch.py, D-22).
- `postiz-api` (login, must): Postiz admin account and API key — tools/postiz_publish.py talks to Postiz with this key (upload media, schedule posts, read their state). Agents never get it.
- `postiz-public-url` (login, must): Postiz public HTTPS address — Instagram (Meta) downloads the video from Postiz's uploads and the platforms send OAuth callbacks: both need a public https:// address, not localhost.
- `postiz-meta-app` (login, must): Meta developer app for Postiz (Instagram) — Postiz posts to Instagram through your own Meta app (Instagram linked to a Facebook Page).
- `postiz-channel-instagram` (login, must): Instagram channel in Postiz — The Instagram account connected inside Postiz; its channel id goes into accounts/<a>/postiz.json.
- `postiz-youtube-app` (login, nice): Google Cloud OAuth app for Postiz (YouTube) — Postiz uploads YouTube videos and Shorts through your own Google Cloud OAuth client (YouTube team, not built yet).
- `postiz-facebook-app` (login, nice): Meta app for Postiz (Facebook Pages) — Postiz posts to Facebook Pages with the same Meta app (Facebook team, not built yet).
- `postiz-linkedin-app` (login, nice): LinkedIn developer app for Postiz — Postiz posts to LinkedIn profiles and Pages through your own LinkedIn app (LinkedIn team, not built yet).
- `spec-check` (job): Publish spec check — refusal or warnings in publish-due's note (ratio, size, duration, loudness, cover)
- `drive-fetch` (job): Drive media fetch (cloud) — accounts/<a>/cache/drive/<inbox>/ and config.json inbox paths
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Approval of each post | Chat with CUE (smm.approve; Telegram bot later) | Every day (his yes per post or per day's pack) |
| Postiz API key (hidden input) and Instagram connected in Postiz | smm.setup_tools (set_secret.py) | Setup |

## 6. Steps

1. Check the post passed the checker and the post pack check, and that the owner approved this exact file version (sha256).
2. Check file specs: ratio, length (reel 180 s or less), size, cover attached.
3. Check caption, hashtags, alt text, tags and location match the approved file exactly.
4. Check board/PAUSE does not exist and the live publish limit has room.
5. Every scheduled post goes through Postiz via tools/postiz_publish.py (D-20): upload the approved media file from the edited inbox and schedule the approved version at its slot; Postiz posts it. The owner does not press publish (D-14).
6. Next ticks: reconcile with Postiz (published link or platform error into board/published.csv; an error goes to Dikkat, never resent automatically) and start IG-09's snapshots.

## 7. Output

Files: `accounts/<a>/instagram/board/published.csv, accounts/<a>/instagram/board/postiz_log.csv (Python only: tools/postiz_publish.py)`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
date, time_ist, format, slug, live_link, approval_sha256, status
```

## 8. Quality checks

Code: smm.publisher.prepare: checker pass (niche) + valid owner yes for this sha256 + media unchanged + not sent + spec check + slot not passed; tools/postiz_publish.py re-runs it, checks board/postiz_log.csv (never twice), uploads the file and schedules; reconcile reads Postiz's state (published/error)

IG Manager review (work is rejected if any is false):
- Every approved item is scheduled, verified in preview, published and logged.
- Approval record matches file versions exactly.
- post pack check PASS present; labels and collab set; alt text and location set.
- Publishing limit checked; time from IG-28.
- After publish: post ID and link logged; IG-09 1-hour snapshot created.

Common mistakes this role avoids:
- Scheduling a version that differs from the approved one (C1).
- Missing labels (paid partnership, AI disclosure) or collab invites.
- Hitting the publishing limit or retrying failures in a loop.
- Publishing without checking that the bio link points to the named episode (no links in captions, RR-75).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each post | Owner yes for the exact file version; then the system schedules and posts (D-14) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Publish failed | IG Manager -> CUE | Same hour |
| Approval older than 48 h | Expired, re-asked | 48 h |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- No AI; failures reviewed in upskill.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No posting outside the approved slot without approval.
- No 'small fixes' to approved text.
- No deleting or archiving posts.
- Schedule any other way than tools/postiz_publish.py: no Postiz MCP, CLI or app posting by an agent, no other scheduler (D-20).
- Not its job: Edit captions or files, choose times, reply to comments, or delete posts.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-09 | Start snapshots |

## 15. Sources

src/smm/publisher.py, approval.py; tools/postiz_publish.py (Postiz public API, docs.postiz.com/public-api); PLATFORM_FACTS F12; D-20.
