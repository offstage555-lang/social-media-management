---
name: li-19-polls
description: "LI-19 Polls. Draft at most one poll a month: question 140 characters or fewer, 2-4 options of 30 or fewer, 1/3/7/14 days, why we ask, never a political, health or other sensitive question; sent by the REST fallback or posted by the owner by hand (Postiz has no polls). Runs: Drafts Tuesday 10:05 (account time)."
---

# LI-19 Polls

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts the monthly poll. |
| **What you give** | Nothing (or you post it by hand when the API is not set). |
| **What you get** | One poll a month in the pack. |
| **Your approval** | Your yes in the pack. |
| **When you hear from it** | Monthly. |

## 1. Job and growth deliverable

- **Job:** draft at most one poll a month: question 140 characters or fewer, 2-4 options of 30 or fewer, 1/3/7/14 days, why we ask, never a political, health or other sensitive question; sent by the REST fallback or posted by the owner by hand (Postiz has no polls).
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Votes and comments per poll; the follow-up post that shares the results.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:05 | 1 a month at most |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:05 + first run | scripts/LI_text_{date}_*.md / scripts/LI_doc_{date}_*.md / scripts/LI_page_{date}_*.md / scripts/LI_poll_{date}_*.md | script_check |
| packaging | ai | daily 14:35 | pack/{week}/{date}/post_*.md | pack_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R19, 4.6 |
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | LF-05 poll limits |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `li-member-token` (login, nice): Host member token for the REST fallback — LI_MEMBER_TOKEN (w_member_social from Share on LinkedIn) and LI_MEMBER_URN (urn:li:person:<id>, the OpenID 'sub') for the API fallback sender, polls and host replies; r_member_postAnalytics too if LinkedIn grants it (member post numbers).
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `api-sender` (job): LinkedIn REST API fallback sender — board/li_api_log.csv, board/published.csv (post URNs; only posts routed 'api')
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Writes scripts/LI_poll_<date>_<slug>.md (## Poll, ## Post with why we ask and the promise to share the results).
2. Packaging: Kind poll (route api when polls are 'api', else by hand).
3. Runs script_check.py and pack_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/scripts/LI_poll_{date}_<slug>.md; accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Poll
Question: <question>
- <option>
Duration: 7
```

## 8. Quality checks

Code: script_check.py; pack_check.py

LI Manager review (work is rejected if any is false):
- The checkers pass.
- One poll a month at most.

Common mistakes this role avoids:
- A sensitive question.
- A poll as engagement bait.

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

- No posting.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
