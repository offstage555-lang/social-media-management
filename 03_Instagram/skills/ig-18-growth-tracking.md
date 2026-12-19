---
name: ig-18-growth-tracking
description: Growth Tracker (old IG-18): Goal versus actual, the gap, and the pace needed. When: Friday and Sunday.
---

# Growth Tracker (IG-18)

**What it does:** Goal versus actual, the gap, and the pace needed.

**Who uses it in the lean team:** analyst, ig-manager

**When:** Friday and Sunday.

## Inputs
- MILESTONES.md (90-day goal from the sheet)
- account.csv

## Steps
1. Current number vs milestone; weekly growth rate.
2. Weeks left and the rate needed to hit the goal.
3. Mark on track / at risk / missed and name the biggest lever.

## Output
MILESTONES.md status lines; reports/<week>.md section 'Growth'

## Quality checks (the IG Manager rejects work that fails these)
- Goal must exist; if empty, ask CUE once (D-11).

## Limits
- Small accounts grow about 8% a month on average; flag unrealistic goals with data.

## Hands to
ig-manager, CUE

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
