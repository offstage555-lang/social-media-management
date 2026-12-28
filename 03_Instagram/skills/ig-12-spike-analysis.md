---
name: ig-12-spike-analysis
description: "IG-12 Spike Analyst. Catch sudden rises or falls in reach, views, followers or profile visits, and find what triggered them, so wins can be repeated and problems fixed fast. Runs: Spike check 09:00 (account time)."
---

# IG-12 Spike Analyst

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Koi post achanak 2 guna upar ya aadhe se neeche jaaye to asli wajah dhoondhta hai. |
| **Aapko kya dena hai** | Kuch nahi. Agar aapne us post ko kahin share kiya tha (WhatsApp group, LinkedIn), CUE ko bata dena. |
| **Aapko kya milega** | Spike hone par ek chhota note (daily update mein). |
| **Aapki approval** | Nahi chahiye. |
| **Aapko kab batayega** | Saari posts ek saath gir jaayein (shayad account par restriction): same day (P2). |

## 1. Job and growth deliverable

- **Job:** catch sudden rises or falls in reach, views, followers or profile visits, and find what triggered them, so wins can be repeated and problems fixed fast.
- **Feeds deliverables:** GD-07 Weekly growth report (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Every 2x spike or 0.5x drop explained within 24 h.

## 2. Who runs it

- Lean team agent: **analyst**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 5 (2 for a sudden drop on all posts) (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Spike check | Daily, Python flags first (job spike-check) | 09:00 | 1 a day; AI only if a spike exists |

- Skip rule: No post outside 0.5x-2x of baseline = 0 tokens.
- Limits: Max 3 notes a week.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Metrics | accounts/<a>/instagram/data/IG_metrics.csv | Yes |
| Platform watch | accounts/<a>/instagram/board/platform_watch.md | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Draft check, posted-video decision tree, verdict format |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |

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
| Outside shares he did | Chat to CUE | When asked |

## 6. Steps

1. Sets a normal range for each metric from the last 7 to 14 days.
2. Flags any post or day far above or below that range.
3. For each spike checks: which post, which reach source grew, how long after posting it started, any share or mention by a bigger account, any collab, any news event.
4. Checks if the spike turned into followers and profile visits or only views.
5. Does the same for crashes and checks for posting errors, removed content or possible restrictions.
6. States the trigger, or writes 'unknown' if it cannot be proved.

## 7. Output

Files: `accounts/<a>/instagram/analysis/IG_spike_{date}.md (spike-check) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Spike — IG-12 — <date>
<numbers block written by Python, hash-locked: keep it exactly>
## Findings (3, each quoting a number from the block)
## Why (evidence)
## Likely cause (labelled likely)
## Ruled out
## How to test
## Data gaps
## For IG-10
## For IG Manager
## Counter-point / risk
## Next step
Example that passes tools/analytics_check.py: examples/IG-12-*/good.md
```

## 8. Quality checks

Code: python3 03_Instagram/tools/analytics_check.py --file <file>

IG Manager review (work is rejected if any is false):
- Every flagged spike or crash has a trigger or 'unknown' with reasons, file saved.
- Each spike/crash: post, size vs baseline, which source moved, timing, collab/share/news/boost checked.
- Account Status mentioned when the drop is account-wide.
- One most-likely cause and the evidence; other causes ruled out.

Common mistakes this role avoids:
- Explaining spikes by the last thing changed (often hashtags) without checking the reach source.
- Missing account-level causes: an Account Status limit hits every post at once.
- Calling a trial reel's numbers a normal post's numbers.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Note | None |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| All posts down together | IG Manager -> CUE -> owner (check Account Status in the app) | Same day |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Confirmed causes go to LEARNINGS.md.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No naming a cause without proof.
- No ignoring crashes.
- No alarm over normal variation.
- Not its job: Weekly performance analysis, retention, competitor work, or content advice beyond the spike.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-10 | Cause for the reel report |
| IG Manager | Account-level drops |

## 15. Sources

Old kit IG-12 manual.
