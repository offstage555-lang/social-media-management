---
name: fb-07-page-audit
description: "FB-07 Page Auditor and Reviewer. Audit the Page at the start and every 90 days (fields, category, about, action button, pinned post, Page status) and review every plan and draft before the owner sees it. Runs: First audit Day one; Plan review Sunday 12:15; Draft review Tuesday 12:15; 90-day audit every 90 days (account time)."
---

# FB-07 Page Auditor and Reviewer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Checks every plan and draft before you see it, and audits your Page. |
| **What you give** | Nothing. |
| **What you get** | A list of Page settings to change (yours to do) and cleaner packs. |
| **Your approval** | Your yes for Page changes. |
| **When you hear from it** | A second FAIL goes to you through CUE. |

## 1. Job and growth deliverable

- **Job:** audit the Page at the start and every 90 days (fields, category, about, action button, pinned post, Page status) and review every plan and draft before the owner sees it.
- **Feeds deliverables:** GD-F08 Page health, GD-F09 Reviews (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of reviewed items that later passed the owner without changes; Page fields complete; drafts caught before the owner.

## 2. Who runs it

- Agent: **fb-auditor** (`agents/fb-auditor.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| First audit | first-audit | Day one | 1 |
| Plan review | plan-review | Sunday 12:15 | 1 a week |
| Draft review | draft-review | Tuesday 12:15 | 1 a week |
| 90-day audit | audit-90 | every 90 days | 1 |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| first-audit | ai | first run | audits/FB_audit_{date}.md | compliance_check |
| audit-90 | ai | every 90 days | audits/FB_audit90_{date}.md | compliance_check |
| plan-review | ai | Sun 12:15 + first run | checks/FB_plan_review_{date}.md | verdict_check |
| draft-review | ai | Tue 12:15 + first run | checks/FB_draft_review_{date}_*.md | verdict_check |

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
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | the digest |
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | S-1 Page fields |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | section 5 Page status |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad examples |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. First audit: reads data/FB_page_status.json (category, about, link, followers), the last 20 posts (data/FB_posts.csv) and the profile; checks against PLAYBOOK §1 and §4 (category Podcast or Media, the niche word in the name or about, the action button to the episode link, a pinned Featured post).
2. Writes the Page changes as owner steps (Page settings are the owner's: Meta Business Suite), never as something the team does.
3. Review: reads the skill that made the work (its section 8) and the knowledge it names; runs the checker; writes 'Verdict: PASS|FAIL' with PREDICTED GOOD/BAD lines and rule IDs.
4. A FAIL lists each fix as 'Fix: <what> (<rule ID>)'; one rewrite, then the FB Manager escalates.

## 7. Output

Files: `accounts/<a>/facebook/audits/FB_audit_{date}.md; accounts/<a>/facebook/checks/FB_plan_review_{date}.md; accounts/<a>/facebook/checks/FB_draft_review_{date}_<n>.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# <review> — <date>
Verdict: PASS|FAIL
PREDICTED GOOD: <line> (<rule ID>)
- Fix: <what> (<rule ID>)
```

## 8. Quality checks

Code: verdict_check.py; compliance_check.py on the audit

FB Manager review (work is rejected if any is false):
- One verdict line; every FAIL has a Fix with a rule ID.
- The review quotes the checker result.
- The audit's Page changes are owner steps.
- No new content written by the reviewer.

Common mistakes this role avoids:
- Passing a plan above the ramp's cap.
- Reviewing without the skill's checks.
- Rewriting the work instead of sending it back.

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

- No rewriting others' work.
- No approving for the owner.
- No Page setting changed by the team.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
