---
name: fb-06-audience-questions
description: "FB-06 Audience Questions. Collect the questions our audience asks (our comments and Messenger from Python, the owner's search-suggestion hand-in, web search), in their own words, to become posts, answers and episode questions. Runs: Weekly research Monday 09:15; Comments 11:15 and 19:15 (account time)."
---

# FB-06 Audience Questions

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Collects what your audience asks. |
| **What you give** | Nothing. |
| **What you get** | Questions in the brief and in posts. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** collect the questions our audience asks (our comments and Messenger from Python, the owner's search-suggestion hand-in, web search), in their own words, to become posts, answers and episode questions.
- **Feeds deliverables:** GD-F01 Weekly research brief, GD-F06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts built on a real audience question; their views per post against the median.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:15 | 1 a week |
| Comments | comments | 11:15 and 19:15 | with each run (fb-community) |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:15 + first run | research/FB_research_{date}.md | research_check |
| comments | ai | daily 11:15, 19:15 | community/FB_comment-drafts_{date}_{time}.md | community_check |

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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | answer-style posts |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 4 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `community-collect` (job): Comment and Messenger collector — community/comments_new.csv, dms_new.csv, items_seen.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads research/FB_audience_questions_*.md (the community agent's de-identified question list: question text and source type only; fb-researcher may not read community/) and the owner's search-suggestion hand-in.
2. Lists 5-10 questions in the audience's words with the source type (comment, message, search).
3. Marks which guest, clip or text post could answer each one.

## 7. Output

Files: `accounts/<a>/facebook/research/FB_research_{date}.md (## Audience questions)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Audience questions
- <question> (comment)
```

## 8. Quality checks

Code: research_check.py

FB Manager review (work is rejected if any is false):
- 5+ questions, each with a source type.
- No personal data in the research file.

Common mistakes this role avoids:
- Inventing questions.
- Copying a commenter's name or handle.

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

- No personal data outside community/.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
