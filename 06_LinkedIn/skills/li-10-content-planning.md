---
name: li-10-content-planning
description: "LI-10 Content Calendar. Write the week's plan: HOST and PAGE slots inside the cadence (one per author a day, at the author's slot on the :45 lane), kinds, topics, sources, lanes, one experiment, the crosspost plan, the comment plan and the owner's to-dos. Runs: Weekly plan Sunday 10:05 (account time)."
---

# LI-10 Content Calendar

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Plans the week's LinkedIn posts for you and the Page. |
| **What you give** | Your yes to the plan. |
| **What you get** | The Sunday plan. |
| **Your approval** | Your yes (until the next Sunday). |
| **When you hear from it** | Sunday. |

## 1. Job and growth deliverable

- **Job:** write the week's plan: HOST and PAGE slots inside the cadence (one per author a day, at the author's slot on the :45 lane), kinds, topics, sources, lanes, one experiment, the crosspost plan, the comment plan and the owner's to-dos.
- **Feeds deliverables:** GD-L02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Planned posts delivered on time; zero plan_check FAILs; the plan's yes before Tuesday's drafts.

## 2. Who runs it

- Agent: **li-manager** (`agents/li-manager.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly plan | weekly-plan | Sunday 10:05 | 1 a week, one rewrite after a plan-review FAIL |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:05 + first run | plans/LI_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | section 4 cadence |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R20 spacing |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 8 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the cadence line from the prompt, the pillars, the research brief and last week's verdicts.
2. Fills the slot table | # | Day | Time | Author | Kind | Topic | Source | Lane |, at most one row per author a day.
3. Adds 'Cadence: host <n>, page <n>', one 'Experiment:' line and the sections Crosspost plan, Last week's verdicts, Owner to-dos, Comment plan, Counter-point / risk.
4. Runs plan_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/plans/LI_plan_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
# Weekly Plan — LI-10 — <YYYY-Www>
Cadence: host 3, page 3
| # | Day | Time | Author | Kind | Topic | Source | Lane |
```

## 8. Quality checks

Code: plan_check.py

LI Manager review (work is rejected if any is false):
- plan_check.py passes.
- HOST and PAGE never mixed; within the cadence.

Common mistakes this role avoids:
- Two posts by one author on one day.
- A plan with no owner to-dos.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Weekly plan | Owner yes (smm.approve --platform linkedin, kind plan) |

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

- No posting.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
