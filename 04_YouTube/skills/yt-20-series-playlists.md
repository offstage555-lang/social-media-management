---
name: yt-20-series-playlists
description: "YT-20 Series and Playlists. Keep binge paths: playlists by topic and guest type, the podcast playlist, which playlist each upload joins, end-screen targets. Runs: Channel SEO First Monday 16:00; Weekly plan input Sunday (account time)."
---

# YT-20 Series and Playlists

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Keeps your playlists in order. |
| **What you give** | Playlist ids once (profile platforms.youtube.playlists). |
| **What you get** | Monthly. |
| **Your approval** | Yes for new playlists. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** keep binge paths: playlists by topic and guest type, the podcast playlist, which playlist each upload joins, end-screen targets.
- **Feeds deliverables:** GD-Y06 Channel and community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of views from playlists and suggested; session length.

## 2. Who runs it

- Agent: **yt-seo** (`agents/yt-seo.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Channel SEO | channel-seo | First Monday 16:00 | 1 a month |
| Weekly plan input | weekly-plan | Sunday | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| upload-extras | py | every 1 h | (Python) | - |
| weekly-plan | ai | Sun 10:30 + first run | plans/YT_plan_{date}.md | plan_check |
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
| `02_Common_Teams/knowledge/research/youtube/A1_algorithm.md` | F5, F13 podcasts and playlists |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 7 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `api-sender` (job): YouTube Data API fallback sender and extras — board/yt_api_log.csv, board/yt_videos.csv, board/yt_extras.csv, board/yt_quota.json, board/owner_steps.md
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Lists the playlists (name, purpose, the profile's playlist id when known).
2. Assigns each planned upload a playlist; proposes a new one only with 5+ videos.
3. Keeps one podcast playlist for full episodes (YouTube Music listing).

## 7. Output

Files: `accounts/<a>/youtube/plans/YT_channel_seo_{date}.md (## Playlists)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Playlists
| Name | Purpose | Id |
```

## 8. Quality checks

Code: -

YT Manager review (work is rejected if any is false):
- Every long upload has a playlist.
- No playlist with fewer than 3 videos is proposed.

Common mistakes this role avoids:
- Playlists per guest (too thin).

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

- No playlist changes without the owner's yes (Studio step or API extras).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
