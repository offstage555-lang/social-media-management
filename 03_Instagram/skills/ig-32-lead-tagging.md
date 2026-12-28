---
name: ig-32-lead-tagging
description: "IG-32 Lead Tagger. Find the people in comments and DMs who could become clients, partners, sponsors or guests, score them and log them so nobody is missed. Runs: Lead pass 10:00 and 18:00 (account time)."
---

# IG-32 Lead Tagger

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Comments aur DMs mein se leads pehchanta hai, 1-3 score deta hai, Meta Business Suite mein label lagata hai aur aapki batayi jagah bhejta hai. |
| **Aapko kya dena hai** | Ek baar: lead kise maana jaaye (Account Brief), aur leads kahan bhejni hain (Business Suite ke alawa: email, sheet, CRM). |
| **Aapko kya milega** | Score 3 lead: turant alert (CUE). Baaki: daily update mein ginti. |
| **Aapki approval** | Lead ko koi bhi message bhejne par aapki haan. |
| **Aapko kab batayega** | Score 3: 1 ghante ke andar. |

## 1. Job and growth deliverable

- **Job:** find the people in comments and DMs who could become clients, partners, sponsors or guests, score them and log them so nobody is missed.
- **Feeds deliverables:** GD-06 Community replies and leads (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** 100% of leads logged and passed on; score-3 leads to the owner within 1 hour.

## 2. Who runs it

- Lean team agent: **community**, model **haiku**.
- Appointed by: IG Manager, through the queue, priority 2 for score 3, else 4 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Lead pass | Inside the comments and dms jobs | 10:00 and 18:00 | as needed |

- Skip rule: No lead flagged = 0 tokens.
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Flagged comments and DMs | accounts/<a>/instagram/community/IG_*-drafts_*.md items with 'label: lead' or 'flag: lead' | Yes |
| What counts as a lead | PROFILE.md | Yes |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Lead definition, where leads go | Account Brief | Once |
| Approve any message to a lead | Chat with CUE (smm.approve; Telegram bot later) | Each time |

## 6. Steps

1. Checks each flagged message against the lead definition.
2. Scores each lead: hot (clear need and contact intent), warm (interest), cold (light signal).
3. Logs handle, source post, short summary, lead type, score, suggested next step and date.
4. Removes duplicates and updates existing leads instead of adding them twice.
5. Sends hot leads to IG-00 the same day.
6. A message to a lead is drafted as a reply block (IG-30/31 format) and goes out only after the owner's yes, through tools/community_send.py (D-18).

## 7. Output

Files: `accounts/<a>/instagram/community/IG_comment-drafts_{date}_{time}.md (comments); accounts/<a>/instagram/community/IG_dm-drafts_{date}_{time}.md (dms) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
date, source (comment/DM), thread_id, score (1-3), reason, label_set (yes/no), sent_to, status
```

## 8. Quality checks

Code: Only handle, message and context stored (C8); score 1-3 present

IG Manager review (work is rejected if any is false):
- Every flagged message is checked, scored and logged.
- Each lead: handle, source post/DM, need, score 1-3 (3 = hot) with reason, next step, owner.
- Hot leads flagged to IG-00 the same day.
- No phone/email unless shared for business.

Common mistakes this role avoids:
- Storing more personal data than needed (C8).
- Scoring leads on feeling: use the scoring rules.
- Letting hot leads wait a day.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Message to a lead | Owner yes in chat for that exact text; sent through the Meta API like any reply (D-18) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Score 3 | CUE -> owner | Within 1 hour |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Which lead sources converted (owner marks status) improves scoring.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No marking everyone as a lead.
- No collecting personal data beyond what is needed.
- No sharing the lead list outside the team.
- Not its job: Contact leads, write replies, or decide prices.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| CUE | Hot leads |
| Owner's chosen place | Lead rows (D-04) |

## 15. Sources

Old kit IG-32 manual; decision D-04.
