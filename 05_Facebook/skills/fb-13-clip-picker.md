---
name: fb-13-clip-picker
description: "FB-13 Clip Picker. Pick the Facebook cuts from the shared clip list and the transcript of each episode: reels of 15-90 s (Reels API 3-90 s), at least one 60-90 s cut for the length test, and the full episode as one native video; the owner's model cuts, we name times only. Runs: Clip picks within the hour (account time)."
---

# FB-13 Clip Picker

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Chooses the moments of each episode that work on Facebook, plus the full episode. |
| **What you give** | Your recorded episode (INPUT/01_VIDEO). |
| **What you get** | A pick list your model cuts from. |
| **Your approval** | None (your model's cuts come back for the pack). |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** pick the Facebook cuts from the shared clip list and the transcript of each episode: reels of 15-90 s (Reels API 3-90 s), at least one 60-90 s cut for the length test, and the full episode as one native video; the owner's model cuts, we name times only.
- **Feeds deliverables:** GD-F04 Clip picks per episode (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Facebook views per pick against the median; the length test's views per post by length.

## 2. Who runs it

- Agent: **fb-clip-finder** (`agents/fb-clip-finder.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Clip picks | clips (a new transcript) | within the hour | 1 per episode |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| transcribe | py | every 1 h | (Python) | - |
| clips | ai | new transcript | clips/{episode}.md | script_check |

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
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | clip rules |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/C7_podcast_clips.md` | podcast clip examples |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F6 lengths |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | FB column |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, should): faster-whisper — Episode transcripts when the Instagram or YouTube team has not transcribed the episode already.
- `drive-folders-facebook` (login, must): Drive INPUT folders for Facebook — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/facebook (the owner's model's Facebook cuts, the full episode, covers and cards; D-21).
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads episodes/<episode>/transcript.txt and the shared clip lists (shared_clips_instagram.md, shared_clips_youtube.md).
2. Picks 3-8 moments: one idea each, the topic clear in the first 2 s, a payoff inside the clip; reels 15-90 s.
3. At least one 60-90 s cut (Reels over a minute are over half of watch time, F1 F6) and one 'full' row for the whole episode (FD-03).
4. Each pick: In/Out from the transcript, length, kind, hook (HK-ID), search phrase.
5. Never says 'we cut': the owner's model cuts the times into INPUT/02_EDITED/facebook (D-21).

## 7. Output

Files: `accounts/<a>/facebook/clips/{episode}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Picks
| # | From | In | Out | Length s | Kind | Hook | Search phrase |
| F | episode | 00:00:00 | end | full | video | ... | ... |
```

## 8. Quality checks

Code: script_check.py

FB Manager review (work is rejected if any is false):
- script_check.py passes (clips).
- Every time is in the transcript.
- One full row; at least one 60-90 s cut.

Common mistakes this role avoids:
- A pick that needs the previous minute to make sense.
- Third-party footage or another show's clip.
- Picking the same moment Instagram posts on the same day without a crosspost note.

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

- No cutting; no third-party clips (FC-12).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
