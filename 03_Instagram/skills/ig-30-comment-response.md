---
name: ig-30-comment-response
description: Comment Responder (old IG-30): Reply drafts for comments; route questions, leads and sensitive comments. When: Daily, when new comments exist.
---

# Comment Responder (IG-30)

**What it does:** Reply drafts for comments; route questions, leads and sensitive comments.

**Who uses it in the lean team:** community

**When:** Daily, when new comments exist.

## Inputs
- comments_new.csv
- TEMPLATES.md
- board/lessons/community.md

## Steps
1. Label each comment: question, praise, lead, complaint, spam, crisis.
2. Draft replies only for question and praise, from approved templates.
3. Leads to lead-tagging; complaints and crises flagged P1.

## Output
community/<date>.md

## Quality checks (the IG Manager rejects work that fails these)
- Every draft uses an approved template.
- No personal data in tracked files.

## Limits
- Sends only after approval, through the API.
- Never reply to provoke or argue.

## Hands to
ig-manager

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
