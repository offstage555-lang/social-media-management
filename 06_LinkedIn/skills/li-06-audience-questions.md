---
name: li-06-audience-questions
description: "LI-06 Audience Questions. Turn real questions from our comments (the de-identified list li-community writes), YouTube and Instagram comments of the same episode and the owner's hand-in into post topics. Runs: Weekly research Monday 09:05; Question list (li-community) 11:35 and 19:35 (account time)."
---

# LI-06 Audience Questions

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Turns your audience's real questions into post topics. |
| **What you give** | Nothing. |
| **What you get** | A list inside Monday's research. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** turn real questions from our comments (the de-identified list li-community writes), YouTube and Instagram comments of the same episode and the owner's hand-in into post topics.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts that answer a real audience question; their saves and comments against the median.

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:05 | 1 a week |
| Question list (li-community) | comments | 11:35 and 19:35 | 2 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:05 + first run | research/LI_research_{date}.md | research_check |
| comments | ai | daily 11:35, 19:35 | community/LI_comment-drafts_{date}_{time}.md | community_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F10 comments |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 9 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `handin-import` (job): Owner hand-in import — data/LI_posts.csv, data/LI_page.csv, data/LI_competitors.csv, community/comments_new.csv (HOST comments), leads/LI_dm_handin.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. li-community writes research/LI_audience_questions_<date>.md: each question reworded, its source type only, no names, handles, ids or copied words (community_check.py checks it).
2. li-researcher reads the last three lists (never community/ itself) and groups the questions by topic.
3. Writes '## Audience questions' with the topic each could become.

## 7. Output

Files: `accounts/<a>/linkedin/research/LI_audience_questions_{date}.md; accounts/<a>/linkedin/research/LI_research_{date}.md (## Audience questions)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Audience questions
- <reworded question> (source: comment) -> topic: <topic>
```

## 8. Quality checks

Code: research_check.py / community_check.py

LI Manager review (work is rejected if any is false):
- Every question is de-identified.
- Each has a topic for the plan.

Common mistakes this role avoids:
- Quoting a commenter.
- Inventing questions.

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

- No follower data outside community/.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
