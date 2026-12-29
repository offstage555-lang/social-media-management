---
name: fb-23-post-check
description: "FB-23 Post Check. After posting, check each post went live as approved: the live link, Facebook's copyright and originality result, a post held or refused at its slot, the wrong format. Runs: Daily update 20:45 (account time)."
---

# FB-23 Post Check

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks every post went live the way you approved it. |
| **What you give** | Nothing. |
| **What you get** | Post check lines in the daily update. |
| **Your approval** | None. |
| **When you hear from it** | A copyright or refused post at once. |

## 1. Job and growth deliverable

- **Job:** after posting, check each post went live as approved: the live link, Facebook's copyright and originality result, a post held or refused at its slot, the wrong format.
- **Feeds deliverables:** GD-F09 Reviews (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Problems found the same day (target 100%).

## 2. Who runs it

- Agent: **fb-auditor** (`agents/fb-auditor.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Daily update | daily-update | 20:45 | 1 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| daily-update | ai | daily 20:45 | board/updates/{date}.md | - |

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
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F3 originality |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 10 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `postiz-sender` (job): Postiz Facebook sender — board/published.csv, board/postiz_log.csv (Python only; the approved version only)
- `api-sender` (job): Graph API fallback sender — board/fb_api_log.csv, board/published.csv (object ids; only when the profile's sender is api)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads board/published.csv (the live link Postiz reported, or the Graph API object id), the report's Problems and data/FB_page_status.json.
2. A post refused at the slot, a copyright hold or an originality warning: a P1 line for the FB Manager (never resent automatically).
3. Lists what went live, what is late (sleep, PAUSE) and what waits.

## 7. Output

Files: `accounts/<a>/facebook/board/updates/{date}.md (post check lines)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
- post_<n>.md: live <link> | refused: <why> (P1)
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Every refused post named with its reason.

Common mistakes this role avoids:
- Calling a held post 'live'.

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

- No resending; no deleting.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
