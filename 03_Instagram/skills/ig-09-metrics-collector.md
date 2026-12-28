---
name: ig-09-metrics-collector
description: "IG-09 Metrics Collector (Python). Pull the raw numbers for every post, reel, story and the account into one clean, append-only data file. It collects only; it never interprets. Runs: Facts and snapshots 06:00, 12:00, 18:00, 23:00; Post snapshots as due; Account daily Daily 06:00; Competitors Monday 06:00; Comments and DMs Every hour (account time)."
---

# IG-09 Metrics Collector (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Instagram ki official API se numbers laata hai: followers, reach, views, shares, saves, watch time. Ye AI nahi, sirf Python hai. |
| **Aapko kya dena hai** | Setup ke waqt ek baar: Meta app ka token apne terminal mein (set_secret.py). Har 60 din token refresh (system yaad dilayega). |
| **Aapko kya milega** | Kuch alag se nahi; saare reports inhi numbers se bante hain. Sheet par 'data gaps' dikhte hain agar koi number nahi aaya. |
| **Aapki approval** | Nahi chahiye (sirf padhta hai). |
| **Aapko kab batayega** | Token khatam hone se 7 din pehle, aur token/permission fail hote hi (P1 for collection). |

## 1. Job and growth deliverable

- **Job:** pull the raw numbers for every post, reel, story and the account into one clean, append-only data file. It collects only; it never interprets.
- **Feeds deliverables:** GD-11 Data (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Snapshots on time (target 95%+); every missing number has a reason.

## 2. Who runs it

- Lean team agent: **collector (Python, no AI)**, model **none (0 tokens)**.
- Appointed by: IG Manager, through the queue, priority 5 (2 when a post snapshot is due) (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Facts and snapshots | Schedule (job collect-facts) | 06:00, 12:00, 18:00, 23:00 | 4 a day |
| Post snapshots | Each post at 1 h, 24 h, 72 h, 7 d, 28 d, read in the next collect | as due | as due |
| Account daily | First collect of the day | Daily 06:00 | 1 a day |
| Competitors | Monday's first collect, before research | Monday 06:00 | 1 a week |
| Comments and DMs | Hourly (job community-collect, tools/community_collect.py) | Every hour | 24 a day |

- Skip rule: Nothing due = no call.
- Limits: Within Graph API rate limits; competitors max 10.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| IG_USER_ID, IG_ACCESS_TOKEN, host, version | accounts/<a>/.env | Yes |
| Published posts list | accounts/<a>/instagram/board/published.csv (the runner; Postiz states) | Yes |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `python` (system, must): Python 3.10+ — Runs the runner, collectors, checkers and every Python job.
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
- `token-refresh` (job): Meta token refresh — accounts/<a>/.env IG_ACCESS_TOKEN (atomic, 0600), board/token.json (real expiry from debug_token)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Meta token (hidden input, own terminal) | python3 01_Main_Manager/setup/set_secret.py --account <a> | Setup; again only if the weekly refresh fails (CUE says so 7 days before) |
| Weekly Account Status check and retention-graph screenshots of best and worst reel (no API) | Instagram app -> Drive INPUT/03_PHOTO | Friday |

## 6. Steps

1. Read the token and IDs from accounts/<a>/.env (never print them).
2. Every 6 hours: write facts (followers, posts, stories, new comments) used to wake or skip jobs.
3. For each published post: take snapshots at 1 h, 24 h, 72 h, 7 days and 28 days.
4. Daily 06:00 account time: account numbers for yesterday; stories within their 24 h window.
5. Monday 07:00 account time: competitors through Business Discovery (public Business/Creator accounts only).
6. Write every missing number with its reason to gaps.csv; never write 0 for missing.
7. Check the live publish limit when the publisher asks.

## 7. Output

Files: `accounts/<a>/instagram/data/IG_metrics.csv, IG_account_daily.csv, IG_stories.csv, IG_competitors.csv, IG_data_gaps.csv, accounts/<a>/instagram/hive/facts.json (tools/ig_collect.py)`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
IG_metrics.csv: post_id, format, published_at, snapshot (S1/S24/S72/S7/S28), reach, views, likes, comments, shares, saves, follows, avg_watch_s, skip_rate, collected_at
gaps.csv: date, what, reason
```

## 8. Quality checks

Code: python3 03_Instagram/tools/ig_collect.py --account <a> --due (tests: tests/tools/test_collect.py)

IG Manager review (work is rejected if any is false):
- Every live post has its due snapshot, no unexplained blanks, file saved.
- Every row has date-time (account tz), post ID, format, snapshot, source.
- All METRICS_DICTIONARY columns present; missing marked 'not available'.
- Boosted posts flagged; crossposted views split.
- No analysis or opinions in the file.

Common mistakes this role avoids:
- Mixing snapshots: a 1-day and a 7-day number in one column ruins every analysis after it.
- Filling missing values with 0: write 'not available'.
- Using deprecated metric names (impressions, plays).
- Mixing organic and boosted numbers.
- Printing or saving the access token in logs.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Collection | None (read-only) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Token or permission error | IG Manager -> CUE -> owner (setup step) | Same hour |
| Token expires in 7 days | CUE reminder | 7 days before |
| Same gap 3 days running | IG Manager | Once |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- No AI learning; gaps are reviewed in the weekly upskill.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No rounding or editing numbers.
- No estimating missing data.
- No deleting old rows.
- No changing metric definitions without IG-00's approval.
- Not its job: Analyse, comment on, rank or recommend anything.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| Analyst (IG-10 to IG-18, IG-28) | CSV files |
| IG Manager | facts.json (followers, posts, comments) to wake or skip jobs |

## 15. Sources

tools/ig_collect.py; METRICS_DICTIONARY; PLATFORM_FACTS F19-F21.
