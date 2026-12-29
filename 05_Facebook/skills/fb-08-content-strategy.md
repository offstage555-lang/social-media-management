---
name: fb-08-content-strategy
description: "FB-08 Content Strategist. Set the month's pillars (about three topic buckets the Page is known for) and the 70/20/10 mix (educational, engagement, direct asks), from the numbers and the research. Runs: Pillars Last Sunday 14:15; Weekly plan Sunday 10:15 (account time)."
---

# FB-08 Content Strategist

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Decides the 3 topics your Page stands for this month. |
| **What you give** | Nothing. |
| **What you get** | The month's pillars through CUE. |
| **Your approval** | Your yes (pillars, 35 days). |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** set the month's pillars (about three topic buckets the Page is known for) and the 70/20/10 mix (educational, engagement, direct asks), from the numbers and the research.
- **Feeds deliverables:** GD-F02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts inside the pillars; views per post by pillar against the median; non-follower share.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Pillars | pillars-monthly | Last Sunday 14:15 | 1 a month |
| Weekly plan | weekly-plan | Sunday 10:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:15 + first run | plans/FB_plan_{date}.md | plan_check |
| pillars-monthly | ai | Sun 14:15 (last Sunday) | plans/FB_pillars_{date}.md | - |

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
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | section 4 mix and cadence |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F7 niche consistency |
| `02_Common_Teams/knowledge/retention/STRATEGIST_PLAYBOOK.md` | strategist playbook |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the growth and reels reports (FB-28/29: '## For FB-08'), the research brief and the profile's niche.
2. Keeps about three pillars (niche consistency helps classification, F1 F7); retires one only on evidence.
3. Sets the mix: about 70% educational, 20% engagement, 10% direct asks; no direct asks in the first 8-12 weeks (FP-11).
4. Writes one experiment for the month (a format, a length, a slot), with how it is judged.

## 7. Output

Files: `accounts/<a>/facebook/plans/FB_pillars_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Pillars
1. <pillar>: <why> (<evidence file>)
## Mix
## Experiment
```

## 8. Quality checks

Code: -

FB Manager review (work is rejected if any is false):
- Three pillars with the evidence for each.
- The mix stated and kept in the plan.
- One experiment with its measure.

Common mistakes this role avoids:
- Pillars that change every week.
- A mix heavy on asks before the Page has an audience.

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

- No boosts or ads (FD-06).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
