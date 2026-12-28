---
name: yt-04-keyword-research
description: "YT-04 Keyword Research. Find the search phrases our audience types on YouTube and Google for the niche, so titles, descriptions, chapters and the spoken first 30 s use them. Runs: Monthly keywords First Monday 11:00; Per upload Daily 14:30 (account time)."
---

# YT-04 Keyword Research

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds what people search for, for titles and descriptions. |
| **What you give** | Nothing. |
| **What you get** | A monthly keyword table. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** find the search phrases our audience types on YouTube and Google for the niche, so titles, descriptions, chapters and the spoken first 30 s use them.
- **Feeds deliverables:** GD-Y05 Published uploads (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of long videos with search as a top-3 traffic source after D28.

## 2. Who runs it

- Agent: **yt-seo** (`agents/yt-seo.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 6 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Monthly keywords | keyword-monthly | First Monday 11:00 | 1 a month |
| Per upload | packaging | Daily 14:30 | each upload |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| keyword-monthly | ai | Mon 11:00 (first Monday) | research/YT_keywords_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section F descriptions, tags |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 4-5 |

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

1. Reads the profile (niche, language, other languages) and last month's traffic sources (data/YT_traffic.csv).
2. Collects phrases from YouTube search suggestions, Google Trends and our own comments (public, official).
3. Groups them by intent (learn, compare, news, person) with a source column.
4. Marks the person keywords: guest names and the host names from the profile.
5. Writes a keywords table: | keyword | intent | source | use |.

## 7. Output

Files: `accounts/<a>/youtube/research/YT_keywords_{date}.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Keywords
| Keyword | Intent | Source | Use |
```

## 8. Quality checks

Code: research_check.py

YT Manager review (work is rejected if any is false):
- At least 5 keywords with a source each.
- The host name keywords from the profile are listed for every video the host is in.
- No blocked niche phrases.

Common mistakes this role avoids:
- Stuffing tags (tags play a small role; titles, descriptions and speech matter).
- Keywords nobody searches (no source).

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

- No paid keyword tools.
- No scraping.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
