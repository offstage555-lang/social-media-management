---
name: fb-21-media-format-check
description: "FB-21 Media Format Check. Check every post's media against Facebook's specs before the owner sees it: Reels 3-90 s and 9:16, stories 60 s, cards 4:5, full videos wide or 4:5, burned-in captions, the AI label flag. Runs: Pack review Daily 16:15 (account time)."
---

# FB-21 Media Format Check

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks every clip and image fits Facebook's limits. |
| **What you give** | Nothing. |
| **What you get** | Only cleaner packs. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** check every post's media against Facebook's specs before the owner sees it: Reels 3-90 s and 9:16, stories 60 s, cards 4:5, full videos wide or 4:5, burned-in captions, the AI label flag.
- **Feeds deliverables:** GD-F09 Reviews (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Posts refused at publish for a media reason (target 0).

## 2. Who runs it

- Agent: **fb-auditor** (`agents/fb-auditor.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Pack review | pack | Daily 16:15 | every post |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 12 limits |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | CL-44 captions |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #11 Reels specs, #28 AI labels |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (Reel 3-90 s and 9:16, story 60 s), cover and card frames from our own video.
- `skill-ffmpeg-format` (claude-skill, nice): cm-ffmpeg-format skill (ours) — Our own rules for ffmpeg-skill: reformat a finished clip for another platform, never cut (D-21).
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the media facts the publisher's media_spec gives (fb.media_spec: duration, ratio, fps, size) and the post's Kind.
2. A reel over 90 s becomes Kind video; a horizontal clip is never a reel (FF-03).
3. Checks the owner's model burned in captions (one line, about 5 words, below the face; CL-44) on a frame.
4. AI-made or AI-changed realistic media: 'AI media: yes' (Meta's label, made_with_ai) (FC-05).

## 7. Output

Files: `accounts/<a>/facebook/checks/FB_pack_{date}.md (media lines)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
post_<n>.md: media OK (reel 38 s 9:16) | FAIL (FF-03 95 s: Kind video)
```

## 8. Quality checks

Code: pack_check.py; the publisher's media_spec

FB Manager review (work is rejected if any is false):
- Every post's Kind fits its media.
- AI media marked.

Common mistakes this role avoids:
- Letting a 2-minute vertical clip go as a reel through the API.
- Missing the AI label.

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

- No re-encoding or cutting by the team (CUE may reformat with cm-ffmpeg-format, never cut).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
