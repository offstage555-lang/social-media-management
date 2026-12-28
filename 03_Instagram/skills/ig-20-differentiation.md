---
name: ig-20-differentiation
description: "IG-20 Differentiation Strategist. Make the account stand out: find the angle, voice, format and look that nobody else in the niche owns, so the content is recognisable and worth following. Runs: Angle check Sunday 10:00; New series check on event (account time)."
---

# IG-20 Differentiation Strategist

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har topic par check: competitors ne kya pehle bola, aur hamara angle alag kya hai. |
| **Aapko kya dena hai** | Kuch nahi. |
| **Aapko kya milega** | Plan mein har topic ke saath ek line: 'hum alag kyun'. |
| **Aapki approval** | Plan ke saath hi. |
| **Aapko kab batayega** | Plan mein. |

## 1. Job and growth deliverable

- **Job:** make the account stand out: find the angle, voice, format and look that nobody else in the niche owns, so the content is recognisable and worth following.
- **Feeds deliverables:** GD-02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** No planned topic without a 'why ours is different' line.

## 2. Who runs it

- Lean team agent: **ig-manager**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Angle check | Inside the weekly-plan job | Sunday 10:00 | 1 a week |
| New series check | Owner or IG-19 plans a series (manual: the IG Manager runs it inside the next plan) | on event | - |

- Skip rule: -
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Plan draft | accounts/<a>/instagram/plans/ | Yes |
| Competitor log | accounts/<a>/instagram/research/IG_research_<latest date>.md (Competitor Log block) | Optional (missing on a new account: say so) |
| What makes us different | PROFILE.md | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |
| `02_Common_Teams/knowledge/retention/STRATEGIST_PLAYBOOK.md` | How to judge GOOD/BAD, B2B topic choice, weekly strategist routine |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |
| `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | What the owner likes and rejects |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| None | - | - |

## 6. Steps

1. Builds a 'sameness map': the topics, hooks, formats and visual styles that every competitor uses.
2. Lists the account's unfair advantages: what it can do that others cannot.
3. Finds white space where audience demand (IG-08) meets no competitor supply (IG-06).
4. Proposes 3 unique angles. For each: what is different, why the audience will care, the proof of demand, how to make it, and the risk.
5. Writes a 'do not do' list of clichés everyone in the niche uses.
6. Defines signature elements: a recurring opener, visual style, series name or format that makes our content recognisable in one second.

## 7. Output

Files: `The Angle column of accounts/<a>/instagram/plans/IG_plan_<date>.md (weekly-plan)`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
Per topic: what competitors said / our angle (data, guest, story, contrarian) / keep or drop
```

## 8. Quality checks

Code: Every kept topic has an angle line (IG Manager)

IG Manager review (work is rejected if any is false):
- 3 evidence-backed angles, a do-not-do list and signature elements are saved and approved by IG-00.
- Angle stated in one sentence plus 3 proof points we really have.
- For each planned topic: what competitors say vs what we say.
- Phrases and visuals that make us recognisable.

Common mistakes this role avoids:
- An angle that is only a slogan: it must change what we say or show.
- Being different in ways the audience does not care about.
- Claiming expertise the account cannot prove.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Angles | With the plan |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Topic with no possible angle | Dropped, IG-19 told | Sunday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Angles that won are kept in LEARNINGS.md.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No 'be different' for its own sake when the audience does not want it.
- No copying a competitor's signature look.
- No angles the account cannot deliver every week.
- Not its job: Plan the calendar, write scripts, design, or set the pillars.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-19 | Angles |
| IG-22 | Angle per script |

## 15. Sources

Old kit IG-20 manual; constitution C11.
