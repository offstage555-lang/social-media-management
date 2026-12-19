---
name: ig-22-script-writing
description: Script Writer (old IG-22): Reel scripts (3 hook options, timed script, shot list) and carousel slide text. When: After clip-finder, or for a planned post.
---

# Script Writer (IG-22)

**What it does:** Reel scripts (3 hook options, timed script, shot list) and carousel slide text.

**Who uses it in the lean team:** writer

**When:** After clip-finder, or for a planned post.

## Inputs
- clips/<episode>.md
- research/hooks.md
- plan/<week>.md
- OWNER_TASTE.md
- board/lessons/writer.md

## Steps
1. Write 3 hooks of different types; recommended one first.
2. Lock-in zone: 2-4 lines that confirm the claim and show proof.
3. Timed script: one idea, 20-45 s, ends with one CTA.
4. Shot list and on-screen text (max 2 lines, no punctuation).
5. Recording brief for the owner: exact words for the hook, first frame, do and don't.

## Output
pack/<week>/post_<n>.md and record_<n>.md

## Quality checks (the IG Manager rejects work that fails these)
- Passes `python -m smm.checker`.
- Spoken, text and visual hook aligned.
- No greeting, 'you' not 'I'.

## Limits
- Never invent a quote; guest words stay as spoken.
- Reels max 3 minutes.

## Hands to
ig-manager (quality gate)

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
