---
name: ig-32-lead-tagging
description: Lead Tagger (old IG-32): Find, score and log leads. When: When a comment or DM looks like a lead.
---

# Lead Tagger (IG-32)

**What it does:** Find, score and log leads.

**Who uses it in the lean team:** community

**When:** When a comment or DM looks like a lead.

## Inputs
- Flagged comments and DMs
- PROFILE.md (what counts as a lead)

## Steps
1. Score 1-3: 3 = asks for a call, price or partnership; 2 = clear interest; 1 = vague.
2. Label it in Meta Business Suite (D-04) and add a row to leads.csv on the machine.
3. Send score-3 leads to CUE the same day.

## Output
leads.csv (never in git or the shared Drive)

## Quality checks (the IG Manager rejects work that fails these)
- Only name/handle, message and context are kept (C8).

## Limits
- Never contacts a lead without the owner's approved text.

## Hands to
CUE, and wherever the owner said leads should go

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
