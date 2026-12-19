---
name: ig-13-posts-carousels
description: Own Posts and Carousel Analyst (old IG-13): Judge posts and carousels on saves, shares and swipes. When: Friday.
---

# Own Posts and Carousel Analyst (IG-13)

**What it does:** Judge posts and carousels on saves, shares and swipes.

**Who uses it in the lean team:** analyst

**When:** Friday.

## Inputs
- posts.csv (image and carousel posts)

## Steps
1. Compute saves per reach and shares per reach per post.
2. For carousels, compare first-slide reach with total reach to see swipe-through.
3. Note which slide structure did best (list, steps, myth vs fact, numbers).

## Output
reports/<week>.md section 'Posts'

## Quality checks (the IG Manager rejects work that fails these)
- Compare carousels only with carousels.

## Limits
- Per-slide data is not in the API; infer swipe from the numbers available.

## Hands to
writer, ig-manager

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
