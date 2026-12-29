---
name: fb-25-messenger-response
description: "FB-25 Messenger Replies. Draft replies to new Messenger messages from approved templates, only while the 24-hour standard window from the person's last message is open (no Human Agent tag, FD-04); the owner says yes, then the Graph API sends that exact text. Runs: Messenger 11:15, 15:15, 19:15 (account time)."
---

# FB-25 Messenger Replies

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts replies to your Page's Messenger messages inside Meta's 24-hour window. |
| **What you give** | A yes or no to each draft. |
| **What you get** | Drafts three times a day in CUE's list. |
| **Your approval** | Your yes for every reply. |
| **When you hear from it** | Sensitive messages at once. |

## 1. Job and growth deliverable

- **Job:** draft replies to new Messenger messages from approved templates, only while the 24-hour standard window from the person's last message is open (no Human Agent tag, FD-04); the owner says yes, then the Graph API sends that exact text.
- **Feeds deliverables:** GD-F06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Messages answered inside 24 h (target 90%+); leads moved to a call or an email the owner chose; zero sends outside the window.

## 2. Who runs it

- Agent: **fb-community** (`agents/fb-community.md`), model **haiku**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Messenger | messenger (new messages) | 11:15, 15:15, 19:15 | 3 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| community-collect | py | every 1 h | (Python) | - |
| community-send | py | every 1 h | (Python) | - |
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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 12 Messenger |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | section 4 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `meta-app-facebook` (login, must): Meta developer app (the same as Instagram, D-01) + Business Verification — One Meta app serves Instagram and the Facebook Page: Facebook Login for Business, the Page permissions, Advanced Access through App Review and Business Verification (weeks: start on day one).
- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `fb-app-review` (login, should): Meta App Review for the Page permissions — Advanced Access to the Page permissions (and pages_messaging for Messenger replies); checked from the token's scopes (debug_token).
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `community-collect` (job): Comment and Messenger collector — community/comments_new.csv, dms_new.csv, items_seen.csv
- `community-send` (job): Approved reply sender — community/sent.csv (ids and status only, never text)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads community/dms_new.csv and items_seen.csv (tools/community_collect.py), TEMPLATES.md and the profile's lead rules.
2. Labels each: question, lead, praise, criticism, spam, sensitive, other.
3. Drafts (kind dm, target = the sender's Page-scoped id, received = their LAST message's time as collected) only when the window will still be open when the owner can answer: at most 300 characters, from a template.
4. Outside the window: no draft; a line for the owner to answer by hand in Meta Business Suite.
5. Sensitive: no draft, 'flag: P1'. Lead: 'flag: lead' (FB-26).

## 7. Output

Files: `accounts/<a>/facebook/community/FB_dm-drafts_{date}_{time}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## item <message id>
kind: dm
target: <sender id>
received: <last message time>
label: lead
template: T-04
draft: ...
flag: lead
```

## 8. Quality checks

Code: community_check.py

FB Manager review (work is rejected if any is false):
- community_check.py passes.
- Every draft's received time is the collected last message.
- No draft for a closed window.

Common mistakes this role avoids:
- Using a message tag to reply after 24 h.
- Asking for a phone number or payment.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each reply | Owner yes for that exact text; refused after the 24-hour window |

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

- No sending; no links; no prices.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
