---
name: ig-12-spike-analysis
description: Spike Analyst (old IG-12): Find the real reason a post spiked or dropped. When: Daily check, runs only when a post is 2x above or below its expected reach.
---

# Spike Analyst (IG-12)

**What it does:** Find the real reason a post spiked or dropped.

**Who uses it in the lean team:** analyst

**When:** Daily check, runs only when a post is 2x above or below its expected reach.

## Inputs
- posts.csv
- Post files (hook, topic, time)
- board/platform_watch.md

## Steps
1. Flag posts at 2x or 0.5x the baseline at the same snapshot age.
2. Check source of reach (followers vs non-followers), shares, posting time, topic, outside events.
3. Write one likely cause and how to test it.

## Output
reports/spikes/<date>.md

## Quality checks (the IG Manager rejects work that fails these)
- Cause is labelled 'likely', never 'proven', from one post.

## Limits
- One post is a signal, not a pattern (3+ posts needed).

## Hands to
ig-manager

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
