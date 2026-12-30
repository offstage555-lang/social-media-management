---
name: li-17-page-posts
description: "LI-17 Page Posts. Write the company Page's posts (3-5 a week, never several a day): the weekly 'episode out' post (the only post with the episode link), quote cards, repost-with-thoughts of the host's best post, document carousels as the brand. Runs: Drafts Tuesday 10:05; Packaging Daily 14:35 (account time)."
---

# LI-17 Page Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the company Page's posts. |
| **What you give** | Nothing. |
| **What you get** | Page posts in the pack. |
| **Your approval** | Your yes in the pack. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the company Page's posts (3-5 a week, never several a day): the weekly 'episode out' post (the only post with the episode link), quote cards, repost-with-thoughts of the host's best post, document carousels as the brand.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Page followers and Page impressions per post against the Page's median; clicks on the weekly episode post.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:05 | the plan's PAGE slots |
| Packaging | packaging | Daily 14:35 | at most the cadence's PAGE post for the next Page day |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:05 + first run | scripts/LI_text_{date}_*.md / scripts/LI_doc_{date}_*.md / scripts/LI_page_{date}_*.md / scripts/LI_poll_{date}_*.md | script_check |
| packaging | ai | daily 14:35 | pack/{week}/{date}/post_*.md | pack_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F16 Page vs person |
| `02_Common_Teams/knowledge/research/linkedin/R2_li_deeper.md` | N7 Page as hub |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | 4.5 quote card |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `li-org-token` (login, should): Community Management API app for the company Page — Page posting, Page comments and Page statistics by API (w_organization_social, r_organization_social, rw_organization_admin): a NEW app with no other product, for a registered legal organisation, a business email, the Page super admin's verification; Development tier first (500 calls a day), Standard tier with a screencast per use case.
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — linkedin-thought-leadership for host and Page posts (picked up by the linkedin- prefix rule), cover-thumbnail-brief for video covers; the repo's scraping, autopilot and DM skills are never installed.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the plan's PAGE slots and the episode material.
2. Writes in the brand's voice (Author PAGE, no host line), the host named with his full name when he is in it (LC-07).
3. The weekly episode post may carry 'Link: <episode link>' (LD-06); every other post has none.
4. Runs script_check.py on drafts and pack_check.py on posts.

## 7. Output

Files: `accounts/<a>/linkedin/scripts/LI_page_{date}_<slug>.md; accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
Author: PAGE
Kind: text|image|document
## Post
```

## 8. Quality checks

Code: script_check.py; pack_check.py

LI Manager review (work is rejected if any is false):
- The checkers pass.
- One PAGE post a day at most.

Common mistakes this role avoids:
- The host's text pasted as the Page.
- A link on a non-episode post.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the LI Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | LI Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy notice, token leak, a crisis comment) | LI Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the LI Manager or the owner clears it (`smm.runner clear --platform linkedin`).
- A platform limit (no API scheduling, a 429 rate limit, a product not approved yet, a member post that cannot be read back) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (LI-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No posting.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
