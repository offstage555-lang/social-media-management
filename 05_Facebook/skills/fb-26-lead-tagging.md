---
name: fb-26-lead-tagging
description: "FB-26 Lead Tagging. Tag business leads from comments and Messenger into the account's private lead file (never in git), with who they are and what they asked, for the owner's follow-up. Runs: Comments and Messenger with each run (account time)."
---

# FB-26 Lead Tagging

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Spots business enquiries in your comments and messages. |
| **What you give** | Nothing. |
| **What you get** | Leads in the report. |
| **Your approval** | None. |
| **When you hear from it** | Same day for a score-3 lead. |

## 1. Job and growth deliverable

- **Job:** tag business leads from comments and Messenger into the account's private lead file (never in git), with who they are and what they asked, for the owner's follow-up.
- **Feeds deliverables:** GD-F06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Leads tagged within a day; leads the owner followed up.

## 2. Who runs it

- Agent: **fb-community** (`agents/fb-community.md`), model **haiku**.
- Appointed by: the FB Manager, through the queue, priority 4 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comments and Messenger | comments, messenger | with each run | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| comments | ai | daily 11:15, 19:15 | community/FB_comment-drafts_{date}_{time}.md | community_check |
| messenger | ai | daily 11:15, 15:15, 19:15 | community/FB_dm-drafts_{date}_{time}.md | community_check |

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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 1 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `community-collect` (job): Comment and Messenger collector — community/comments_new.csv, dms_new.csv, items_seen.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Applies the profile's 'what counts as a lead' rules.
2. Writes leads/FB_leads_<date>.md: the item id, what they asked, score 1-3, the reply draft id; no phone or email copied.
3. Leads reach the owner through CUE's report; the profile's leads_to says where else.

## 7. Output

Files: `accounts/<a>/facebook/leads/FB_leads_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
| Item | Asked | Score | Draft |
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Every lead has a reason and a score.
- No contact data copied.

Common mistakes this role avoids:
- Tagging every praise as a lead.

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

- No contact data in any tracked file; never in git.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
