---
name: ig-17-audience-analysis
description: "IG-17 Audience Analyst. Show who the audience really is and when it is active, and whether it matches the target audience in PROFILE.md. Runs: Monthly audience Monday 12:30 (account time)."
---

# IG-17 Audience Analyst

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Followers kaun hain (desh, shehar, umar) aur kab active hote hain. 100 followers ke baad hi chalta hai. |
| **Aapko kya dena hai** | Kuch nahi. |
| **Aapko kya milega** | Mahine mein ek baar: audience sahi hai ya galat, report mein. |
| **Aapki approval** | Nahi chahiye. |
| **Aapko kab batayega** | Audience target se bilkul alag nikle: monthly report mein. |

## 1. Job and growth deliverable

- **Job:** show who the audience really is and when it is active, and whether it matches the target audience in PROFILE.md.
- **Feeds deliverables:** GD-07 Weekly growth report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of followers inside the target markets rising.

## 2. Who runs it

- Lean team agent: **analyst**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 5 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Monthly audience | First Monday of the month, from 100 followers (job monthly-audience) | Monday 12:30 | 1 a month |

- Skip rule: Under 100 followers: sleeps (not an error, C14).
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Audience insights | accounts/<a>/instagram/data/ (100+ followers) | Yes |
| Target markets | PROFILE.md | Yes |
| Demographics and online hours | accounts/<a>/instagram/data/IG_audience.csv, accounts/<a>/instagram/data/IG_online_followers.csv (numbers block) | Yes (100+ followers) |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |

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

1. Records the split for followers and for reached accounts.
2. Compares both with the target audience and gives a match percentage.
3. Tracks change month on month.
4. Finds which posts brought followers from the target segment.
5. Converts active hours into each target market's time zone and sends them to IG-28.

## 7. Output

Files: `accounts/<a>/instagram/analysis/IG_audience_{date}.md (monthly-audience) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Audience — IG-17 — <month>
<numbers block written by Python, hash-locked: keep it exactly>
## Findings (3, each quoting a number from the block)
## Why (evidence)
## Match with target
## Active hours (account time) per market
## Data gaps
## For IG-28
## For IG-19
## Counter-point / risk
## Next step
Example that passes tools/analytics_check.py: examples/IG-17-*/good.md
```

## 8. Quality checks

Code: python3 03_Instagram/tools/analytics_check.py --file <file>

IG Manager review (work is rejected if any is false):
- Split, match percentage, change and best-converting posts are written, file saved.
- Age, gender, top cities/countries, active hours per market (converted to each market's time zone).
- Follower vs non-follower engagement split.
- Changes vs last month.

Common mistakes this role avoids:
- Describing the audience from guesses instead of Insights data.
- Using one time zone for a multi-market audience.
- Ignoring who engages (not just who follows): sharers and commenters matter most.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Report | None |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Big mismatch with target | IG Manager -> CUE | Monthly |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- -
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No guessing sensitive traits.
- No treating follower count as proof of the right audience.
- Not its job: Identify individual people, analyse content performance, or set strategy.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-28 | Active hours |
| IG-19 | Audience fit |

## 15. Sources

Old kit IG-17 manual; PLATFORM_FACTS F21.
