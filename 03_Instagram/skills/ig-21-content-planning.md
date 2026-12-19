---
name: ig-21-content-planning
description: Content Planner (old IG-21): The weekly calendar and one slot-ledger line per post, from script to publish; re-plans missed slots. When: After the plan is approved; Sunday 18:00 IST safety run if no calendar exists.
---

# Content Planner (IG-21)

**What it does:** The weekly calendar and one slot-ledger line per post, from script to publish; re-plans missed slots.

**Who uses it in the lean team:** ig-manager

**When:** After the plan is approved; Sunday 18:00 IST safety run if no calendar exists.

## Inputs
- plan/<week>.md
- Recording schedule
- Best times (IG-28)

## Steps
1. One line per post: date, time (IST), format, topic, script due, recording due, edit due, approval due.
2. Write the owner's recording brief dates into the Owner To-do tab.
3. When a step misses its deadline, move the slot and tell CUE.

## Output
accounts/<a>/calendar/<week>.csv

## Quality checks (the IG Manager rejects work that fails these)
- Every post has an approval deadline at least 24 h before posting.

## Limits
- Nothing is published without the owner's yes, whatever the calendar says.

## Hands to
writer, publisher

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
