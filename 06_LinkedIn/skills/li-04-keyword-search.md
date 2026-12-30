---
name: li-04-keyword-search
description: "LI-04 Buyer Phrases and Keywords. Find the words the account's buyers use for the topic (jargon is allowed here, HK-40) for the first 45-50 words of posts, the host's headline, document titles and newsletter titles. Runs: Monthly keywords first Monday 10:35 (account time)."
---

# LI-04 Buyer Phrases and Keywords

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds the words your buyers use, for the top of every post and your headline. |
| **What you give** | Nothing. |
| **What you get** | A monthly list. |
| **Your approval** | None (headline edits are yours). |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** find the words the account's buyers use for the topic (jargon is allowed here, HK-40) for the first 45-50 words of posts, the host's headline, document titles and newsletter titles.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts whose topic phrase is in the monthly list; impressions per post from non-network members where the export shows it.

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 6 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Monthly keywords | keyword-monthly | first Monday 10:35 | 1 a month |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| keyword-monthly | ai | Mon 10:35 (first Monday) | research/LI_keywords_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F3 first 45-50 words, F4 headline fields |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R2 |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | row 280 niche jargon |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the transcripts of the month's episodes, the peer hand-in and the profile's audience.
2. Collects 10-20 phrases with their intent (problem, metric, solution, role) and where each came from (a URL or the transcript time).
3. Proposes the host's headline wording (the owner edits his profile himself, LI-07).
4. Writes the Keywords table (| phrase | intent | source | use |).

## 7. Output

Files: `accounts/<a>/linkedin/research/LI_keywords_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Keywords
| phrase | intent | source | use |
```

## 8. Quality checks

Code: research_check.py

LI Manager review (work is rejected if any is false):
- At least 5 rows with sources.
- Phrases the buyer says, not marketing words.

Common mistakes this role avoids:
- Generic phrases ('growth', 'innovation').
- Stuffing hashtags instead of words in the copy.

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

- No paid keyword tools that need a LinkedIn login.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
