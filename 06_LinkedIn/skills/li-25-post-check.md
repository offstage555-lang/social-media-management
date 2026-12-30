---
name: li-25-post-check
description: "LI-25 Post Check. After posting, check what the logs show: the post is live (URN, Postiz state PUBLISHED or ERROR), the right author's channel, the link card only where planned, guest tags done by hand where agreed. Runs: Daily update 20:50 (account time)."
---

# LI-25 Post Check

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks that each post went out right. |
| **What you give** | Nothing. |
| **What you get** | A line in the daily update. |
| **Your approval** | None. |
| **When you hear from it** | When one failed. |

## 1. Job and growth deliverable

- **Job:** after posting, check what the logs show: the post is live (URN, Postiz state PUBLISHED or ERROR), the right author's channel, the link card only where planned, guest tags done by hand where agreed.
- **Feeds deliverables:** GD-L09 Reviews and audits (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Posts with a problem found the same day.

## 2. Who runs it

- Agent: **li-auditor** (`agents/li-auditor.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Daily update | daily-update | 20:50 | 1 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| daily-update | ai | daily 20:50 | board/updates/{date}.md | - |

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
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | LF-02 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `postiz-sender` (job): Postiz LinkedIn sender (linkedin / linkedin-page) — board/published.csv, board/postiz_log.csv (Python only; the approved version only; the post's own author's channel)
- `api-sender` (job): LinkedIn REST API fallback sender — board/li_api_log.csv, board/published.csv (post URNs; only posts routed 'api')
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the senders' logs and Postiz's reconcile lines.
2. Lists every post in ERROR or held, and every agreed guest tag still to do by hand.
3. Writes the post-check lines for the daily update.

## 7. Output

Files: `accounts/<a>/linkedin/board/updates/{date}.md (## Post check)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Post check
- <post>: live | error | held
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- Every post of the day accounted for.

Common mistakes this role avoids:
- Calling a held post 'sent'.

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

- No resending.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
