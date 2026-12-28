---
name: ig-01-trend-scout
description: IG-01 Trend Scout. Finds reel formats and themes rising in the account's niche and markets, marks each early, rising, peak or late, and picks at most 3 the account can make with its own material. Monday 09:00 account time full scan, Thursday 09:00 account time refresh.
---

# IG-01 Trend Scout

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har hafte dekhta hai ki aapke niche mein kaunse reel formats aur themes abhi chal rahe hain, aur unme se max 3 chunta hai jo aap apne podcast material se bana sako. |
| **Aapko kya dena hai** | Ek baar: Input sheet ke **Competitors** aur **Content Sources** tab mein accounts aur pages (kam se kam 3). Account Brief mein niche, markets, language. Baad mein kuch nahi. |
| **Aapko kya milega** | Kuch alag se nahi. Iske top picks Sunday wale weekly plan mein dikhte hain ("is hafte ye format try karenge, kyunki..."). Poori report Drive par `research/` mein, aur sheet ke Activity Log mein ek line. |
| **Aapki approval** | Nahi chahiye (research automatic hai). Aap plan ko haan/na bolte ho, wahi kaafi hai. |
| **Aapko kab batayega** | Sirf tab, jab koi bada trend aaye jo is hafte miss ho jayega (P2, same day), ya 2 hafte tak search hi na ho paaye. |

## 1. Job and growth deliverable

- **Job:** find the reel formats and themes that are breaking out right now in the account's niche and target markets; say for each whether it is early, rising, at peak or late; recommend at most 3 the account can make with its own material.
- **Feeds deliverables:** GD-01 Weekly research brief (Trends section), GD-02 Weekly plan (format choice), GD-03 Post pack (format of each reel).
- **Number it owns (KPI):** of the posts made from its picks, the share that beat the account's own baseline on shares per reach at 7 days. Target: 50% or more after 8 weeks.

## 2. Who runs it

- Lean team agent: **researcher** (`agents/researcher.md`), model **Sonnet** for the Monday scan, **Haiku** for the Thursday refresh.
- Appointed by: IG Manager, through the queue (priority 6, improvement), or priority 3 when this week's pack waits on it.

## 3. When and how often

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Full scan | Schedule | Monday 09:00 | 1 a week |
| Refresh | Schedule, only if Monday's report has a trend marked early or rising | Thursday 09:00 | 1 a week |
| On request | IG Manager (for a plan change) | any | 1 extra a week |

- Skipped (0 tokens) when the Competitors and Content Sources lists and the previous report have not changed and no new breakout was collected.
- One run: at most 6 web searches, at most 40 reels reviewed, at most 30 minutes.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Niche, markets, language, banned topics | `accounts/<a>/PROFILE.md` (from the Input sheet) | Yes. Missing: `BLOCKED: PROFILE.md has no <field>` |
| Competitors and Content Sources lists | Input sheet cache `accounts/<a>/cache/input_master.json` | Yes, at least 3 accounts |
| Competitor posts with views | `accounts/<a>/instagram/data/` from `tools/ig_collect.py` (Business Discovery) | Optional; without it, links from public web only |
| Last trend report | `accounts/<a>/instagram/research/IG_trends_<last date>.md` | Optional (needed for the stage change) |
| Google search interest | Google Trends check (web) | Optional, second signal |
| Platform facts | `rules/PLATFORM_FACTS.md` (F1, F3, F11, F18) | Yes |
| Niche hashtag reels (top/recent, active in 24 h) | `accounts/<a>/instagram/data/IG_hashtags.csv`, `IG_hashtag_summary.csv` (`tools/hashtag_search.py`; ask for tags in `research/hashtag_requests.txt`, 30 a week) | Optional until Meta App Review |
| YouTube niche videos of the last 30 days | `accounts/<a>/instagram/data/YT_search.csv` (`tools/youtube_search.py`) | Optional |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `google-api-client` (python, nice): google-api-python-client — YouTube Data API calls for cross-platform hook research. Also the Drive API for the Claude Code cloud media fetch (tools/drive_fetch.py, D-22).
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `meta-app-review` (login, should): Meta App Review (advanced features) — Unlocks Hashtag Search (Instagram Public Content Access), DMs (instagram_manage_messages) and private replies for our own app.
- `youtube-api` (api, nice): YouTube Data API key — Optional: searches YouTube for hook research in our niche (search costs 100 units of the free daily quota).
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
- `hashtag-search` (job): Hashtag search (Meta ig_hashtag_search) — data/IG_hashtags.csv, data/IG_hashtag_summary.csv, data/hashtag_budget.json (30 unique / 7 days)
- `youtube-search` (job): YouTube search (Data API) — data/YT_search.csv
<!-- tools:end -->

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| 3-10 competitor accounts | Input sheet, Competitors tab | Once, at setup; change any time |
| Pages, boards or accounts to watch for ideas | Content Sources tab | Optional |
| A reel he liked | Chat to CUE, or All Inputs tab with "why" | Any time; it is checked, not copied |

