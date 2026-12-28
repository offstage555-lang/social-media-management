---
name: ig-27-seo-optimization
description: "IG-27 SEO Optimizer. Make each post findable in Instagram search and recommendations through keywords, hashtags, alt text, on-screen text and location. Runs: SEO (post pack) Daily 14:00 (account time)."
---

# IG-27 SEO Optimizer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har post mein keyword, 0-2 hashtags, alt text (post ka seedha description), location aur tags. |
| **Aapko kya dena hai** | Kuch nahi. |
| **Aapko kya milega** | Pack mein SEO line. |
| **Aapki approval** | Post ke saath. |
| **Aapko kab batayega** | Pack mein. |

## 1. Job and growth deliverable

- **Job:** make each post findable in Instagram search and recommendations through keywords, hashtags, alt text, on-screen text and location.
- **Feeds deliverables:** GD-03 Weekly post pack, GD-09 Profile optimisation (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Keyword present in caption line 1, on-screen text and alt text (target 100%).

## 2. Who runs it

- Lean team agent: **writer**, model **haiku**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| SEO (post pack) | Inside the captions job | Daily 14:00 | per post |

- Skip rule: -
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Caption, script | accounts/<a>/instagram/pack/<week>/<date>/post_<n>.md (the caption is in the post pack), accounts/<a>/instagram/scripts/ | Yes |
| Keyword and hashtag bank | IG-05 | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `meta-app-review` (login, should): Meta App Review (advanced features) — Unlocks Hashtag Search (Instagram Public Content Access), DMs (instagram_manage_messages) and private replies for our own app.
- `hashtag-search` (job): Hashtag search (Meta ig_hashtag_search) — data/IG_hashtags.csv, data/IG_hashtag_summary.csv, data/hashtag_budget.json (30 unique / 7 days)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| None | - | - |

## 6. Steps

1. Checks the main keyword appears in the caption's first lines and in the on-screen text.
2. Picks a small set of hashtags from the bank that match the post exactly, following the platform's current limit and guidance.
3. Writes alt text describing the image or video in plain words.
4. Adds a location tag when it fits the target market.
5. Lists accounts to tag or collaborate with, only when the content features them and permission exists.
6. Checks every hashtag is not banned or broken.
7. When a host from the profile hosts or appears (the host's name keywords stay in the caption): adds the profile's host name hashtags. These name tags are extra: they never count in the 0-2 topic hashtags (at most 2 + 2 = 4 hashtags, under Instagram's 5) (PLAYBOOK §6a).

## 7. Output

Files: `accounts/<a>/instagram/pack/{week}/{date}/post_*.md (captions) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
Hashtags: <0-2 topic tags> + the profile's host name hashtags when the host is in the post (name tags not counted in the cap)
Alt text: <plain description>
Location: <real or none>
Tags: <guest, collab>
```

## 8. Quality checks

Code: python -m smm.checker (alt text not a keyword list, no hashtags the niche pack blocks)

IG Manager review (work is rejected if any is false):
- Keyword placement, hashtags, alt text and location are set and checked.
- Main keyword: caption L1–2, on-screen text, alt text.
- At most 4 hashtags: 0-2 topic tags + the host's 2 name tags (from the profile, `hosts`) (PLAYBOOK §6a); each topic tag from the bank and checked live today.
- Location set when it helps local search.
- Tags only for people in the content with permission; collab invite noted.
- Host in the post: the profile's host name hashtags are in the hashtags, and the topic hashtags are still 0-2.

Common mistakes this role avoids:
- More hashtags than the cap: at most 4 (0-2 topic + 2 name tags; F4, PLAYBOOK §6a).
- Keyword stuffing that makes line 1 unreadable.
- Default auto alt text left in place.
- Tagging accounts that are not in the content or have not agreed.

## 9. Approvals

| Item | Approval |
| --- | --- |
| SEO block | With the final post |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| - | - | - |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Search-driven reach per keyword reviewed monthly.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No keyword stuffing.
- No irrelevant trending hashtags.
- No tagging accounts that are not in the content.
- Not its job: Rewrite the caption, build the keyword bank, or post.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| Post pack | SEO block |

## 15. Sources

Old kit IG-27 manual; PLATFORM_FACTS F23.
