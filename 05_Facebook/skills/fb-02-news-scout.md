---
name: fb-02-news-scout
description: "FB-02 News and Platform Watch. Watch Meta's own changes (Graph API changelog, Page and Reels rules, link limits, Insights metrics, Messenger policy) and the niche's news, so rules, checkers and plans stay correct. Runs: Platform check Monday 11:15 (account time)."
---

# FB-02 News and Platform Watch

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Watches Meta's own changes and the niche's news. |
| **What you give** | Nothing. |
| **What you get** | A line in the brief when something changes for us. |
| **Your approval** | A rule change needs your yes. |
| **When you hear from it** | Same day if a change breaks posting or replies. |

## 1. Job and growth deliverable

- **Job:** watch Meta's own changes (Graph API changelog, Page and Reels rules, link limits, Insights metrics, Messenger policy) and the niche's news, so rules, checkers and plans stay correct.
- **Feeds deliverables:** GD-F01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Platform changes caught within one week of Meta's announcement (target 100%); zero sends broken by an API change we missed.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 6 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Platform check | platform-check | Monday 11:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| platform-check | ai | Mon 11:15 | board/platform_watch.md | - |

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
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | verified facts (V #8-#11, #28) |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | sections 11-12 |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | section 4 API facts |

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

1. Reads the Graph API changelog and version notes, the Reels Publishing and Page Stories docs, the Insights metric list, the Messenger policy, Meta's newsroom and Business Help 'what's new' (public pages).
2. Lists each change with its date and official URL and what it changes for us: a rule (FC/FP), a checker limit, a PLATFORM_FACTS line (FF), an owner step.
3. Flags a change that touches a hard limit in rules/PLATFORM_FACTS.md (scheduling window, Reels length and daily cap, link allowance, deprecated metrics) as 'proposal for PLATFORM_FACTS'.
4. Adds two lines per niche news item worth a post (source URL).

## 7. Output

Files: `accounts/<a>/facebook/board/platform_watch.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Meta changes
| Date | Change | Source | What it changes for us |
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Each change has a date and an official URL.
- A limit change is marked as a proposal, never applied.
- Nothing older than 30 days is listed as new.

Common mistakes this role avoids:
- Treating a creator rumour as a platform fact (V: verified vs claims).
- Missing a metric deprecation (the collector then writes empty columns).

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

- No editing rules or code: proposals only.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
