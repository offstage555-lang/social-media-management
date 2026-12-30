---
name: li-01-trend-scout
description: "LI-01 Trend Scout. Find what is rising in the account's topic lane on LinkedIn this week (topics, formats, the questions buyers ask) from official sources, the public web, the owner's hand-in and our own numbers only. Runs: Weekly research Monday 09:05 + first run (account time)."
---

# LI-01 Trend Scout

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds what is rising in your topic on LinkedIn this week. |
| **What you give** | Nothing (peer posts you see as CSV in the hand-in folder help). |
| **What you get** | Monday's research brief. |
| **Your approval** | None. |
| **When you hear from it** | Only in the brief. |

## 1. Job and growth deliverable

- **Job:** find what is rising in the account's topic lane on LinkedIn this week (topics, formats, the questions buyers ask) from official sources, the public web, the owner's hand-in and our own numbers only.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of planned topics that came from a rising trend and beat the account's own median saves and sends per 1,000 impressions.

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:05 + first run | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:05 + first run | research/LI_research_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F1-F7 interest graph and topic lanes |
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | growth and distribution |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | sections 1-2 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile's niche, audience and competitors.linkedin, last week's brief and data/LI_competitors.csv (the owner's hand-in).
2. Searches the public web only (WebSearch snippets, industry news, LinkedIn's newsroom and engineering blog, Microsoft Learn) and our own numbers from Python; never fetches linkedin.com, lnkd.in or a proxy copy of them (denied, LF-15, D-30).
3. Lists 3-6 trends with evidence (a URL each, never a linkedin.com URL) and a stage: (early), (rising) or (peaked).
4. Marks which trend fits a HOST text post, a document carousel, a clip, a PAGE post or a poll, and which one fits the next episode.
5. Writes the '## Trends' section of the weekly research file.

## 7. Output

Files: `accounts/<a>/linkedin/research/LI_research_{date}.md (## Trends)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Trends
- <trend> (rising) [<url>]
```

## 8. Quality checks

Code: research_check.py

LI Manager review (work is rejected if any is false):
- Each trend has a URL and a stage.
- At least one trend fits the next episode.
- No niche-pack blocked angle; nothing scraped.

Common mistakes this role avoids:
- Listing evergreen topics as trends.
- Judging a trend by one viral post without a baseline.
- Copying a peer's post instead of the angle.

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

- No scraping, no logged-in tools, no browser on linkedin.com.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
