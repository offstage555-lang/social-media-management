---
name: fb-17-seo-alt-text
description: "FB-17 SEO, Hashtags, Mentions and Alt Text. Make every post findable: the search phrase field, keywords with the host's name keywords, 0-3 CamelCase topic hashtags (never gambling tags), alt text on every image, @mentions of Pages only. Runs: Packaging Daily 14:15 (account time)."
---

# FB-17 SEO, Hashtags, Mentions and Alt Text

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Makes every post findable in Facebook search and Meta AI. |
| **What you give** | Nothing. |
| **What you get** | Inside each post. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** make every post findable: the search phrase field, keywords with the host's name keywords, 0-3 CamelCase topic hashtags (never gambling tags), alt text on every image, @mentions of Pages only.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Posts with complete SEO fields (target 100%); search discovery views where Meta Business Suite shows them.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:15 | every post |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| packaging | ai | daily 14:15 | pack/{week}/{date}/post_*.md | pack_check |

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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | H-1 hashtags, M-1 mentions, A-1 alt text |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | sections 4-6 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Fills '## Search phrase', '## Keywords' (the phrase, related phrases, every host name keyword from the profile) and '## Hashtags' (0-3 topic tags + the host's name tags).
2. Alt text on every photo and album: 1-2 sentences describing the image, never a keyword list (FP-08). For review and for the owner to paste in Meta Business Suite if he wants: neither Postiz's Facebook provider nor the Graph fallback sends it yet (V3 C-11).
3. @mentions only of Pages that are in the content, at most 3; personal profiles cannot be mentioned through the API.

## 7. Output

Files: `accounts/<a>/facebook/pack/{week}/{date}/post_<n>.md (## Search phrase, ## Keywords, ## Hashtags, ## Alt text)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Search phrase
## Hashtags
#Topic <name tags>
## Keywords
## Alt text
```

## 8. Quality checks

Code: pack_check.py

FB Manager review (work is rejected if any is false):
- pack_check.py passes (hashtags, host names, alt text).
- No blocked hashtag family.

Common mistakes this role avoids:
- Hashtag walls.
- Alt text stuffed with keywords.
- An @mention of a person instead of a Page.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the FB Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | FB Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy strike, token leak, a crisis comment) | FB Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the FB Manager or the owner clears it (`smm.runner clear --platform facebook`).
- A platform limit (Reels API 30 a day, rate limit, link allowance, App Review) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No gambling or niche-pack blocked tags (FC-08).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
