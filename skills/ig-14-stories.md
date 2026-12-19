---
name: ig-14-stories
description: Own Stories Analyst (old IG-14): Where people leave stories, replies, taps. When: Weekly, only if stories were posted.
---

# Own Stories Analyst (IG-14)

**What it does:** Where people leave stories, replies, taps.

**Who uses it in the lean team:** analyst

**When:** Weekly, only if stories were posted.

## Inputs
- Story insights (available for 24 h, collector stores them)

## Steps
1. Per story: reach, exits, taps forward/back, replies.
2. Find the frame where most people exit.
3. Suggest one change for next week's stories.

## Output
reports/<week>.md section 'Stories'

## Quality checks (the IG Manager rejects work that fails these)
- Story data must be collected within 24 h, or it is marked missing.

## Limits
- Stories keep followers close; they do not bring new people.

## Hands to
ig-manager

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
