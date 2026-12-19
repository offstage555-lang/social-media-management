# Daily Cycle (Instagram) — v1.2

Runs through the honeycomb router: the OS scheduler calls `hive.py tick` every 15 minutes and the jobs below fire at their time (account time zone, `hive/config.json`). While a job is MANUAL it waits in `board/OWNER_DIGEST.md` for the owner's OK (rules/AUTOMATION_LADDER.md). Results go straight to the agents that use them (rules/HONEYCOMB.md); IG-00 is not in the data path.

| Job | Time | Agent | Output goes to |
|---|---|---|---|
| (every tick) | every 15 min | IG-09 collector script `ig_collect.py --due` (no AI): due snapshots, live stories, account daily, competitors on Tue, facts, data gaps | data files for the analysts |
| J01 | 07:30 | the same script once more (safety net) | — |
| J05 | 08:00, 12:00, 16:00, 20:00 | IG-02 news rounds; 20:00 daily brief | IG-19, IG-22 |
| J06 | 08:30 | IG-12 spikes, only if a post at S24 is ≥2× or ≤0.5× baseline | IG-18, IG-19 |
| J07 / J08 | 09:00 / 09:15 | IG-10 reels and IG-11 retention, only if a reel reached S72 | IG-18, IG-19, IG-22 / IG-22, IG-03, VE-00 |
| J09 | 09:30 | IG-13 feed posts and carousels, only if one reached S72 | IG-23, IG-26, IG-18 |
| J03 | 10:00, 18:00 | IG-30 comment reply drafts | owner (locked), IG-32, IG-08 |
| J04 | 10:30, 18:30 | IG-31 DM reply drafts (24 h deadline on top) | owner (locked), IG-32, IG-08 |
| J02 | Sun 20:00 | IG-14 stories of the week (captured live by IG-09) | IG-25, IG-18 |
| J17 / J18 | Tue 10:00 / 10:30 | IG-15 / IG-16 competitor breakouts | IG-03, IG-20, IG-22 / IG-20, IG-23 |

Posts are made by the **slot ledger** (`slots.py`, every tick): each calendar slot runs script → edit/design → cover → caption → SEO → post pack → owner → publish, each step started when the one before is done, with deadlines (C-68).

The steps below describe the same day in words.

## Morning (start of the working day)
1. IG-02 news scan (24 hours) and alert if anything urgent.
2. IG-09's script has already read every post that reached a snapshot overnight (or wrote why it could not, in data/IG_data_gaps.csv).
3. IG-12 checks if any post is above 2x or below 0.5x baseline at S24 and writes a short note if so.
4. IG-30 drafts replies to new comments; IG-31 drafts DM replies with the reply deadline (24-hour window, F8) shown at the top; IG-32 logs and scores leads.
5. The community drafts reach the owner directly as LOCKED items in OWNER_DIGEST.md (one batch). Urgent items (abuse, legal, press, hot leads) are flagged at the top.

## During the day
6. Creation and checks for this week's posts (see WEEKLY_CYCLE).
7. One hour after each post goes live: IG-09 S1 snapshot; IG-30 drafts replies to first comments quickly (early conversation helps the post; replies still need approval unless the owner set standing rules in PROFILE.md for simple thank-you replies).

## End of day
8. The router updates `board/hive_status.md` after every event; IG-00 updates `board/IG_board.md` (post status, blockers, tomorrow's deadlines) from it.
9. IG-29 confirms tomorrow's scheduled posts match the approved versions and the publishing limit is fine (F7).

## Rules for the daily cycle
- DMs older than 20 hours without an approved reply go to the top of the batch (the 24-hour window, F8).
- Comments with a question get an answer draft within the same day.
- Nothing is sent without approval (R5). If the owner is unavailable, drafts wait; they are never sent "to save the window".
