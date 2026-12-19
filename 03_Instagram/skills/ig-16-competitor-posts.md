---
name: ig-16-competitor-posts
description: Competitor Posts Analyst (old IG-16): Competitor posts and carousels that did 2x their own median. When: Weekly after IG-06.
---

# Competitor Posts Analyst (IG-16)

**What it does:** Competitor posts and carousels that did 2x their own median.

**Who uses it in the lean team:** analyst, researcher

**When:** Weekly after IG-06.

## Inputs
- research/competitors/<week>.md

## Steps
1. Same as competitor-reels for image and carousel posts.
2. Note slide count, structure and first-slide headline.

## Output
research/competitors/<week>.md section 'Post outliers'

## Quality checks (the IG Manager rejects work that fails these)
- Median from at least 10 posts.

## Limits
- Likes and comments only are public; saves and shares are not.

## Hands to
writer

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
