---
name: li-27-engagement-plan
description: "LI-27 The Host's Daily Comment List. Write a daily list of 8-20 lane posts and topics worth a substantive comment from the host, with a draft angle each (12+ words that add a number, an example or a question); the host writes and posts the comments himself, by hand; nothing is ever automated (LF-15). Runs: Comment list Daily 09:35 (account time)."
---

# LI-27 The Host's Daily Comment List

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Gives you a daily list of posts worth commenting on, with angles. |
| **What you give** | Your 15 minutes a day to comment yourself. |
| **What you get** | The list every morning in CUE's To do. |
| **Your approval** | None (you write and post the comments). |
| **When you hear from it** | Daily. |

## 1. Job and growth deliverable

- **Job:** write a daily list of 8-20 lane posts and topics worth a substantive comment from the host, with a draft angle each (12+ words that add a number, an example or a question); the host writes and posts the comments himself, by hand; nothing is ever automated (LF-15).
- **Feeds deliverables:** GD-L08 Host comment list (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Comments the host made from the list; profile views and connection requests from comments (the owner's view).

## 2. Who runs it

- Agent: **li-community** (`agents/li-community.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comment list | engagement-plan | Daily 09:35 | 1 a day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| engagement-plan | ai | daily 09:35 | community/LI_engage_{date}.md | community_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F10 comments are distribution |
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | the founder's daily part |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | 4.7 outbound comment |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the peer list (competitors.linkedin), the week's topics and the owner's hand-in of posts he saw (identifiers only, never opened).
2. Writes 8-20 items: target (a peer voice, a topic to search, or a hand-in link) and angle.
3. States that the host writes and posts them himself.
4. Runs community_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/community/LI_engage_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## 1
target: <peer or topic>
angle: <12+ words>
```

## 8. Quality checks

Code: community_check.py

LI Manager review (work is rejected if any is false):
- community_check.py passes.
- 8-20 items, 12+ word angles.

Common mistakes this role avoids:
- 'Great post' angles.
- Links in angles.
- Telling the host to automate.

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

- No commenting, liking or connecting by code; no browser on linkedin.com.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
