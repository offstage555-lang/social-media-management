---
name: li-13-clip-picker
description: "LI-13 Clip Picker. Pick the LinkedIn cuts from the shared clip list and the transcript: 45-120 s, 4:5, cut for usefulness, a 5-6 s setup allowed, burned-in captions; and 20-word quotes for cards; the owner's model cuts them. Runs: Clips on event (account time)."
---

# LI-13 Clip Picker

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Picks the moments of each episode that work as LinkedIn clips. |
| **What you give** | Nothing; your model cuts them in 4:5. |
| **What you get** | A pick list per episode. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** pick the LinkedIn cuts from the shared clip list and the transcript: 45-120 s, 4:5, cut for usefulness, a 5-6 s setup allowed, burned-in captions; and 20-word quotes for cards; the owner's model cuts them.
- **Feeds deliverables:** GD-L04 Clip picks per episode (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Clips that reach the median saves and sends; zero picks outside 45-120 s.

## 2. Who runs it

- Agent: **li-clip-finder** (`agents/li-clip-finder.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Clips | clips (a new transcript) | on event | 1 per episode |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| transcribe | py | every 1 h | (Python) | - |
| clips | ai | new transcript | clips/{episode}.md | script_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a clock hour, 40 a day (D-07, D-36, smm.cue tick). The times are the earliest start: the hourly tick fires at about :02, so a :05 or :35 job runs at the next hour's tick (about (HH+1):02). LinkedIn posts sit on the :45 lane, one slot per author a day (LD-02).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, platforms.linkedin: lead profile, Page, senders, cadence, host approval, newsletter; episode link) | Yes |
| Rules | 06_LinkedIn/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/linkedin/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | CL-59 LinkedIn clips |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/R3_D_clips_longform.md` | 7.3 |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F14 video |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, should): faster-whisper — Episode transcripts when the Instagram or YouTube team has not transcribed the episode already.
- `drive-folders-linkedin` (login, must): Drive INPUT folders for LinkedIn — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/linkedin (the owner's model's 4:5 LinkedIn cuts, covers and quote cards; D-21).
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| The 4:5 cuts | Drive INPUT/02_EDITED/linkedin | After each episode |

## 6. Steps

1. Reads the transcript and the other teams' clip lists of the episode.
2. Picks 2-4 clips (In, Out, the hook, the topic) and 2-3 exact quotes of 20 words or fewer.
3. Writes clips/<episode>.md (## Picks table) and runs script_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/clips/{episode}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Picks
| # | From | In | Out | Length s | Kind | Hook | Topic |
```

## 8. Quality checks

Code: script_check.py

LI Manager review (work is rejected if any is false):
- script_check.py passes.
- Every pick has times from the transcript.

Common mistakes this role avoids:
- A 30 s clip with no point.
- A 9:16 note for LinkedIn.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the LI Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | LI Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy notice, token leak, a crisis comment) | LI Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the LI Manager or the owner clears it (`smm.runner clear --platform linkedin`).
- A platform limit (no API scheduling, a 429 rate limit, a product not approved yet, a member post that cannot be read back) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (LI-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- The team never cuts (D-21).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
