---
name: li-28-lead-tagging
description: "LI-28 Lead Tagging. Tag business leads from comments and the owner's hand-in of DMs into the account's private lead file (never in git), with the topic and the next step for the owner. Runs: Comments 11:35 and 19:35 (account time)."
---

# LI-28 Lead Tagging

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Tags people who may be buyers or guests. |
| **What you give** | Your DMs as CSV in the hand-in folder (optional). |
| **What you get** | A private lead list. |
| **Your approval** | None. |
| **When you hear from it** | When a hot lead comes in. |

## 1. Job and growth deliverable

- **Job:** tag business leads from comments and the owner's hand-in of DMs into the account's private lead file (never in git), with the topic and the next step for the owner.
- **Feeds deliverables:** GD-L06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Leads tagged within a day; leads the owner followed up.

## 2. Who runs it

- Agent: **li-community** (`agents/li-community.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comments | comments | 11:35 and 19:35 | 2 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| handin-import | py | every 1 h | (Python) | - |
| comments | ai | daily 11:35, 19:35 | community/LI_comment-drafts_{date}_{time}.md | community_check |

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
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 9 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `owner-said-li-handin-ready` (login, should): LinkedIn hand-in folder — What the API cannot give: the owner's analytics exports, comments on the host's posts, DMs to tag as leads, peer posts (CSV, tools/li_handin.py).
- `handin-import` (job): Owner hand-in import — data/LI_posts.csv, data/LI_page.csv, data/LI_competitors.csv, community/comments_new.csv (HOST comments), leads/LI_dm_handin.csv
- `community-collect` (job): Page comment collector — community/comments_new.csv, community/items_seen.csv (Python only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads community/ items and leads/LI_dm_handin.csv.
2. Tags role, company type, interest and the next step (the owner's own message; no DM by code).
3. Writes leads/LI_leads.csv rows (private).

## 7. Output

Files: `accounts/<a>/linkedin/leads/LI_leads.csv`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
time, source, role, company type, interest, next step
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- Every lead has a next step.

Common mistakes this role avoids:
- Copying a lead into any other file.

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

- No DMs by code (no API).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
