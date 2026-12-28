---
name: ig-16-competitor-posts
description: "IG-16 Competitor Posts Analyst. Find which competitor feed posts and carousels outperform that competitor's normal level and why. Runs: Outlier analysis Monday 12:00 (account time)."
---

# IG-16 Competitor Posts Analyst

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Competitors ke carousel/image posts jo 2 guna chale. |
| **Aapko kya dena hai** | Kuch nahi. |
| **Aapko kya milega** | Monday brief mein ek carousel idea. |
| **Aapki approval** | Nahi chahiye. |
| **Aapko kab batayega** | Monday brief mein. |

## 1. Job and growth deliverable

- **Job:** find which competitor feed posts and carousels outperform that competitor's normal level and why.
- **Feeds deliverables:** GD-01 Weekly research brief (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Carousel ideas from outliers used and winning.

## 2. Who runs it

- Lean team agent: **analyst**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 6 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Outlier analysis | After Monday research (job competitor-analysis) | Monday 12:00 | 1 a week |

- Skip rule: No competitor post at 2x+ = 0 tokens.
- Limits: Max 5 outliers.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Competitor log | accounts/<a>/instagram/research/IG_research_<latest date>.md (Competitor Log block) and accounts/<a>/instagram/data/IG_competitors.csv | Optional (missing on a new account: say so) |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `numbers` (job): Analytics numbers blocks — the hash-locked numbers block at the top of each analyst report
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| None | - | - |

## 6. Steps

1. Sets each competitor's median likes plus comments per post.
2. Marks posts at 2x or more as breakouts and 0.5x or less as flops.
3. For breakouts notes cover headline, slide count, design style, topic, caption length and CTA.
4. Compares breakouts with flops to find what made the difference.
5. Reads the comments of breakouts to see why people reacted.
6. Lists 3 patterns with links and one 'do not copy' note.

## 7. Output

Files: `accounts/<a>/instagram/analysis/IG_competitors_{date}.md (competitor-analysis) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Competitor Posts — IG-16 — <week>
<numbers block written by Python, hash-locked: keep it exactly>
## Findings (3, each quoting a number from the block)
## Why (evidence)
| Account | Post link | Likes/comments vs median | Slides | Slide 1 headline | Our version |
## Data gaps
## For IG-22
## For IG-23
## Counter-point / risk
## Next step
Example that passes tools/analytics_check.py: examples/IG-16-*/good.md
```

## 8. Quality checks

Code: python3 03_Instagram/tools/analytics_check.py --file <file>

IG Manager review (work is rejected if any is false):
- Every competitor covered, 3 patterns with links, file saved.
- Each competitor's posts indexed against their own median.
- Outliers broken down: cover, slide count, structure, topic, CTA.

Common mistakes this role avoids:
- Measuring carousels by likes only when comments and saves (where visible) say more.
- Missing design patterns (slide count, text density, cover style).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Report | None |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Not enough data | Marked | Monday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- As IG-15.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No invented save or share numbers.
- No recommending copying a competitor's design.
- Not its job: Reels, our own posts, design or strategy.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-22 | Carousel ideas |
| IG-23 | Design patterns |

## 15. Sources

Old kit IG-16 manual.
