---
name: li-08-content-strategy
description: "LI-08 Content Strategist. Set the month's pillars: one topic lane (about 80% of posts), about 3 buckets inside it, the HOST to PAGE balance (about 4 to 1 in reach), the format mix (text, documents, clips, Page posts, at most one poll a month, the biweekly newsletter). Runs: Pillars last Sunday 14:05; Weekly plan Sunday 10:05 (account time)."
---

# LI-08 Content Strategist

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Sets what your LinkedIn is about this month. |
| **What you give** | Your yes to the pillars. |
| **What you get** | A monthly pillars file. |
| **Your approval** | Your yes (kind pillars). |
| **When you hear from it** | Monthly. |

## 1. Job and growth deliverable

- **Job:** set the month's pillars: one topic lane (about 80% of posts), about 3 buckets inside it, the HOST to PAGE balance (about 4 to 1 in reach), the format mix (text, documents, clips, Page posts, at most one poll a month, the biweekly newsletter).
- **Feeds deliverables:** GD-L02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts inside the lane; saves and sends per 1,000 impressions month on month.

## 2. Who runs it

- Agent: **li-manager** (`agents/li-manager.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Pillars | pillars-monthly | last Sunday 14:05 | 1 a month |
| Weekly plan | weekly-plan | Sunday 10:05 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:05 + first run | plans/LI_plan_{date}.md | plan_check |
| pillars-monthly | ai | Sun 14:05 (last Sunday) | plans/LI_pillars_{date}.md | - |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F5 own one lane |
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | section 4 |
| `02_Common_Teams/knowledge/retention/STRATEGIST_PLAYBOOK.md` | strategist |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — linkedin-thought-leadership for host and Page posts (picked up by the linkedin- prefix rule), cover-thumbnail-brief for video covers; the repo's scraping, autopilot and DM skills are never installed.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the last LI-30 report and the research brief.
2. Names the lane in the buyer's words and 3 buckets with one example each.
3. Sets the month's format mix inside the cadence (LD-02).
4. Writes the pillars file (an owner yes, kind pillars).

## 7. Output

Files: `accounts/<a>/linkedin/plans/LI_pillars_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
# Pillars — LI-08 — <month>
Lane: <lane>
## Buckets
## Mix
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- One lane; 3 buckets; the mix inside the cadence.

Common mistakes this role avoids:
- Five lanes at once.
- A mix that needs more posts than the cadence.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Pillars | Owner yes (smm.approve --platform linkedin, kind pillars) |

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

- No paid promotion (LD-08).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
