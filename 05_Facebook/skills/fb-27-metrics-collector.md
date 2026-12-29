---
name: fb-27-metrics-collector
description: "FB-27 Metrics Collector (Python). Collect the Page's and each post's numbers twice a day from the Graph API Insights (views, unique views, follows, engagements, video view time; no impressions since v25), so every report quotes code-written numbers. Runs: Collect (Python) 06:45 and 18:45 (account time)."
---

# FB-27 Metrics Collector (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Collects your Page's numbers twice a day. |
| **What you give** | The Page token once (login). |
| **What you get** | Numbers in every report. |
| **Your approval** | None. |
| **When you hear from it** | Problems if the token or a permission is missing. |

## 1. Job and growth deliverable

- **Job:** collect the Page's and each post's numbers twice a day from the Graph API Insights (views, unique views, follows, engagements, video view time; no impressions since v25), so every report quotes code-written numbers.
- **Feeds deliverables:** GD-F11 Data (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Data complete twice a day (target 100%); gaps written with the reason.

## 2. Who runs it

- Agent: **fb-analyst** (`agents/fb-analyst.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Collect (Python) | collect-facts | 06:45 and 18:45 | 2 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| collect-facts | py | daily 06:45, 18:45 | (Python) | - |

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
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | section 4 metrics |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 10 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `meta-app-facebook` (login, must): Meta developer app (the same as Instagram, D-01) + Business Verification — One Meta app serves Instagram and the Facebook Page: Facebook Login for Business, the Page permissions, Advanced Access through App Review and Business Verification (weeks: start on day one).
- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `fb-app-review` (login, should): Meta App Review for the Page permissions — Advanced Access to the Page permissions (and pages_messaging for Messenger replies); checked from the token's scopes (debug_token).
- `fb-collect` (job): Facebook numbers collector — data/FB_page.csv, data/FB_posts.csv (D1/D7/D28), data/FB_page_status.json, hive/facts.json
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. tools/fb_collect.py writes data/FB_page.csv, data/FB_posts.csv (D1/D7/D28 snapshots), data/FB_page_status.json and hive/facts.json.
2. A metric the API refuses is empty ('not available' in the reports), never 0.
3. The analyst reads these files; nobody types numbers.

## 7. Output

Files: `accounts/<a>/facebook/data/FB_*.csv (Python)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
data/FB_posts.csv: post_id, created_time, kind, length_s, snapshot, views, ...
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- The collector ran twice today or the gap is in Problems.

Common mistakes this role avoids:
- Writing a number from Meta Business Suite into data/ by hand.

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

- Agents never write data/.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
