---
name: fb-04-keyword-search
description: "FB-04 Search Phrases and AI Answers. Find the phrases the audience types into Facebook search and asks Meta AI, so caption line 1, the search phrase field and some posts written as fact-dense answers match them. Runs: Monthly phrases First Monday 10:45; Weekly research Monday 09:15 (account time)."
---

# FB-04 Search Phrases and AI Answers

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds the words people search for on Facebook, for every first line. |
| **What you give** | Nothing. |
| **What you get** | A monthly phrase table. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** find the phrases the audience types into Facebook search and asks Meta AI, so caption line 1, the search phrase field and some posts written as fact-dense answers match them.
- **Feeds deliverables:** GD-F01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of posts whose search phrase appears in Facebook search suggestions; posts surfacing in Facebook search (Meta Business Suite discovery).

## 2. Who runs it

- Agent: **fb-researcher** (`agents/fb-researcher.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 6 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Monthly phrases | keyword-monthly | First Monday 10:45 | 1 a month |
| Weekly research | research-weekly | Monday 09:15 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| keyword-monthly | ai | Mon 10:45 (first Monday) | research/FB_keywords_{date}.md | research_check |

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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | section 3 C-1 line 1, S-1 Page fields |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #10 AI Mode |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 4 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile (niche, language, regions) and the comments' questions (FB-06).
2. Collects phrases from the owner's hand-in of Facebook search suggestions (data/FB_search_phrases.csv), web search, Google Trends and our own comments; groups them by intent (learn, compare, news, person). Never fetches facebook.com (denied).
3. Marks the person phrases: guest names and the host names from the profile.
4. Writes 2-3 'answer' angles: a real question stated plainly with a fact-dense answer, for AI Mode in Facebook search (V #10).
5. Writes a table | phrase | intent | source | use |.

## 7. Output

Files: `accounts/<a>/facebook/research/FB_keywords_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Keywords
| Phrase | Intent | Source | Use |
```

## 8. Quality checks

Code: research_check.py

FB Manager review (work is rejected if any is false):
- At least 5 phrases with a source each.
- The host's name keywords are in the list for every post the host is in.
- No blocked niche phrases.

Common mistakes this role avoids:
- Keyword stuffing in captions.
- Phrases nobody searches (no source).
- Building a plan on 'Facebook Answers indexed in Google' (not confirmed, V #10).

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

- No paid keyword tools; no scraping.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
