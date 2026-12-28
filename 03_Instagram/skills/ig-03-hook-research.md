---
name: ig-03-hook-research
description: "IG-03 Hook Researcher. Build and keep a bank of proven opening hooks so every reel grabs attention in the first 3 seconds. Runs: Hook bank update Monday 09:00 (job research-weekly); On request any (account time)."
---

# IG-03 Hook Researcher

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Pehle 3 second ke saabit (proven) hooks ki bank banata hai aur hamare hooks ko score deta hai. |
| **Aapko kya dena hai** | Kuch nahi. Aapko koi hook pasand aaye to chat mein CUE ko bhej do. |
| **Aapko kya milega** | Kuch alag se nahi. Iska asar aapke recording brief ke hook mein dikhta hai. |
| **Aapki approval** | Nahi chahiye. |
| **Aapko kab batayega** | Kabhi alag se nahi, sirf Monday brief mein ek line. |

## 1. Job and growth deliverable

- **Job:** build and keep a bank of proven opening hooks so every reel grabs attention in the first 3 seconds.
- **Feeds deliverables:** GD-01 Weekly research brief, GD-03 Weekly post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Median skip rate of reels using bank hooks vs new hooks (target: bank hooks lower).

## 2. Who runs it

- Lean team agent: **researcher (bank); clip-finder and writer read it**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 6 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Hook bank update | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| On request | New series planned (manual: the IG Manager asks CUE) | any | 1 extra a week |

- Skip rule: No new reels from us or competitors since last Monday = 0 tokens.
- Limits: Max 30 reels reviewed, 10 new hooks a week.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Our reels with 3-second hold and skip rate | accounts/<a>/instagram/data/IG_metrics.csv | Yes (after first posts) |
| Competitor outlier reels | accounts/<a>/instagram/research/IG_research_<latest date>.md (Competitor Log block, IG-06) | Optional (missing on a new account: say so) |
| Hook results | accounts/<a>/instagram/knowledge/hook_results.csv | Optional |
| YouTube search results (titles, views) | accounts/<a>/instagram/data/YT_search.csv (tools/youtube_search.py) | Optional |
| Hashtag top/recent media (captions as hooks) | accounts/<a>/instagram/data/IG_hashtags.csv (tools/hashtag_search.py) | When Meta App Review is done |
| Our reels' first 3 seconds and transcripts | accounts/<a>/instagram/media/<id>/frames/t00..t03.jpg, transcript.txt (tools/media_frames.py) | Optional |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | Retention rules by zone (RR-xx) |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip choice, in/out points, packaging (CL-xx) |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, must): faster-whisper — Transcripts with timestamps: new episodes (clip-finder) and our published reels (auditor).
- `whisper-model` (python, should): Whisper model (small) — Downloads the speech model once so the first hourly run does not stall.
- `google-api-client` (python, nice): google-api-python-client — YouTube Data API calls for cross-platform hook research. Also the Drive API for the Claude Code cloud media fetch (tools/drive_fetch.py, D-22).
- `drive-folders` (login, must): Drive INPUT folders — Tells the system where INPUT/01_VIDEO, 02_EDITED and 03_PHOTO are on this machine (D-16, D-21: finished clips from the owner's own model land in 02_EDITED; Postiz gets the file uploaded, no public link needed).
- `youtube-api` (api, nice): YouTube Data API key — Optional: searches YouTube for hook research in our niche (search costs 100 units of the free daily quota).
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
- `hashtag-search` (job): Hashtag search (Meta ig_hashtag_search) — data/IG_hashtags.csv, data/IG_hashtag_summary.csv, data/hashtag_budget.json (30 unique / 7 days)
- `youtube-search` (job): YouTube search (Data API) — data/YT_search.csv
- `transcribe` (job): Episode transcripts — episodes/<video>/transcript.txt (word-level end times)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| A hook or reel he liked | Chat to CUE or All Inputs tab | Any time |

## 6. Steps

1. Collects the top 30 reels and notes views, date and account size.
2. Starts from the shared HOOK_BANK and scores new hooks against its 'when it backfires' column; new patterns get a new HK ID.
3. Writes down the exact spoken line and on-screen text of the first 3 seconds.
4. Tags each hook with one of the 10 IG-22 archetypes (MISTAKE, NUMBER, CONTRARIAN, QUESTION, INSIDER, PREDICTION, MYTH, CALLOUT, STORY, PROOF; HOOK_BANK.md archetype table).
5. Notes the visual opener: face close-up, text only, action shot, unusual setting.
6. Removes duplicates and hooks older than 60 days.
7. Writes 10 adapted hooks for the account's niche and voice, one per proven pattern.

## 7. Output

Files: `accounts/<a>/instagram/research/IG_research_{date}.md (research-weekly); accounts/<a>/instagram/clips/{episode}.md (clips) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Hook Bank — IG-03 — <date>
| # | Hook (<=12 words) | Type (archetype) | Source link | Proof (views vs median, skip rate) | Our version |
## Our last 10 hooks scored (delay, confusion, irrelevance, disinterest)
## For IG-22
## Counter-point / risk
## Next step
Example that passes tools/research_check.py: examples/IG-03-*/good.md. In the weekly combined file (research-weekly) this whole layout is one block, starting at its own '# <Type> — IG-03 — <date>' title.
```

## 8. Quality checks

Code: python3 03_Instagram/tools/research_check.py --file <file> --account <a> --root .

IG Manager review (work is rejected if any is false):
- At least 20 hooks logged, at least 6 of the 10 archetypes covered, 10 adapted hooks written, file saved.
- 20+ hooks logged with source link, views and creator baseline.
- At least 6 of the 10 archetypes covered; each has a visual opener noted.
- 10 adapted hooks in our voice, each ≤ 12 words.
- Last week's own hooks scored with IG-11 skip rate; bank updated (keep / retire).

Common mistakes this role avoids:
- Collecting hooks without the visual opener: the first frame matters as much as the words.
- Hooks that promise more than the content delivers: viewers leave, watch time drops, and trust falls.
- Copying a hook word for word: adapt the pattern, not the sentence.
- Never closing the loop: hooks must be scored with IG-11's skip-rate data and retired when they stop working.
- Long hooks: more than 12 words cannot be read or said in 3 seconds.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Hook bank | None |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Fewer than 5 proven hooks found | IG Manager (Monday brief) | Monday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads hook_results.csv; archetypes with the lowest median skip rate move to the top of the bank after 3+ posts each.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No copying a hook word for word into the adapted version.
- No hooks without a source.
- No guessed view numbers.
- No hooks that promise what the content cannot deliver.
- Not its job: Write full scripts, pick topics, design covers, choose audio or post.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-22 | Hook bank and our hook scores |
| Clip Finder | Hook types to look for in transcripts |

## 15. Sources

Old kit IG-03 manual; Kallaway hook training; PLAYBOOK section 2.
