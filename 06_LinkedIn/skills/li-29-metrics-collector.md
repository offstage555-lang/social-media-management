---
name: li-29-metrics-collector
description: "LI-29 Metrics Collector (Python). Collect the numbers: Page share and follower statistics (Community Management API), the host's post totals (memberCreatorPostAnalytics when r_member_postAnalytics is granted), and the owner's analytics export through the hand-in; never scraped. Runs: Collect 07:05 and 19:05; Hand-in Hourly on a new file (account time)."
---

# LI-29 Metrics Collector (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Collects your LinkedIn numbers. |
| **What you give** | Your analytics export as CSV until the APIs are granted. |
| **What you get** | Numbers in every report. |
| **Your approval** | None. |
| **When you hear from it** | When data stops. |

## 1. Job and growth deliverable

- **Job:** collect the numbers: Page share and follower statistics (Community Management API), the host's post totals (memberCreatorPostAnalytics when r_member_postAnalytics is granted), and the owner's analytics export through the hand-in; never scraped.
- **Feeds deliverables:** GD-L11 Data (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Days with fresh numbers; gaps named with their reason.

## 2. Who runs it

- Agent: **li-analyst** (`agents/li-analyst.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Collect | collect-facts (Python) | 07:05 and 19:05 | 2 a day |
| Hand-in | handin-import (Python) | Hourly on a new file | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| collect-facts | py | daily 07:05, 19:05 | (Python) | - |
| handin-import | py | every 1 h | (Python) | - |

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
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | LF-11 analytics |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F23 metrics |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `li-developer-app` (login, must): LinkedIn developer app (Share on LinkedIn, OpenID Connect; Advertising API for Postiz) — One LinkedIn developer app for the host's profile and Postiz: products Share on LinkedIn (w_member_social, self-serve), Sign In with LinkedIn using OpenID Connect, and the Advertising API request Postiz needs to refresh tokens (it may be refused for a gambling-related brand under the gambling-ads policy: then the host token is renewed by hand every 60 days, LF-14).
- `li-org-token` (login, should): Community Management API app for the company Page — Page posting, Page comments and Page statistics by API (w_organization_social, r_organization_social, rw_organization_admin): a NEW app with no other product, for a registered legal organisation, a business email, the Page super admin's verification; Development tier first (500 calls a day), Standard tier with a screencast per use case.
- `owner-said-li-handin-ready` (login, should): LinkedIn hand-in folder — What the API cannot give: the owner's analytics exports, comments on the host's posts, DMs to tag as leads, peer posts (CSV, tools/li_handin.py).
- `li-collect` (job): LinkedIn numbers collector — data/LI_page.csv, data/LI_host.csv, hive/facts.json (official API only; Page stats need li-org-token)
- `handin-import` (job): Owner hand-in import — data/LI_posts.csv, data/LI_page.csv, data/LI_competitors.csv, community/comments_new.csv (HOST comments), leads/LI_dm_handin.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. tools/li_collect.py and tools/li_handin.py write data/LI_posts.csv, LI_page.csv, LI_host.csv, LI_competitors.csv and hive/facts.json.
2. li-analyst reads them; missing data is 'not available' with the reason.

## 7. Output

Files: `accounts/<a>/linkedin/data/LI_*.csv`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
(Python)
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- No number is invented.

Common mistakes this role avoids:
- Writing 0 for a missing number.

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

- No scraping.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
