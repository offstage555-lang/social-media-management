---
name: fb-09-crosspost-plan
description: "FB-09 Crosspost Plan. Decide which Instagram reels, YouTube Shorts and long cuts of the same episode go to Facebook, with which Facebook-native caption and on which day; never the identical file twice on the Page. Runs: Clip picks a new transcript; Weekly plan Sunday 10:15 (account time)."
---

# FB-09 Crosspost Plan

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Chooses which of your Instagram and YouTube clips also go to Facebook. |
| **What you give** | Nothing. |
| **What you get** | Inside the clip picks and the plan. |
| **Your approval** | Part of the plan approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** decide which Instagram reels, YouTube Shorts and long cuts of the same episode go to Facebook, with which Facebook-native caption and on which day; never the identical file twice on the Page.
- **Feeds deliverables:** GD-F04 Clip picks per episode (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Facebook posts per episode from the shared clip list; zero duplicate uploads; views per crossposted clip against Facebook-only clips.

## 2. Who runs it

- Agent: **fb-clip-finder** (`agents/fb-clip-finder.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Clip picks | clips | a new transcript | 1 per episode |
| Weekly plan | weekly-plan | Sunday 10:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| clips | ai | new transcript | clips/{episode}.md | script_check |
| weekly-plan | ai | Sun 10:15 + first run | plans/FB_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 8 crossposting |
| `02_Common_Teams/knowledge/research/facebook/R2_fb_deeper.md` | N4, N5 reposts |
| `02_Common_Teams/knowledge/research/cross_platform/R2_repurpose_production.md` | repurposing |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `owner-said-ig-autoshare-off` (login, should): Instagram 'Share to Facebook' turned off — Facebook gets only its own native posts with Facebook captions (FD-02): the Instagram auto-share stays off.
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads episodes/<episode>/shared_clips_instagram.md and shared_clips_youtube.md (copied by tools/transcribe.py) and our own board/published.csv.
2. Picks the clips that fit Facebook (topic-first, explanatory, older professional audience), with a different day from Instagram's for the same moment.
3. Native upload through Postiz with a Facebook caption; Instagram's 'Share to Facebook' stays off (FD-02).
4. A repost of a winner only as a re-cut with a new opening and a new caption, never the same file (FP-14).

## 7. Output

Files: `accounts/<a>/facebook/clips/{episode}.md (## Crosspost)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Crosspost
- Pick 1 is Instagram's Tuesday reel: Facebook Thursday, own caption
```

## 8. Quality checks

Code: script_check.py

FB Manager review (work is rejected if any is false):
- Every crosspost has its own Facebook day and caption plan.
- No file named that already went out on the Page.

Common mistakes this role avoids:
- Pasting the Instagram caption.
- The same clip on Instagram and Facebook on the same day.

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

- No cutting (D-21); no identical re-upload.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
