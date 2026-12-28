---
name: yt-25-title-ab
description: "YT-25 Titles and A/B. Write Title A, B (and C) for each long video with different angles (60-70 characters, problem or credential first, no hashtag), for Studio's Test & Compare, and one title per Short. Runs: Packaging Daily 14:30 (account time)."
---

# YT-25 Titles and A/B

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the titles and the A/B options. |
| **What you give** | Run Test & Compare in Studio (desktop). |
| **What you get** | In the upload pack. |
| **Your approval** | Part of the upload approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write Title A, B (and C) for each long video with different angles (60-70 characters, problem or credential first, no hashtag), for Studio's Test & Compare, and one title per Short.
- **Feeds deliverables:** GD-Y03 Daily upload pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** CTR and watch-time share of the winning variant against our median.

## 2. Who runs it

- Agent: **yt-writer** (`agents/yt-writer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:30 | each upload |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| packaging | ai | daily 14:30 | pack/{week}/{date}/post_*.md | pack_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section A titles, 4.1 patterns |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_packaging_b2b.md` | section 4 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the episode promise, keywords, the thumbnail text and the last packaging analysis (For YT-25).
2. Title A: problem or number first; Title B: credential or story; Title C optional: contrarian. Each 1-100 characters, aim 70.
3. Statements over questions (2026 data).
4. No '<' or '>', no hashtags, no greeting.

## 7. Output

Files: `accounts/<a>/youtube/pack/{week}/{date}/post_<n>.md (## Title, ## Title B, ## Title C)`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## Title
## Title B
## Title C
```

## 8. Quality checks

Code: pack_check.py

YT Manager review (work is rejected if any is false):
- pack_check.py passes.
- A and B differ in angle, not one word.

Common mistakes this role avoids:
- Guest name first when the guest is not famous.
- Questions as titles by default.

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
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
