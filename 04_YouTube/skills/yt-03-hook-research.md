---
name: yt-03-hook-research
description: "YT-03 Hook and Cold-open Research. Find the cold opens and Shorts hooks that hold viewers in our niche, with IDs from the hook bank, for the interview script and the Shorts. Runs: Weekly research Monday 09:30; Cold open for an interview When a guest is researched; Shorts hooks Tuesday 10:30 (account time)."
---

# YT-03 Hook and Cold-open Research

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Finds the first 30 seconds that keep people watching. |
| **What you give** | Nothing. |
| **What you get** | Hook options in the research and in every script. |
| **Your approval** | Part of the script and upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** find the cold opens and Shorts hooks that hold viewers in our niche, with IDs from the hook bank, for the interview script and the Shorts.
- **Feeds deliverables:** GD-Y01 Weekly research brief, GD-Y04 Guest interview pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Retention at 0:30 of long videos against our own median; Shorts viewed-rate (target 70%+).

## 2. Who runs it

- Agent: **yt-researcher** (`agents/yt-researcher.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly research | research-weekly | Monday 09:30 | 1 a week |
| Cold open for an interview | interview-script | When a guest is researched | 1 per guest |
| Shorts hooks | scripts | Tuesday 10:30 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| research-weekly | ai | Mon 09:30 + first run | research/YT_research_{date}.md | research_check |
| interview-script | ai | every 1 h | scripts/YT_interview_{date}_*.md / scripts/YT_interview_{date}-r2_*.md / scripts/YT_record_{date}_*.md | script_check |
| clips | ai | new transcript | clips/{episode}.md | script_check |
| scripts | ai | Tue 10:30 + first run | scripts/YT_short_{date}_*.md / scripts/YT_community_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | hook IDs |
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section C hooks |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/C8_longform.md` | long-form good and bad |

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

1. Reads HOOK_BANK.md (HK-08 to HK-10 for long-form cold opens) and the last 4 weeks of our retention numbers.
2. Picks 3 cold-open patterns for this week with an example each (URL and time) and our own result when we have one.
3. For an interview: proposes the guest's strongest line from the research as the cold open (guest speaking by 0:10).
4. For Shorts: 3 hook options of 3-12 words, the payoff named in the hook.

## 7. Output

Files: `accounts/<a>/youtube/research/YT_research_{date}.md (## Hooks)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Hooks
- HK-08 <pattern>: <example URL and time>
```

## 8. Quality checks

Code: research_check.py; script_check.py

YT Manager review (work is rejected if any is false):
- Every hook has an HK-ID or 'own'.
- Cold opens are 30 s or less, no greeting, no subscribe ask.
- Shorts hooks 3-12 words.

Common mistakes this role avoids:
- 'Welcome back to the show' openings.
- Hooks that promise what the episode never pays.
- The same cold-open pattern every week (no test).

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

- No clickbait without a payoff.
- No words put in a guest's mouth.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
