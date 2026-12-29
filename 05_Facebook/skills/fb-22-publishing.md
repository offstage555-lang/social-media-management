---
name: fb-22-publishing
description: "FB-22 Publisher (Python) and Posting Rules. Know and watch how approved posts go out: Postiz just in time (D-20, D-24a), the Graph API fallback only with the owner's yes (FD-07), the ramp's daily slots, the sleep guard (D-31), PAUSE; agents never send. Runs: Publish (Python) Hourly; Collab invite (Python) Hourly (account time)."
---

# FB-22 Publisher (Python) and Posting Rules

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Explains how your approved posts go out, and watches it. |
| **What you give** | Nothing. |
| **What you get** | Publishing lines in the daily update. |
| **Your approval** | Your pack yes is all it needs. |
| **When you hear from it** | A refused post the same day. |

## 1. Job and growth deliverable

- **Job:** know and watch how approved posts go out: Postiz just in time (D-20, D-24a), the Graph API fallback only with the owner's yes (FD-07), the ramp's daily slots, the sleep guard (D-31), PAUSE; agents never send.
- **Feeds deliverables:** GD-F05 Published posts (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Approved posts out at their slot (target 100%); zero posts without a yes; zero duplicates.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 2 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Publish (Python) | publish-due or api-publish | Hourly | the ramp's cap a day |
| Collab invite (Python) | collab-invite | Hourly | max 10 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| publish-due | py | every 1 h | (Python) | - |
| api-publish | py | every 1 h | (Python) | - |
| collab-invite | py | every 1 h | (Python) | - |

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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 12 |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #11 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `smm-core` (python, must): Common engine (smm_core) — Runner, approvals, the Postiz sender, profiles, niche packs (02_Common_Teams/engine).
- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (Reel 3-90 s and 9:16, story 60 s), cover and card frames from our own video.
- `meta-app-facebook` (login, must): Meta developer app (the same as Instagram, D-01) + Business Verification — One Meta app serves Instagram and the Facebook Page: Facebook Login for Business, the Page permissions, Advanced Access through App Review and Business Verification (weeks: start on day one).
- `postiz-channel-facebook` (login, must): Facebook Page connected in Postiz — The Page channel our sender schedules to (accounts/<a>/postiz.json channels.facebook). Page only: Postiz has no Groups.
- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `drive-folders-facebook` (login, must): Drive INPUT folders for Facebook — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/facebook (the owner's model's Facebook cuts, the full episode, covers and cards; D-21).
- `owner-said-ig-autoshare-off` (login, should): Instagram 'Share to Facebook' turned off — Facebook gets only its own native posts with Facebook captions (FD-02): the Instagram auto-share stays off.
- `postiz-sender` (job): Postiz Facebook sender — board/published.csv, board/postiz_log.csv (Python only; the approved version only)
- `api-sender` (job): Graph API fallback sender — board/fb_api_log.csv, board/published.csv (object ids; only when the profile's sender is api)
- `collab-sender` (job): Collab invites (guest permission only) — board/fb_collab_log.csv; board/fb_collab_permissions.csv (the owner's words only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads board/published.csv, postiz_log.csv, fb_api_log.csv and the report's Problems.
2. Postiz (default): a post is handed over about 90 minutes before its slot, only with a valid yes for that exact version and its media (D-24a); Postiz posts it (feed, photos, /videos, stories).
3. Graph API fallback (sender api): feed, photo, album and video scheduled with scheduled_publish_time (10 min to 30 days: /feed's strict limit; /videos allows 6 months, 30 days is used for all); reels and stories in the hour before the slot (no API scheduling).
4. The ramp: the publisher gives at most the day's cap of slots, 15 minutes after the window's even slots (IG :00, FB :15, YT :30).
5. PAUSE stops every sender; the sleep guard holds hand-offs while the PC may sleep (D-31).

## 7. Output

Files: `accounts/<a>/facebook/board/updates/{date}.md (publishing lines)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
- Posts out: <n> of <n>; waiting: <n>; refused: <n> (why)
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Every send in the logs has an owner yes.
- No version sent twice; one media file, one upload.

Common mistakes this role avoids:
- Sending by hand around the guards.
- Both senders on at once.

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

- Agents never get Postiz, tokens or the Graph API.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
