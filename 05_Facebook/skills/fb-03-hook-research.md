---
name: fb-03-hook-research
description: "FB-03 Hook Research. Keep the Facebook column of the hook bank: openings that make the topic clear within 2 seconds on screen and in caption line 1, tested on our own reels, with winners logged. Runs: Weekly research Monday 09:15; Clip picks a new transcript; Drafts Tuesday 10:15 (account time)."
---

# FB-03 Hook Research

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds the first two seconds that make the right people stop. |
| **What you give** | Nothing. |
| **What you get** | Hook options in the research and in every caption. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** keep the Facebook column of the hook bank: openings that make the topic clear within 2 seconds on screen and in caption line 1, tested on our own reels, with winners logged.
- **Feeds deliverables:** GD-F01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Views per reel above the Page's median for posts whose hook came from the bank; 3-second hold where Meta Business Suite shows it.

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 5 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:15 | 1 a week |
| Clip picks | clips | a new transcript | 1 per episode |
| Drafts | scripts | Tuesday 10:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:15 + first run | research/FB_research_{date}.md | research_check |
| clips | ai | new transcript | clips/{episode}.md | script_check |
| scripts | ai | Tue 10:15 + first run | scripts/FB_text_{date}_*.md / scripts/FB_card_{date}_*.md / scripts/FB_story_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | hook IDs, FB column |
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | V-4, V-5 hooks |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F2 survey ranking |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads HOOK_BANK.md (FB column), last 4 weeks of reels numbers (analysis/FB_reels_*.md, '## For FB-14') and the knowledge/hook_results.csv of this account when it exists.
2. Picks 3 hook patterns for the week, each with an HK-ID, an example in our words and our own result when we have one.
3. Each hook is topic-first, at most 8 on-screen words, the same message spoken and in caption line 1 (FP-03).
4. Marks hooks that pulled the wrong viewers (high views, low survey or follows) as 'avoid'.

## 7. Output

Files: `accounts/<a>/facebook/research/FB_research_{date}.md (## Hooks)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Hooks
- HK-01 <pattern>: <example>
```

## 8. Quality checks

Code: research_check.py; script_check.py

FB Manager review (work is rejected if any is false):
- Every hook has an HK-ID or 'own'.
- No greeting, no logo intro, no vague curiosity.
- On-screen text 8 words or fewer.

Common mistakes this role avoids:
- 'Welcome back to the show' openings.
- Broad clickbait that wins views from the wrong audience (FP-02).
- The same pattern every week (no test).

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

- No clickbait without a payoff; no words put in a guest's mouth.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
