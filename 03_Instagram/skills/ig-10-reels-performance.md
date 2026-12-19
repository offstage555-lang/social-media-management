---
name: ig-10-reels-performance
description: Own Reels Performance Analyst (old IG-10): Compare our reels with our own baseline on sends, watch time and likes per reach. When: Friday, only if new numbers exist.
---

# Own Reels Performance Analyst (IG-10)

**What it does:** Compare our reels with our own baseline on sends, watch time and likes per reach.

**Who uses it in the lean team:** analyst

**When:** Friday, only if new numbers exist.

## Inputs
- posts.csv (7-day snapshots)

## Steps
1. Compute per reel: shares per reach, follows per 1,000 reach, average watch time, likes per reach.
2. Compare with the median of our last 10 reels (baseline).
3. Name the best and worst reel and what was different (hook type, topic, length, format).

## Output
reports/<week>.md section 'Reels'

## Quality checks (the IG Manager rejects work that fails these)
- Same snapshot age for every comparison.
- Fewer than 10 reels: 'no baseline yet'.

## Limits
- Shares per reach is our proxy for sends per reach.

## Hands to
ig-manager

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
