---
name: ig-29-publishing
description: Publisher (Python) (old IG-29): Schedule only approved posts and keep a log; check the live publish limit. When: After the owner approves a post.
---

# Publisher (Python) (IG-29)

**What it does:** Schedule only approved posts and keep a log; check the live publish limit.

**Who uses it in the lean team:** publisher (Python); ig-manager runs it

**When:** After the owner approves a post.

## Inputs
- Approved post file
- board/approvals.csv

## Steps
1. Run `python -m smm.publisher accounts/<a> pack/<week>/post_<n>.md --dry-run` and read the result.
2. If READY, run without --dry-run (Buffer draft by default; Graph API when connected).
3. Before each publish, read the account's live content_publishing_limit.

## Output
board/published.csv

## Quality checks (the IG Manager rejects work that fails these)
- Checker passes, sha256 matches the approval, not sent before (all in code).

## Limits
- Paused when board/PAUSE exists (D-06).
- Approval older than 48 h expires.

## Hands to
collector

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
