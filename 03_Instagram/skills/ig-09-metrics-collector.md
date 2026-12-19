---
name: ig-09-metrics-collector
description: Metrics Collector (Python) (old IG-09): Fetch numbers through the official Graph API. No AI. When: Every 6 hours for facts; post snapshots at 24 h, 72 h, 7 days.
---

# Metrics Collector (Python) (IG-09)

**What it does:** Fetch numbers through the official Graph API. No AI.

**Who uses it in the lean team:** collector (Python); analyst reads its output

**When:** Every 6 hours for facts; post snapshots at 24 h, 72 h, 7 days.

## Inputs
- IG_USER_ID and token from accounts/<a>/.env

## Steps
1. Run `python -m smm.collector` (phase 2).
2. Write account.csv (followers, reach, profile views) and posts.csv (reach, views, saves, shares, follows, watch time, skip rate).
3. Record a reason for every missing number (permission, too few followers, API delay).

## Output
accounts/<a>/data/*.csv

## Quality checks (the IG Manager rejects work that fails these)
- Numbers are never edited by an AI.
- Every snapshot has its timestamp (IST).

## Limits
- Audience data needs 100+ followers.
- Some metrics arrive with a delay of up to 48 h.

## Hands to
analyst

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
