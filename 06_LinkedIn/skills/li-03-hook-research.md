---
name: li-03-hook-research
description: "LI-03 Hook Research. Keep the LinkedIn column of the hook bank: which first lines work for this audience (line 1 of 10 words or fewer, the claim and a specific, the topic keyword in 140 characters) and, after 30-40 posts, which hook types won on our own numbers. Runs: Weekly research Monday 09:05; Clip and draft help on event (account time)."
---

# LI-03 Hook Research

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Keeps a list of first lines that work for your buyers. |
| **What you give** | Nothing. |
| **What you get** | Hook options inside the research and the drafts. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** keep the LinkedIn column of the hook bank: which first lines work for this audience (line 1 of 10 words or fewer, the claim and a specific, the topic keyword in 140 characters) and, after 30-40 posts, which hook types won on our own numbers.
- **Feeds deliverables:** GD-L01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Hook types ranked by saves and sends per 1,000 impressions after 30-40 posts (not before: RLI N15).

## 2. Who runs it

- Agent: **li-researcher** (`agents/li-researcher.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 5 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:05 | 1 a week |
| Clip and draft help | clips, scripts | on event | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:05 + first run | research/LI_research_{date}.md | research_check |
| clips | ai | new transcript | clips/{episode}.md | script_check |
| scripts | ai | Tue 10:05 + first run | scripts/LI_text_{date}_*.md / scripts/LI_doc_{date}_*.md / scripts/LI_page_{date}_*.md / scripts/LI_poll_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | the LI column |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R2-R4 |
| `02_Common_Teams/knowledge/research/linkedin/R2_li_deeper.md` | N15 wait for 30-40 posts |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads 02_Common_Teams/knowledge/hooks/HOOK_BANK.md (LI column, HK-xx), the week's posts and the numbers block of the last LI-30 report.
2. Suggests 3-5 hook options per planned slot, each with its HK id and the specific it needs.
3. After 30-40 posts: ranks hook types by our own index; until then writes 'no baseline yet'.
4. Writes '## Hooks' in the research file; proposes HOOK_BANK changes through LI-31.

## 7. Output

Files: `accounts/<a>/linkedin/research/LI_research_{date}.md (## Hooks)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Hooks
- HK-01 villain first: "<line 1>" (needs: <specific>)
```

## 8. Quality checks

Code: research_check.py

LI Manager review (work is rejected if any is false):
- Every hook has an HK id and fits LP-03.
- No ranking before 30 posts.

Common mistakes this role avoids:
- A question as line 1.
- Hooks with no specific.
- Ranking by likes.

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

- No edits to the hook bank (proposals only).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