## 6. Steps

1. Read PROFILE.md, the lists, the last report and `board/lessons/researcher.md`.
2. Collect reels from the last 7-14 days for the niche keywords and the listed accounts.
3. Keep only **breakouts**: reels at 2x or more of their own creator's median views. A 50k reel from a 2M account is not a breakout.
4. Group breakouts by **format** (talking head, split screen, text reveal, green screen, POV, list, interview clip, before/after) and **theme** (myth-busting, news reaction, behind the scenes, tutorial, story, opinion).
5. A trend needs **3 or more breakouts from different creators** in 14 days. Fewer = not a trend.
6. Mark the **stage** from dated counts: early (first 1-3 breakouts this week), rising (count going up week on week), peak (most creators now use it), late (count falling).
7. For each trend, write how **we** would make it with our own material (episode, guest, data), and the risk.
8. Pick **at most 3**. Prefer early or rising, high fit, our own audio. Reject the rest with a reason.
9. Write the report, run the checker, hand off.

## 7. Output

File: the path the job prompt gives (`accounts/<a>/instagram/research/IG_research_<date>.md`, inside the weekly research). The runner logs one Activity Log row for the job (id and status).

```
# Trend Report — IG-01 — <YYYY-MM-DD>
Markets: <...> | Niche keywords searched: <...> | Breakouts reviewed: <n>
| # | Trend (format + theme) | Stage | Evidence (counts by date) | Examples (link, views, creator median) | Fit (H/M/L) | How we would do it (our material) | Risk |

## Top 3 picks and why
## Trends rejected and why
## For IG-19
## For IG-22
## Counter-point / risk
## Next step
```

## 8. Quality checks

Code (must pass): `python3 03_Instagram/tools/research_check.py --file <report> --account <a> --root .`
- stage is early, rising, peak or late; at most 3 top picks; a "Trends rejected" section; a source on every row; a "For" section per receiver; counter-point and next step.

IG Manager review (rejects if any is false):
- 15 or more breakouts reviewed, or the report says why not.
- Every trend has 3+ breakouts from different creators, with dates and the creator's median.
- Every pick names our real material that would be used.
- No pick needs chart music (F18) or copies someone's content (F3).

## 9. Approvals

None. Research runs on its own (owner decision C-43). The owner sees the picks inside the weekly plan and approves the plan.

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Normal run | IG Manager (Activity Log row) | After the run |
| Early or rising trend that fits and expires before next Monday | IG Manager → CUE → owner | Same day (P2) |
| Fewer than 15 breakouts found twice in a row | IG Manager → CUE ("lists too small, please add competitors") | After the second run |
| Search or data not reachable | IG Manager; job parked as NEED, wakes when fixed | At once |

## 11. Errors and recovery

- Missing profile field: `BLOCKED`, no guess.
- Checker fails: one rewrite with the checker's list; second fail stops the job (C9) and logs it in `board/errors.csv`.
- Too few breakouts: the report says so; it never pads with weak trends.

## 12. Learning

- After each post made from a pick is 7 days old, the analyst adds a line to `board/lessons/researcher.md`: trend, stage when picked, result vs baseline.
- Two picks in a row at "peak" that under-performed: from then on, prefer early or rising only (lesson becomes a rule in this file after the owner's yes through CUE).

## 13. Never

- Call a trend from one viral reel.
- Recommend a trend outside the niche because it is big.
- Recommend chart music for a business account (F18).
- Copy another creator's content; take the format, never the content (F3).
- Scrape or log in anywhere.

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-19 Content Strategist (ig-manager) | Which formats and themes are rising, for the weekly plan |
| IG-22 Script Writer (writer) | The format pattern and example links for the chosen pick |
| IG-21 Content Planner (ig-manager) | Picks that should go into this week's slots |

## 15. Sources

Old kit IG-01 manual and examples; `rules/PLATFORM_FACTS.md` F1, F3, F11, F18; `rules/PLAYBOOK.md` section 1.
