---
name: yt-07-channel-audit
description: "YT-07 Channel Auditor and Reviewer. Audit the channel at the start and every 90 days, and review every plan, script and interview script before the owner sees it. Runs: First audit Day one; Plan review Sunday 12:30; Draft review Tuesday 12:30; Interview review Hourly check; 90-day audit - (account time)."
---

# YT-07 Channel Auditor and Reviewer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks every plan and script before you see it, and audits the channel. |
| **What you give** | Nothing. |
| **What you get** | Only a cleaner pack. |
| **Your approval** | None. |
| **When you hear from it** | A second FAIL goes to you through CUE. |

## 1. Job and growth deliverable

- **Job:** audit the channel at the start and every 90 days, and review every plan, script and interview script before the owner sees it.
- **Feeds deliverables:** GD-Y02 Weekly plan and calendar, GD-Y04 Guest interview pack, GD-Y09 Reviews (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of reviewed items that later passed the owner without changes; drafts caught before the owner.

## 2. Who runs it

- Agent: **yt-auditor** (`agents/yt-auditor.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| First audit | first_run | Day one | 1 |
| Plan review | After the weekly plan | Sunday 12:30 | 1 a week |
| Draft review | After scripts | Tuesday 12:30 | 1 a week |
| Interview review | After an interview script | Hourly check | 1 per script |
| 90-day audit | every 90 days | - | 1 |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| first-audit | ai | first run | audits/YT_audit_{date}.md | - |
| audit-90 | ai | every 90 days | audits/YT_audit90_{date}.md | - |
| interview-review | ai | every 1 h | checks/YT_interview_review_{date}_*.md | verdict_check |
| plan-review | ai | Sun 12:30 + first run | checks/YT_plan_review_{date}.md | verdict_check |
| draft-review | ai | Tue 12:30 + first run | checks/YT_draft_review_{date}_*.md | verdict_check |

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
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | the digest |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | diagnosis checklist |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad examples |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/C8_longform.md` | long-form examples |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. First audit: channel name, handle, About, banner text, playlists, the last 20 uploads' titles/thumbnails/retention (when the owner's login is there), against PLAYBOOK.
2. Review: reads the skill that made the work (its section 8) and the knowledge files it names; runs the checker; writes 'Verdict: PASS|FAIL' with PREDICTED GOOD/BAD lines and rule IDs.
3. Interview review: checks the cold open (first 30 s), a retention beat every 3-5 minutes, 25-40 questions with follow-ups, story prompts, tension and payoff, CTA after 1:00, chapters plan, sources (LinkedIn as an identifier only).
4. A FAIL lists each fix as 'Fix: <what> (<rule ID>)'; one rewrite, then the YT Manager escalates.

## 7. Output

Files: `accounts/<a>/youtube/audits/YT_audit_{date}.md; accounts/<a>/youtube/checks/YT_plan_review_{date}.md; accounts/<a>/youtube/checks/YT_draft_review_{date}_<n>.md; accounts/<a>/youtube/checks/YT_interview_review_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# <review> — <date>
Verdict: PASS|FAIL
PREDICTED GOOD: <line> (<rule ID>)
- Fix: <what> (<rule ID>)
```

## 8. Quality checks

Code: verdict_check.py

YT Manager review (work is rejected if any is false):
- One verdict line; every FAIL has a Fix with a rule ID.
- The review quotes the checker result.
- No new content written by the reviewer.

Common mistakes this role avoids:
- Passing a script with a slow cold open.
- Reviewing without the skill's checks.
- Rewriting the work instead of sending it back.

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

- No rewriting others' work.
- No approving for the owner.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
