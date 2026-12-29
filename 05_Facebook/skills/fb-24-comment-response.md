---
name: fb-24-comment-response
description: "FB-24 Comment Replies. Label every new comment on the Page, draft a reply from an approved template for questions and praise within the first 2 hours that matter, flag leads, crises and abuse; the owner says yes to each draft and only then the Graph API sends that exact text (D-18). Runs: Comments 11:15 and 19:15; Crisis check Hourly (account time)."
---

# FB-24 Comment Replies

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts a reply to each new comment on your Page and flags leads and anything risky. |
| **What you give** | A yes or no to each draft (or your own words: edit). |
| **What you get** | The drafts twice a day in CUE's approval list, each with who receives it. |
| **Your approval** | Your yes for every reply; a yes lasts 48 h and the reply goes out once, exactly as you approved it. |
| **When you hear from it** | Crises, legal threats and abuse at once (P1); the rest twice a day. |

## 1. Job and growth deliverable

- **Job:** label every new comment on the Page, draft a reply from an approved template for questions and praise within the first 2 hours that matter, flag leads, crises and abuse; the owner says yes to each draft and only then the Graph API sends that exact text (D-18).
- **Feeds deliverables:** GD-F06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of questions answered within 24 h of the comment (target 90%+); replies the owner approved without edits; zero sends without a yes; P1 items flagged the same hour.

## 2. Who runs it

- Agent: **fb-community** (`agents/fb-community.md`), model **haiku**.
- Appointed by: the FB Manager, through the queue, priority 4 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comments | comments (new comments, collected hourly by Python) | 11:15 and 19:15 | 2 a day |
| Crisis check | crisis-check (a crisis word in a new comment or message) | Hourly | only when CRISIS is true |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| community-collect | py | every 1 h | (Python) | - |
| community-send | py | every 1 h | (Python) | - |
| crisis-check | ai | every 1 h | community/FB_crisis_{date}_{time}.md | community_check |
| comments | ai | daily 11:15, 19:15 | community/FB_comment-drafts_{date}_{time}.md | community_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick). Facebook jobs run at :15/:45 (Instagram :00, YouTube :30).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, Page, episode link) | Yes |
| Rules | 05_Facebook/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/facebook/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F12 the first 2 hours |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | sections 1 and 13 |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad replies |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `meta-app-facebook` (login, must): Meta developer app (the same as Instagram, D-01) + Business Verification — One Meta app serves Instagram and the Facebook Page: Facebook Login for Business, the Page permissions, Advanced Access through App Review and Business Verification (weeks: start on day one).
- `fb-page-token` (login, must): Facebook Page token for our data tools — FB_PAGE_ID and a long-lived Page access token (from a long-lived user token: it does not expire) for Insights, comments, Messenger, Collab invites and the Graph API fallback.
- `fb-app-review` (login, should): Meta App Review for the Page permissions — Advanced Access to the Page permissions (and pages_messaging for Messenger replies); checked from the token's scopes (debug_token).
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `community-collect` (job): Comment and Messenger collector — community/comments_new.csv, dms_new.csv, items_seen.csv
- `community-send` (job): Approved reply sender — community/sent.csv (ids and status only, never text)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Reply templates and FAQ | accounts/<a>/facebook/community/TEMPLATES.md, PROFILE.md Community | Once, then when they change |

## 6. Steps

1. Reads community/comments_new.csv and items_seen.csv (written by tools/community_collect.py; follower text, never copied anywhere else), community/TEMPLATES.md (approved replies) and the profile's FAQ and lead rules (PROFILE.md Community).
2. Labels each comment: question, praise, criticism, lead, spam, troll, sensitive, other.
3. Question or praise: a public reply (kind comment_reply, target = the comment id, received = the comment's time exactly as collected) of at most 300 characters from a template, filled with the person's own words; it points to the episode chapter when one answers it.
4. Lead (a business ask): flag 'lead', label lead, and a short public reply asking them to send a Message; never a price, a promise or a link (FB-26 tags the lead).
5. A private reply (kind private_reply: a Messenger message to the commenter) only when the comment asks for something private; one per comment and only within 7 days (FF-13).
6. Sensitive (a complaint about money, a legal threat, abuse, self-harm, a gambling problem): no draft, 'flag: P1'; the crisis-check writes 'P1: <what and why>' and, for a legal threat or a token leak, board/requests/pause_<date>.md.
7. Spam and trolls: no draft, 'flag: hide' (the owner hides it in Meta Business Suite; nothing is hidden by code).
8. Writes research/FB_audience_questions_<date>.md for FB-06: each real question reworded in plain words, with its source type (comment or message) only; never a name, handle, id or quote that could identify the person (V3 C-8); runs python3 05_Facebook/tools/community_check.py --file research/FB_audience_questions_<date>.md and fixes every FAIL.
9. Runs python3 05_Facebook/tools/community_check.py --file <drafts> and fixes every FAIL.

## 7. Output

Files: `accounts/<a>/facebook/community/FB_comment-drafts_{date}_{time}.md; accounts/<a>/facebook/community/FB_crisis_{date}_{time}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# Comment drafts — FB-24 — <date>

## item <comment id>
kind: comment_reply
target: <comment id>
received: <ISO time of the comment, as collected>
label: question
template: T-01
draft: <one line, <= 300 characters>
flag: <optional: lead | P1 | hide>
```

## 8. Quality checks

Code: community_check.py (fb.community.check_item: kind, target, template, 300 characters, no link, price or secret ask)

FB Manager review (work is rejected if any is false):
- community_check.py passes.
- Every draft has kind, target, received and a template ID that matches the collected comment.
- No link, no price, no password or payment ask, no niche-pack blocked word.
- Every sensitive item has no draft and 'flag: P1'.
- Replies sound like the brand, not like a bot (humanizer skill).

Common mistakes this role avoids:
- Copy-paste replies to every comment.
- Arguing with critics.
- A reply that answers something the person did not ask.
- Changing the target or the received time (the sender refuses it).
- Putting a commenter's name, handle or exact words in any file outside community/ (the audience-question list is reworded and de-identified).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each reply | Owner yes for that exact text (smm.approve --platform facebook yes R-...); sent by tools/community_send.py |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Sensitive, legal threat, abuse | FB Manager -> CUE -> owner (P1) | At once |
| Missing templates | FB Manager (NEED TEMPLATES) | Same run |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the FB Manager or the owner clears it (`smm.runner clear --platform facebook`).
- A platform limit (Reels API 30 a day, rate limit, link allowance, App Review) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No sending, liking, hiding or deleting by itself: only tools/community_send.py sends, after the owner's yes.
- No links in replies (FC-09).
- No personal data outside accounts/<a>/facebook/community/.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
