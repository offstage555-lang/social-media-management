---
name: li-05-competitor-research
description: "LI-05 Peer Voices and Pages. Learn from 5-10 peer voices and Pages the profile names (formats, cadence, outliers) using only the owner's hand-in (data/LI_competitors.csv) and the public web; never by opening their LinkedIn pages. Runs: Weekly research Monday 09:05 (account time)."
---

# LI-05 Peer Voices and Pages

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Learns from the peers you name. |
| **What you give** | Now and then: peer posts you liked, as a CSV in the hand-in folder. |
| **What you get** | Notes in Monday's research. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** learn from 5-10 peer voices and Pages the profile names (formats, cadence, outliers) using only the owner's hand-in (data/LI_competitors.csv) and the public web; never by opening their LinkedIn pages.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** One borrowed format or angle a month that beats our median (LI-30).

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:05 | 1 a week |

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
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | growth stages |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 1 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `owner-said-li-handin-ready` (login, should): LinkedIn hand-in folder — What the API cannot give: the owner's analytics exports, comments on the host's posts, DMs to tag as leads, peer posts (CSV, tools/li_handin.py).
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `handin-import` (job): Owner hand-in import — data/LI_posts.csv, data/LI_page.csv, data/LI_competitors.csv, community/comments_new.csv (HOST comments), leads/LI_dm_handin.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Peer posts | the hand-in folder (peers CSV) | When you see a good one |

## 6. Steps

1. Reads competitors.linkedin from the profile and data/LI_competitors.csv (the owner's hand-in of peer posts he saw).
2. Notes for each peer: formats, cadence, one outlier and why it worked (an angle, a specific, a format).
3. Asks CUE for a hand-in when the file is empty (a question, never a scrape).
4. Writes '## Peer voices' in the research file.

## 7. Output

Files: `accounts/<a>/linkedin/research/LI_research_{date}.md (## Peer voices)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Peer voices
- <peer>: <format>, <cadence>; outlier: <why>
```

## 8. Quality checks

Code: research_check.py

LI Manager review (work is rejected if any is false):
- Each note cites the hand-in row or a public URL.
- Angles, never copied text.

Common mistakes this role avoids:
- Copying a peer's post.
- Opening peer pages on linkedin.com.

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

- No scraping, no browser, no third-party LinkedIn data tools.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
