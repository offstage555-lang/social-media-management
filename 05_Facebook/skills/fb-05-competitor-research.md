---
name: fb-05-competitor-research
description: "FB-05 Competitor Pages. Study 5-10 peer and competitor Pages from the profile: which formats, lengths, cadences and topics beat their own median, and why; from the owner's hand-in and web search only, never by fetching facebook.com. Runs: Weekly research Monday 09:15 (account time)."
---

# FB-05 Competitor Pages

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Looks at what works on Pages like yours. |
| **What you give** | 5-10 Pages at setup (onboarding fb_competitors). |
| **What you get** | In Monday's brief. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** study 5-10 peer and competitor Pages from the profile: which formats, lengths, cadences and topics beat their own median, and why; from the owner's hand-in and web search only, never by fetching facebook.com.
- **Feeds deliverables:** GD-F01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Ideas from competitor outliers that we used and that beat our median at D7.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:15 | 1 a week |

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
| `02_Common_Teams/knowledge/research/facebook/R2_fb_deeper.md` | N16 judge topics by outliers |
| `02_Common_Teams/knowledge/research/facebook/F2_growth_distribution.md` | section 3 |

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

1. Reads competitors.facebook from the profile and data/FB_competitors.csv (the owner's hand-in or numbers quoted in web search results; facebook.com is never fetched).
2. For each outlier (3x+ its Page's usual reactions or views): the post link, format, length, line 1, why it worked (one line each).
3. Names one angle we can do better and one we must not copy (originality, FP-14).

## 7. Output

Files: `accounts/<a>/facebook/research/FB_research_{date}.md (## Competitor Pages)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Competitor Pages
| Page | Post | Outlier x | Why | Our angle |
```

## 8. Quality checks

Code: research_check.py

FB Manager review (work is rejected if any is false):
- Every outlier has its index and a link.
- Why-lines name format, topic or hook, not luck.

Common mistakes this role avoids:
- Raw counts across Pages of different sizes.
- Copying a caption or a clip.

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

- No scraping, no logged-in tools, no downloading their videos.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
