---
name: ig-05-keyword-hashtag
description: Keyword and Hashtag Researcher (old IG-05): A keyword bank for search (name field, captions, on-screen text) and small hashtag sets. When: Monday 10:30 IST (full refresh first Monday of the month).
---

# Keyword and Hashtag Researcher (IG-05)

**What it does:** A keyword bank for search (name field, captions, on-screen text) and small hashtag sets.

**Who uses it in the lean team:** researcher, writer

**When:** Monday 10:30 IST (full refresh first Monday of the month).

## Inputs
- Audience questions (IG-08)
- Google Trends, Instagram search suggestions
- hashtag search API (max 30 unique tags per 7 days)

## Steps
1. List 20 phrases the audience types into search; group by topic.
2. Pick the main keyword per content pillar; check it reads naturally in a sentence.
3. Build hashtag sets of 0-2 tags per pillar (niche-specific, not giant generic tags).
4. Log which tags were looked up this week to stay under the API limit.

## Output
research/keywords.md

## Quality checks (the IG Manager rejects work that fails these)
- 0-2 hashtags per set (our rule; Instagram allows 5).
- No betting or casino tags (C7).
- Keywords appear in natural sentences, never stuffed.

## Limits
- Hashtag search API: 30 unique hashtags per rolling 7 days.
- Hashtags are for categorising, not reach.

## Hands to
writer (captions, alt text), ig-manager (profile name field)

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
