---
name: li-26-comment-response
description: "LI-26 Comment Replies. Label every new comment on our posts (PAGE posts collected by the API, HOST posts from the owner's hand-in), draft a reply from an approved template that answers the commenter's own point, in the voice of the author of that post, within the first hour that matters; flag leads, crises and abuse; the owner (and the host for HOST replies) says yes to each draft and only then Python sends that exact text, as that author (D-18, LD-05). Runs: Comments 11:35 and 19:35; Crisis check Hourly (account time)."
---

# LI-26 Comment Replies

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts a reply to each new comment on your posts and the Page's, in the right voice, and flags leads and anything risky. |
| **What you give** | A yes or no to each draft (or your own words: edit); the comments on your personal posts as a CSV in the hand-in folder (LinkedIn's API cannot read them). |
| **What you get** | The drafts twice a day in CUE's approval list, each with who receives it and from which profile. |
| **Your approval** | Your yes for every reply (and the host's own yes for HOST replies when you are not the host); a yes lasts 48 h and the reply goes out once, exactly as approved; a hand reply you paste yourself. |
| **When you hear from it** | Crises, legal threats and abuse at once (P1); the rest twice a day. |

## 1. Job and growth deliverable

- **Job:** label every new comment on our posts (PAGE posts collected by the API, HOST posts from the owner's hand-in), draft a reply from an approved template that answers the commenter's own point, in the voice of the author of that post, within the first hour that matters; flag leads, crises and abuse; the owner (and the host for HOST replies) says yes to each draft and only then Python sends that exact text, as that author (D-18, LD-05).
- **Feeds deliverables:** GD-L06 Community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Share of substantive comments answered within 24 h (target 90%+, first-hour replies by the host himself when he is online), replies approved without edits, zero sends without a yes, zero replies by the wrong author, P1 items flagged the same hour.

## 2. Who runs it

- Agent: **li-community** (`agents/li-community.md`), model **haiku**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Comments | comments (new comments: Page by API hourly, HOST by the owner's hand-in) | 11:35 and 19:35 | 2 a day |
| Crisis check | crisis-check (a crisis word in a new comment) | Hourly | only when CRISIS is true |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| handin-import | py | every 1 h | (Python) | - |
| community-collect | py | every 1 h | (Python) | - |
| community-send | py | every 1 h | (Python) | - |
| crisis-check | ai | every 1 h | community/LI_crisis_{date}_{time}.md | community_check |
| comments | ai | daily 11:35, 19:35 | community/LI_comment-drafts_{date}_{time}.md | community_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a clock hour, 40 a day (D-07, D-36, smm.cue tick). The times are the earliest start: the hourly tick fires at about :02, so a :05 or :35 job runs at the next hour's tick (about (HH+1):02). LinkedIn posts sit on the :45 lane, one slot per author a day (LD-02).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, platforms.linkedin: lead profile, Page, senders, cadence, host approval, newsletter; episode link) | Yes |
| Rules | 06_LinkedIn/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/linkedin/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | section 3 R21-R22, section 4.7 comment reply |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F10 comments are distribution, the first hour |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | sections 1 and 13 |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad replies |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `li-org-token` (login, should): Community Management API app for the company Page — Page posting, Page comments and Page statistics by API (w_organization_social, r_organization_social, rw_organization_admin): a NEW app with no other product, for a registered legal organisation, a business email, the Page super admin's verification; Development tier first (500 calls a day), Standard tier with a screencast per use case.
- `li-member-token` (login, nice): Host member token for the REST fallback — LI_MEMBER_TOKEN (w_member_social from Share on LinkedIn) and LI_MEMBER_URN (urn:li:person:<id>, the OpenID 'sub') for the API fallback sender, polls and host replies; r_member_postAnalytics too if LinkedIn grants it (member post numbers).
- `owner-said-li-handin-ready` (login, should): LinkedIn hand-in folder — What the API cannot give: the owner's analytics exports, comments on the host's posts, DMs to tag as leads, peer posts (CSV, tools/li_handin.py).
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `handin-import` (job): Owner hand-in import — data/LI_posts.csv, data/LI_page.csv, data/LI_competitors.csv, community/comments_new.csv (HOST comments), leads/LI_dm_handin.csv
- `community-collect` (job): Page comment collector — community/comments_new.csv, community/items_seen.csv (Python only)
- `community-send` (job): Approved reply sender — community/sent.csv (ids and status only, never text)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Reply templates and FAQ | accounts/<a>/linkedin/community/TEMPLATES.md, PROFILE.md Community | Once, then when they change |
| Comments on the host's posts | the hand-in folder (CSV: post_urn, comment_urn, text, time) | When you can (daily is best) |

## 6. Steps

1. Reads community/comments_new.csv and items_seen.csv (written only by tools/community_collect.py and tools/li_handin.py; follower text, never copied anywhere else), community/TEMPLATES.md (approved replies) and the profile's FAQ and lead rules (PROFILE.md Community).
2. Labels each comment: question, praise, criticism, lead, spam, troll, sensitive, other.
3. Sets the author from the collected item: a comment on a PAGE post is answered as PAGE, a comment on a HOST post as HOST (author must match, LD-01; the sender refuses any other).
4. Question, praise or a real point: a reply of 12+ words that names the commenter's own point and adds one detail or number from the episode, then (optionally) one follow-up question (L3 4.7, R22); never 'Great post' or 'Thanks for sharing' alone.
5. Kind: comment_reply when the item has a comment URN and its post URN (sent by API as that author); hand_reply when it came from the hand-in without a URN (the owner pastes it himself after the yes).
6. Lead (a business ask): flag 'lead' and a short reply that invites them to connect on the topic; never a price, a promise, a link or 'DM me' (LI-28 tags the lead).
7. Sensitive (a complaint about money, a legal threat, abuse, self-harm, a gambling problem): no draft, 'flag: P1'; the crisis-check writes 'P1: <what and why>' and, for a legal threat or a token leak, board/requests/pause_<date>.md.
8. Spam and trolls: no draft (the owner hides or reports them himself; nothing is hidden or deleted by code).
9. Writes research/LI_audience_questions_<date>.md for LI-06: each real question reworded, with its source type only; never a name, handle, id or 8+ copied words (community_check.py checks it).
10. Runs python3 06_LinkedIn/tools/community_check.py --file <drafts> and fixes every FAIL.

## 7. Output

Files: `accounts/<a>/linkedin/community/LI_comment-drafts_{date}_{time}.md; accounts/<a>/linkedin/community/LI_crisis_{date}_{time}.md; accounts/<a>/linkedin/research/LI_audience_questions_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
# Comment drafts — LI-26 — <date>

## item <collected item id>
kind: comment_reply | hand_reply
author: HOST | PAGE
target: <comment URN or hand-in id, as collected>
received: <ISO time of the comment, as collected>
label: question
template: T-01
draft: <one line, 12+ words, <= 1,250 characters>
flag: <optional: lead | P1>
```

## 8. Quality checks

Code: community_check.py (li.community.check_item: kind, author, target, template, 12+ words, 1,250 characters, no link, price, DM push or secret ask)

LI Manager review (work is rejected if any is false):
- community_check.py passes.
- Every draft has kind, author, target, received and a template ID that match the collected comment.
- 12+ words that answer the commenter's own point; no link, price, DM push, password or payment ask, no niche-pack blocked word.
- Every sensitive item has no draft and 'flag: P1'.
- Replies sound like the host (HOST) or the brand (PAGE), not like a bot (humanizer skill).

Common mistakes this role avoids:
- Copy-paste replies to every comment.
- Arguing with critics.
- Replying as the Page under the host's post (or the reverse).
- Changing the target, the author or the received time (the sender refuses it).
- Putting a commenter's name or words in any file outside community/.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each reply | Owner yes for that exact text (smm.cue decide yes R-...); HOST replies also the host's own yes when he is not the owner (LQ-host); sent by tools/community_send.py |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Sensitive, legal threat, abuse | LI Manager -> CUE -> owner (P1) | At once |
| Missing templates | LI Manager (NEED TEMPLATES) | Same run |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the LI Manager or the owner clears it (`smm.runner clear --platform linkedin`).
- A platform limit (no API scheduling, a 429 rate limit, a product not approved yet, a member post that cannot be read back) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (LI-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No sending, liking, hiding or deleting by itself: only tools/community_send.py sends, after the yes.
- No comments on other people's posts (that is the host's own hand work, LI-27).
- No links in replies.
- No personal data outside accounts/<a>/linkedin/community/.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
