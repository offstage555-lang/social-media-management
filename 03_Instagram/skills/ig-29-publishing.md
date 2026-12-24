---
name: ig-29-publishing
description: IG-29 Publisher (Python). Schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log. Runs: Publish Every hour (IST).
---

# IG-29 Publisher (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Aapke approve kiye post ko Buffer mein schedule karta hai, aur Buffer calendar ke time par khud post kar deta hai. Log rakhta hai. Ye Python hai, AI nahi. |
| **Aapko kya dena hai** | Setup par ek baar: Buffer API key apne terminal mein, aur Buffer ki queue ke time calendar ke time (IST) par set. Har post par: sirf aapki haan. |
| **Aapko kya milega** | Approve karne ke baad post Buffer queue mein jaata hai aur Buffer slot par post karta hai. CUE ki report mein dikhta hai. |
| **Aapki approval** | **Har post par sirf aapki haan** (exact version). Uske baad schedule aur post system khud karega, aapko publish nahi dabana (D-14). |
| **Aapko kab batayega** | Publish fail ho: same hour. Approval 48 ghante purani: expire. |

## 1. Job and growth deliverable

- **Job:** schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log.
- **Feeds deliverables:** GD-05 Published posts and log (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** 100% of published posts match the approved version; 0 posts without approval.

## 2. Who runs it

- Lean team agent: **publisher (Python); ig-manager starts it**, model **none (0 tokens)**.
- Appointed by: IG Manager, through the queue, priority 2 (see `agents/ig-manager.md` section 2).

## 3. When and how often (IST)

| Run | Trigger | Time (IST) | Max |
| --- | --- | --- | --- |
| Publish | Owner approval recorded (job publish-due, hourly) | Every hour | per post |

- Skip rule: No approved post due = nothing runs.
- Limits: Live publish limit checked before each post; board/PAUSE stops everything.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Approved post + approval ledger | accounts/<a>/instagram/board/approvals.csv | Yes |
| Edited reel and cover | INPUT/02_EDITED (config.json edited_inbox, D-16) | Yes |
| Public media URL | config.json media_url_template or media_urls | Yes |
| Buffer key | accounts/<a>/.env | Yes |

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
- `google-drive` (system, must): Google Drive for Desktop — Syncs the Drive INPUT folders to the Mac (video, edited media, photos).
- `drive-folders` (login, must): Drive INPUT folders — Tells the system where INPUT/01_VIDEO, 02_EDITED and 03_PHOTO are on the Mac, and how Buffer gets a public media link (D-16).
- `buffer` (api, must): Buffer API — Puts owner-approved posts in the Buffer queue (D-14); Buffer posts at the slot.
- `spec-check` (job): Publish spec check — refusal or warnings in publish-due's note (ratio, size, duration, loudness, cover)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Approval of each post | Chat with CUE (smm.approve; Telegram bot later) | Thursday onwards |
| Buffer key (hidden input) | set_secret.py | Setup |

## 6. Steps

1. Check the post passed the checker and the post pack check, and that the owner approved this exact file version (sha256).
2. Check file specs: ratio, length (reel 180 s or less), size, cover attached.
3. Check caption, hashtags, alt text, tags and location match the approved file exactly.
4. Check board/PAUSE does not exist and the live publish limit has room.
5. Add the approved version to the Buffer queue (default, D-14); Buffer posts it at the calendar slot. The owner does not press publish.
6. Record the live link and time in the publish log and start IG-09's snapshots.

## 7. Output

Files: `accounts/<a>/instagram/logs/IG_publish-log.csv`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
date, time_ist, format, slug, live_link, approval_sha256, status
```

## 8. Quality checks

Code: smm.publisher.prepare: checker pass (niche) + valid owner yes for this sha256 + media unchanged + not sent + public media URL; tools/buffer_publish.py checks the same ledger and buffer_log.csv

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
- Publishing without checking the link in bio / story link works.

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
- Not its job: Edit captions or files, choose times, reply to comments, or delete posts.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-09 | Start snapshots |

## 15. Sources

src/smm/publisher.py, approval.py; tools/buffer_publish.py; PLATFORM_FACTS F12.
