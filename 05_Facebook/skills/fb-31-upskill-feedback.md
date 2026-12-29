---
name: fb-31-upskill-feedback
description: "FB-31 Weekly Upskill and Feedback Loop. Once a week, turn the analysts' findings and the reviews' rejections into proposals: caption rules, checker limits, skill changes, the ramp (the owner approves; a person applies). Runs: Upskill Monday 15:15 (account time)."
---

# FB-31 Weekly Upskill and Feedback Loop

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Turns the week's numbers into better rules for the team. |
| **What you give** | Nothing. |
| **What you get** | Up to 3 proposals a week through CUE. |
| **Your approval** | Your yes for each. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** once a week, turn the analysts' findings and the reviews' rejections into proposals: caption rules, checker limits, skill changes, the ramp (the owner approves; a person applies).
- **Feeds deliverables:** GD-F07 Weekly Facebook report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Proposals accepted; repeated mistakes that became a checker rule.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 6 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Upskill | upskill | Monday 15:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| upskill | ai | Mon 15:15 | board/upskill/{date}.md | - |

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
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules |
| `02_Common_Teams/knowledge/retention/STRATEGIST_PLAYBOOK.md` | strategist |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads '## Feedback into captions' and '## For FB-xx' of the week, the lessons files and board/errors.csv.
2. Proposes at most 3 changes, each with the evidence file and the exact text change.
3. Never edits a skill, a rule or a checker itself.

## 7. Output

Files: `accounts/<a>/facebook/board/upskill/{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Proposal 1
Evidence: <file>
Change: <skill/rule>: <old> -> <new>
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Every proposal cites the analysis file.
- At most 3 a week.

Common mistakes this role avoids:
- Proposing changes without evidence.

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

- No change without the owner's yes.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
