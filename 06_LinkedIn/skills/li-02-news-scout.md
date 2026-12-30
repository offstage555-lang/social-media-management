---
name: li-02-news-scout
description: "LI-02 News and Platform Watch. Watch the niche's news and every LinkedIn platform or API change that touches us: Microsoft Learn 'Recent changes' (the monthly API versions and their sunsets), the Posts / Images / Videos / Documents / Poll / Comments API pages, the products and their approval rules, Postiz's LinkedIn providers, policy changes. Runs: Platform check Wednesday 11:05 (account time)."
---

# LI-02 News and Platform Watch

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Watches LinkedIn's API and rule changes so nothing breaks silently. |
| **What you give** | Nothing. |
| **What you get** | A weekly watch file; a proposal when a limit changes. |
| **Your approval** | Your yes for any rule change. |
| **When you hear from it** | At once when a change breaks a sender. |

## 1. Job and growth deliverable

- **Job:** watch the niche's news and every LinkedIn platform or API change that touches us: Microsoft Learn 'Recent changes' (the monthly API versions and their sunsets), the Posts / Images / Videos / Documents / Poll / Comments API pages, the products and their approval rules, Postiz's LinkedIn providers, policy changes.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** No send broken by an API version sunset (the pinned Linkedin-Version is never within 60 days of its sunset without a proposal); every limit change becomes a PLATFORM_FACTS proposal within a week.

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 6 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Platform check | platform-check | Wednesday 11:05 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| platform-check | ai | Wed 11:05 | board/platform_watch.md | - |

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
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | the facts we hold |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | section 4 platform facts |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #20-#27 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads rules/PLATFORM_FACTS.md (LF-01..LF-16), the pinned version (li.api VERSION, the env LI_API_VERSION) and last week's board/platform_watch.md.
2. Checks the official pages by WebSearch and WebFetch of learn.microsoft.com, docs.postiz.com, github.com/gitroomhq/postiz-app (the provider source), news.linkedin.com; never linkedin.com itself.
3. Lists each change with its date, the source URL and what it means for us (sender, analytics, comments, polls, cadence).
4. Flags the API version: the latest monthly version, our pinned one, its sunset date; proposes the upgrade when the sunset is under 90 days away.
5. Writes a PLATFORM_FACTS proposal for every changed limit (never edits the rules).

## 7. Output

Files: `accounts/<a>/linkedin/board/platform_watch.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Platform watch — <date>
- API version: latest <YYYYMM>, pinned <YYYYMM>, sunset <date>
- <change> (<date>, <url>): <what it means>
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- Every line has a date and an official source.
- The version line is there every week.
- Proposals, not edits.

Common mistakes this role avoids:
- Treating a creator's claim as a platform fact.
- Missing a version sunset.
- Editing PLATFORM_FACTS directly.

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

- No rule edits; proposals only (LI-31).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
