---
name: ig-29-publishing
description: IG-29 Publisher (Python). Schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log. Runs: Publish At the calendar slot (IST).
---

# IG-29 Publisher (Python)

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Aapke approve kiye post ko Buffer mein schedule karta hai, aur Buffer calendar ke time par khud post kar deta hai. Log rakhta hai. Ye Python hai, AI nahi. |
| **Aapko kya dena hai** | Setup par ek baar: Buffer API key apne terminal mein, aur Buffer ki queue ke time calendar ke time (IST) par set. Har post par: sirf aapki haan. |
| **Aapko kya milega** | Post live hone ka link sheet ke Activity Log mein. |
| **Aapki approval** | **Har post par sirf aapki haan** (exact version). Uske baad schedule aur post system khud karega, aapko publish nahi dabana (D-14). |
| **Aapko kab batayega** | Publish fail ho: same hour. Approval 48 ghante purani: expire. |

## 1. Job and growth deliverable

- **Job:** schedule only approved posts, in the right slot, with every element correct, and keep an exact publish log.
- **Feeds deliverables:** GD-05 Published posts and log (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** 100% of published posts match the approved version; 0 posts without approval.

## 2. Who runs it

- Lean team agent: **publisher (Python); ig-manager starts it**, model **none (0 tokens)**.
- Appointed by: IG Manager, through the queue, priority 2 (see `agents/ig-manager.md` section 2).

## 3. When and how often (IST)

| Run | Trigger | Time (IST) | Max |
| --- | --- | --- | --- |
| Publish | Owner approval recorded | At the calendar slot | per post |

- Skip rule: No approved post due = nothing runs.
- Limits: Live publish limit checked before each post; board/PAUSE stops everything.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Approved post + approvals ledger | accounts/<a>/instagram/board/approvals.csv | Yes |
| Media links | Drive | Yes |
| Buffer key or Meta token | accounts/<a>/.env | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `03_Instagram/rules/PLATFORM_FACTS.md` | Verified platform facts (F-xx) |

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Approval of each post | Sheet (pack list) | Thursday onwards |
| Buffer key (hidden input) | set_secret.py | Setup |

## 6. Steps

1. Check the post passed the checker and the post pack check, and that the owner approved this exact file version (sha256).
2. Check file specs: ratio, length (reel 180 s or less), size, cover attached.
3. Check caption, hashtags, alt text, tags and location match the approved file exactly.
4. Check board/PAUSE does not exist and the live publish limit has room.
5. Add the approved version to the Buffer queue (default, D-14); Buffer posts it at the calendar slot. The owner does not press publish.
6. Record the live link and time in the publish log and start IG-09's snapshots.

## 7. Output

Files: `accounts/<a>/instagram/logs/IG_publish-log.csv`. Each output is copied to Drive and gets one Activity Log row in the Input Master sheet.

```
date, time_ist, format, slug, live_link, approval_sha256, status
```

## 8. Quality checks

Code: smm.publisher.prepare: checker pass + sha256 approval + not sent before; tools/buffer_publish.py

IG Manager review (work is rejected if any is false):
- Every approved item is scheduled, verified in preview, published and logged.
- Approval record matches file versions exactly.
- post pack check PASS present; labels and collab set; alt text and location set.
- Publishing limit checked; time from IG-28.
- After publish: post ID and link logged; IG-09 1-hour snapshot created.

Common mistakes this role avoids:
- Scheduling a version that differs from the approved one (R6).
- Missing labels (paid partnership, AI disclosure) or collab invites.
- Hitting the publishing limit or retrying failures in a loop.
- Publishing without checking the link in bio / story link works.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each post | Owner yes for the exact file version; then the system schedules and posts (D-14) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Publish failed | IG Manager -> CUE | Same hour |
| Approval older than 48 h | Expired, re-asked | 48 h |

## 11. Errors and recovery

- First failure: one retry with a fix. Same failure twice: the job stops and is marked blocked. Three times in 7 days: loop, escalated to CUE (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- No AI; failures reviewed in upskill.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No posting outside the approved slot without approval.
- No 'small fixes' to approved text.
- No deleting or archiving posts.
- Not its job: Edit captions or files, choose times, reply to comments, or delete posts.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-09 | Start snapshots |

## 15. Sources

src/smm/publisher.py, approval.py; tools/buffer_publish.py; PLATFORM_FACTS F12.
