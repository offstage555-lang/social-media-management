---
name: fb-10-content-planning
description: "FB-10 Content Calendar. Plan the week: every slot with day, time, region, kind, topic, source and pillar, inside the ramp's cap and the posting window, with the crosspost plan and the owner's to-dos. Runs: Weekly plan Sunday 10:15 + first run (account time)."
---

# FB-10 Content Calendar

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Plans every Facebook post of the week. |
| **What you give** | Nothing. |
| **What you get** | The week's plan through CUE on Sunday. |
| **Your approval** | Your yes (until next Sunday). |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** plan the week: every slot with day, time, region, kind, topic, source and pillar, inside the ramp's cap and the posting window, with the crosspost plan and the owner's to-dos.
- **Feeds deliverables:** GD-F02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Plan approved the first time; planned slots filled; posts inside the ramp.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly plan | weekly-plan | Sunday 10:15 + first run | 1 a week, one rewrite after a FAIL |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:15 + first run | plans/FB_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | section 4 timing and cadence |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 9 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the pillars, the research brief, the clip picks, last week's numbers and the prompt's ramp line (fb.ramp).
2. Writes the 'Ramp: <n> a day' line and never more feed posts in a day than that (stories do not count, FD-01).
3. Slot table | # | Day | Time | Region | Kind | Topic | Source | Pillar |, times inside the posting window, at least 2 h between feed posts of one region (FP-12).
4. Kinds: reels, one full episode per episode as a native video (FD-03), text and background posts, quote cards and albums, stories 3-5 days a week.
5. One 'Experiment:' line; '## Crosspost plan'; '## Last week's verdicts'; '## Owner to-dos' (Groups by hand, Page settings); '## Counter-point / risk'.
6. Runs plan_check.py and fixes every FAIL.

## 7. Output

Files: `accounts/<a>/facebook/plans/FB_plan_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# Weekly Plan — FB-10 — <YYYY-Www>
Ramp: 3 a day
| # | Day | Time | Region | Kind | Topic | Source | Pillar |
Experiment: ...
```

## 8. Quality checks

Code: plan_check.py

FB Manager review (work is rejected if any is false):
- plan_check.py passes.
- The ramp line is this week's cap.
- One full episode per episode.
- Owner to-dos list the Groups work (no API).

Common mistakes this role avoids:
- A plan that ignores the ramp.
- Two feed posts of one region an hour apart.
- No source for a slot.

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

- No boosts or ads; no Group posting by the team.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
