---
name: ig-28-timing
description: Timing Analyst (old IG-28): Best time to post per market and format. When: Monthly; sleeps until the account has 100 followers.
---

# Timing Analyst (IG-28)

**What it does:** Best time to post per market and format.

**Who uses it in the lean team:** analyst

**When:** Monthly; sleeps until the account has 100 followers.

## Inputs
- Audience active hours (IG-17)
- Our posts' first-24-h reach by hour

## Steps
1. Find the 2-3 hours (IST) with the most active followers in target markets.
2. Check against our own results; keep a slot only if the data agrees.
3. Until 100 followers: use the default slots from WORKFLOW.md.

## Output
WORKFLOW.md posting times

## Quality checks (the IG Manager rejects work that fails these)
- Times always in IST.

## Limits
- Timing matters less than content; never delay a ready post for a few points.

## Hands to
ig-manager (calendar)

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
