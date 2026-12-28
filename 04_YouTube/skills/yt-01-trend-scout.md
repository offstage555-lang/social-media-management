---
name: yt-01-trend-scout
description: "YT-01 Trend Scout. Find what is rising in the account's niche on YouTube this week (topics, formats, interview angles) from official and public sources. Runs: Weekly research Monday 09:30 (account time)."
---

# YT-01 Trend Scout

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds what is rising in your niche on YouTube this week. |
| **What you give** | Nothing. |
| **What you get** | Monday's research brief. |
| **Your approval** | None. |
| **When you hear from it** | Only in the brief. |

## 1. Job and growth deliverable

- **Job:** find what is rising in the account's niche on YouTube this week (topics, formats, interview angles) from official and public sources.
- **Feeds deliverables:** GD-Y01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of planned topics that came from a rising trend and beat the channel median at D7.

## 2. Who runs it

- Agent: **yt-researcher** (`agents/yt-researcher.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | Schedule (research-weekly) | Monday 09:30 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:30 + first run | research/YT_research_{date}.md | research_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, timezone, posting window, channel) | Yes |
| Rules | 04_YouTube/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/youtube/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/research/youtube/A2_growth.md` | growth stages and what rises |
| `02_Common_Teams/knowledge/research/youtube/A1_algorithm.md` | exploration traffic by topic |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 1 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile's niche, audience regions and competitors.
2. Searches public sources (YouTube search pages via the public API key when set, Google Trends, industry news, podcasts' public pages).
3. Lists 3-6 trends with evidence (a URL each) and whether they are early, rising or peaked.
4. Marks which trend fits a guest interview, a Short or a community post.
5. Writes the '## Trends' section of the weekly research file.

## 7. Output

Files: `accounts/<a>/youtube/research/YT_research_{date}.md (## Trends)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Trends
- <trend> (<stage>) [<n>]
```

## 8. Quality checks

Code: research_check.py

YT Manager review (work is rejected if any is false):
- Each trend has a URL and a stage (early, rising, peaked).
- At least one trend fits the next interview.
- No consumer-gambling or niche-pack blocked angle.

Common mistakes this role avoids:
- Listing evergreen topics as trends.
- Using view counts without the channel's own median (an outlier needs a baseline).
- Copying another show's clip instead of the angle.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the YT Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | YT Manager (NEED, never guessed) | Same run |
| P1 (legal, policy strike, token leak) | YT Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the YT Manager or the owner clears it (`smm.runner clear --platform youtube`).
- A platform limit (quota, upload bucket, audit lock) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (YT-33) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No scraping, no logged-in tools, no third-party clips (YSE N1).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
