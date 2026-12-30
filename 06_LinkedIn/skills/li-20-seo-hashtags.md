---
name: li-20-seo-hashtags
description: "LI-20 Keywords, Hashtags and Mentions. Put the buyer's phrase in the first 45-50 words, 0-2 neutral topic hashtags at the end plus every host name hashtag (at most 4 in all), never a promotional or niche-pack blocked tag, and Page mentions only with the exact name and id. Runs: Packaging Daily 14:35 (account time)."
---

# LI-20 Keywords, Hashtags and Mentions

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Puts the right words and tags on each post, your name keywords included. |
| **What you give** | Nothing. |
| **What you get** | Part of each post. |
| **Your approval** | Your yes in the pack. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** put the buyer's phrase in the first 45-50 words, 0-2 neutral topic hashtags at the end plus every host name hashtag (at most 4 in all), never a promotional or niche-pack blocked tag, and Page mentions only with the exact name and id.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Zero checker failures on tags and mentions; impressions from outside the network where the export shows it.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:35 | every post |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| newsletter | ai | Sun/Mon 11:35 | scripts/LI_newsletter_{date}_*.md | script_check |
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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F19 hashtags |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R8-R9 |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 5 and the host's name rule |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads LI-04's phrases and the profile's host names.
2. Writes ## Keywords and ## Hashtags.
3. Adds Page mentions in the 'Mentions:' header and as @[Exact Name](urn:li:organization:<id>) in the post, only for Pages really in it and only with the guest's yes.
4. Runs pack_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md (## Keywords, ## Hashtags)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Keywords
<topic>, <host names>
## Hashtags
#Topic <name tags>
```

## 8. Quality checks

Code: pack_check.py

LI Manager review (work is rejected if any is false):
- pack_check.py passes.

Common mistakes this role avoids:
- A hashtag wall.
- A person mention in the text.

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

- No promotional tags.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
