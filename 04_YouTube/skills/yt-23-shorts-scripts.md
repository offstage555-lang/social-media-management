---
name: yt-23-shorts-scripts
description: "YT-23 Shorts Script Writer. Write a Short script for each chosen moment: a 3-12 word hook in 0-3 s, 15-60 s by reading speed, on-screen text, the source moment's in/out, and a loop line or one ask. Runs: Shorts scripts Tuesday 10:30 (account time)."
---

# YT-23 Shorts Script Writer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the Shorts from your episode. |
| **What you give** | Nothing. |
| **What you get** | Shorts scripts on Tuesday. |
| **Your approval** | Part of the upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write a Short script for each chosen moment: a 3-12 word hook in 0-3 s, 15-60 s by reading speed, on-screen text, the source moment's in/out, and a loop line or one ask.
- **Feeds deliverables:** GD-Y03 Daily upload pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Shorts viewed-rate 70%+, average % viewed 80%+.

## 2. Who runs it

- Agent: **yt-writer** (`agents/yt-writer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Shorts scripts | scripts (plan approved) | Tuesday 10:30 | Shorts in the plan |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:30 + first run | scripts/YT_short_{date}_*.md / scripts/YT_community_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/research/youtube/R2_yt_shorts_editing.md` | Shorts |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | hooks |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | clip rules |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `transcribe` (job): Episode transcripts — episodes/<video>/transcript.txt
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the moment list, the plan and the Shorts analysis (For YT-23).
2. Hook: names the payoff, 3-12 words, no greeting.
3. Script lines in speaker order; length by 2.5 words a second.
4. On-screen text, at most 7 words a line.
5. Source moment 'in: MM:SS out: MM:SS' for the owner's model; end on 'Loop:' or 'Ask:'.

## 7. Output

Files: `accounts/<a>/youtube/scripts/YT_short_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# Short — <slug> — <date>
## Hook
## Script
## On-screen text
## Source moment
## End
```

## 8. Quality checks

Code: script_check.py

YT Manager review (work is rejected if any is false):
- script_check.py passes.
- The hook's promise is paid in the clip.

Common mistakes this role avoids:
- Context-heavy moments.
- Ending with a loop and an ask together.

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

- No changing what the guest said.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
