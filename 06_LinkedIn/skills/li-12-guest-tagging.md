---
name: li-12-guest-tagging
description: "LI-12 Guest Tags and Collaborative Posts. List which guests and companies may be tagged (their company Page mention in our copy, a person tag or a Collaborative Post invite by the owner by hand), only after the guest's recorded yes (LQ-guest, exact word), and write the owner's by-hand steps. Runs: Weekly plan Sunday 10:05 (account time)."
---

# LI-12 Guest Tags and Collaborative Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Makes sure guests are tagged only after they agreed. |
| **What you give** | A yes or no for each guest (one word). |
| **What you get** | Owner to-dos for tags and Collaborative Posts. |
| **Your approval** | Your exact word per guest. |
| **When you hear from it** | When a guest is new. |

## 1. Job and growth deliverable

- **Job:** list which guests and companies may be tagged (their company Page mention in our copy, a person tag or a Collaborative Post invite by the owner by hand), only after the guest's recorded yes (LQ-guest, exact word), and write the owner's by-hand steps.
- **Feeds deliverables:** GD-L05 Published posts (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Guest posts with a tag the guest agreed to; zero tags without a recorded yes.

## 2. Who runs it

- Agent: **li-manager** (`agents/li-manager.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly plan | weekly-plan | Sunday 10:05 | 1 a week |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| weekly-plan | ai | Sun 10:05 + first run | plans/LI_plan_{date}.md | plan_check |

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
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 6 mentions and Collaborative Posts |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | CL-51 |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #21 Collaborative Posts |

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

1. Reads the guest card (04_YouTube guest intake), the pack posts with 'Guest consent: pending' and board/li_guest_permissions.csv (Python only).
2. Asks for each pending guest once, through CUE (LQ-guest-<hash>: yes or no).
3. For agreed guests: the company Page mention uses the exact Page name and its organization id (LF-08); a person tag and a Collaborative Post invite are owner steps after publish (no API).
4. Writes the owner's to-dos in the plan.

## 7. Output

Files: `accounts/<a>/linkedin/plans/LI_plan_{date}.md (## Owner to-dos)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Owner to-dos
- Tag <guest> by hand on <post> after it is live (agreed: LQ-guest-<hash>)
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- No mention without the recorded yes.
- Exact Page names.

Common mistakes this role avoids:
- Tagging a person in our text.
- Guessing a Page id.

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

- No tagging or inviting by code.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
