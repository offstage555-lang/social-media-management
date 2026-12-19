---
name: ig-06-competitor-research
description: Competitor Content Researcher (old IG-06): What competitors post, what changed, and where the gap is. When: Monday 09:30 IST.
---

# Competitor Content Researcher (IG-06)

**What it does:** What competitors post, what changed, and where the gap is.

**Who uses it in the lean team:** researcher

**When:** Monday 09:30 IST.

## Inputs
- Competitors tab (fixed list)
- Business Discovery API (public Business/Creator accounts)
- Last week's competitor file

## Steps
1. For each competitor: posts in the last 7 days, formats, topics, posting rhythm.
2. Mark outliers: posts at 3x or more of that account's own median.
3. Compare with last week: new series, new format, new topic.
4. Write the gap: topics our audience asks about that nobody covers well.

## Output
research/competitors/<week>.md

## Quality checks (the IG Manager rejects work that fails these)
- Numbers come from the API with the date fetched.
- Gaps are tied to audience questions, not guesses.

## Limits
- Business Discovery works only for public Business/Creator accounts.
- Competitor list changes only when the owner changes it.

## Hands to
ig-manager (strategy), writer

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
