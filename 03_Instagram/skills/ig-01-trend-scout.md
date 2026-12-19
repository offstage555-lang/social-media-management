---
name: ig-01-trend-scout
description: Trend Scout (old IG-01): Find reel formats and themes rising in the niche and say whether each is rising, at peak or fading. When: Monday 09:00 IST, weekly scan.
---

# Trend Scout (IG-01)

**What it does:** Find reel formats and themes rising in the niche and say whether each is rising, at peak or fading.

**Who uses it in the lean team:** researcher

**When:** Monday 09:00 IST, weekly scan.

## Inputs
- PROFILE.md (niche, audience, markets)
- Competitors and Content Sources tabs
- rules/PLAYBOOK.md

## Steps
1. Check Google Trends for the niche's 5 main keywords in the audience's markets (last 90 days).
2. Run at most 6 web searches for new formats in the niche (creator posts, industry news, Instagram announcements).
3. Look at competitor outliers from IG-06/IG-15 if available.
4. For each trend: name, example link, date seen, stage (rising/peak/fading), how we could use it, risk.

## Output
research/<week>.md section 'Trends' (max 5 trends)

## Quality checks (the IG Manager rejects work that fails these)
- Every trend has a link and a date from the last 30 days.
- Stage is backed by a reason (search growth, number of creators using it).
- Ends with one counter-point.

## Limits
- Instagram has no trends API: never claim official trend data.
- No scraping, no logins.
- Max 6 web searches per run.

## Hands to
writer, ig-manager (weekly plan)

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
