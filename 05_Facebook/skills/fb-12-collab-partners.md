---
name: fb-12-collab-partners
description: "FB-12 Collab Partners. List the guests' and partners' Pages worth a Collab post and get each guest's permission recorded through CUE before any invite (D-10); the invite itself is Python's, after the post is live. Runs: Packaging Daily 14:15; Collab invite (Python) Hourly (account time)."
---

# FB-12 Collab Partners

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Lines up Collab posts with your guests' Pages, only when they agreed. |
| **What you give** | Your answer when CUE asks whether a guest agreed (and their Page id). |
| **What you get** | The question through CUE; the invite after the post is live. |
| **Your approval** | Your yes per guest (FQ-...). |
| **When you hear from it** | When a guest's permission is needed. |

## 1. Job and growth deliverable

- **Job:** list the guests' and partners' Pages worth a Collab post and get each guest's permission recorded through CUE before any invite (D-10); the invite itself is Python's, after the post is live.
- **Feeds deliverables:** GD-F05 Published posts (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Collab invites accepted; combined views of Collab posts against the median; zero invites without permission.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:15 | each guest post |
| Collab invite (Python) | collab-invite | Hourly | max 10 a day (FF-11) |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| collab-invite | py | every 1 h | (Python) | - |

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
| `02_Common_Teams/knowledge/research/facebook/R2_fb_deeper.md` | N15 Collab posts |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #11 Reels API collaborators |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 6 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `collab-sender` (job): Collab invites (guest permission only) — board/fb_collab_log.csv; board/fb_collab_permissions.csv (the owner's words only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the episode's guest, their Page id (the owner's or the guest's own words; never guessed), and board/fb_collab_permissions.csv (written by Python from the owner's answer).
2. No permission recorded: the post has 'Collab invite: no' and fb_jobs asks the owner (FQ-...: did the guest agree?).
3. Permission granted: the reel or video gets 'Collab invite: yes', 'Guest consent: yes', 'Collab page: <id>'; tools/fb_collab.py sends the invite after the post is live.
4. Lists Collab partners (guests, partner Pages) for the month with why.

## 7. Output

Files: `accounts/<a>/facebook/plans/FB_collabs_{date}.md (list) and the post headers`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Collab partners
| Guest | Page id | Permission | Post |
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- No 'Collab invite: yes' without a recorded permission.
- Page ids from the owner, never searched or guessed.

Common mistakes this role avoids:
- Inviting a Page because the guest seemed happy.
- Tagging a personal profile (only Pages can be collaborators or @mentioned via the API).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Guest permission | The owner's own words through smm.cue done FQ-<id> yes/no (recorded in board/fb_collab_permissions.csv) |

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

- No invite by an agent; no Page id guessed.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
