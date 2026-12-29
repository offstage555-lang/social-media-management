---
name: fb-01-trend-scout
description: "FB-01 Trend Scout. Find what is rising in the account's niche on Facebook this week (topics, formats, lengths, questions in public Reels and Page posts) from official and public sources only. Runs: Weekly research Monday 09:15 + first run (account time)."
---

# FB-01 Trend Scout

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds what is rising in your niche on Facebook this week. |
| **What you give** | Nothing. |
| **What you get** | Monday's research brief. |
| **Your approval** | None. |
| **When you hear from it** | Only in the brief. |

## 1. Job and growth deliverable

- **Job:** find what is rising in the account's niche on Facebook this week (topics, formats, lengths, questions in public Reels and Page posts) from official and public sources only.
- **Feeds deliverables:** GD-F01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of planned topics that came from a rising trend and beat the Page's median views per post at D7.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:15 + first run | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:15 + first run | research/FB_research_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F1-F7 how recommendations pick topics |
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | growth and distribution |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | sections 1-2 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile's niche, regions and competitors (competitors.facebook) and last week's brief.
2. Searches the web only (WebSearch result snippets, Meta's newsroom and creator blog, industry news, Google Trends) and our own Insights from Python; never fetches facebook.com or instagram.com pages (denied, D-30), never Group content (FC-04).
3. Lists 3-6 trends with evidence (a URL each) and a stage: (early), (rising) or (peaked).
4. Marks which trend fits a reel, a full episode, a text post or a quote card, and which region it is strongest in.
5. Writes the '## Trends' section of the weekly research file.

## 7. Output

Files: `accounts/<a>/facebook/research/FB_research_{date}.md (## Trends)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Trends
- <trend> (rising) [<n>]
```

## 8. Quality checks

Code: research_check.py

FB Manager review (work is rejected if any is false):
- Each trend has a URL and a stage.
- At least one trend fits the next episode's clips.
- No niche-pack blocked angle; nothing from a private Group.

Common mistakes this role avoids:
- Listing evergreen topics as trends.
- Judging a trend by one viral post without a baseline.
- Copying another Page's clip instead of the angle (originality, FP-14).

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

- No scraping, no logged-in tools, no third-party clips.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
