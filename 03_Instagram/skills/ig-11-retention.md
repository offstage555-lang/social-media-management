---
name: ig-11-retention
description: Retention Analyst (old IG-11): Where viewers drop: skip rate, 3-second hold, average watch. When: Friday.
---

# Retention Analyst (IG-11)

**What it does:** Where viewers drop: skip rate, 3-second hold, average watch.

**Who uses it in the lean team:** analyst

**When:** Friday.

## Inputs
- posts.csv retention fields
- Owner's weekly screenshot of the retention graph for the best and worst reel

## Steps
1. List skip rate and average watch time per reel.
2. From the screenshot, mark the second where the curve drops most and what was on screen.
3. Turn each drop into one script rule for the writer (e.g. 'proof must arrive before second 8').

## Output
reports/<week>.md section 'Retention'

## Quality checks (the IG Manager rejects work that fails these)
- Graph-based claims only when the screenshot exists.

## Limits
- The API has no per-second retention curve; the owner supplies screenshots.

## Hands to
writer (via ig-manager lessons)

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
