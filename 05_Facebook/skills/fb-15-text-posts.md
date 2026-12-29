---
name: fb-15-text-posts
description: "FB-15 Text and Background Posts. Write short text posts and background 'postcard' posts (130 characters or fewer on a background) from the episode: one takeaway, the search phrase in line 1, under 30 words. Runs: Drafts Tuesday 10:15; Packaging Daily 14:15 (account time)."
---

# FB-15 Text and Background Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes short text posts from the episode. |
| **What you give** | Nothing. |
| **What you get** | Drafts on Tuesday, posts in the day's pack. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write short text posts and background 'postcard' posts (130 characters or fewer on a background) from the episode: one takeaway, the search phrase in line 1, under 30 words.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Views and engagements per text post against the median (text posts still engage on Pages, F1 F11).

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:15 | 2-4 a week |
| Packaging | packaging | Daily 14:15 | the approved drafts |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| scripts | ai | Tue 10:15 + first run | scripts/FB_text_{date}_*.md / scripts/FB_card_{date}_*.md / scripts/FB_story_{date}_*.md | script_check |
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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | C-2 text posts under 30 words |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F11 formats |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the plan's text slots and the clip picks (the quote and its time).
2. Writes scripts/FB_text_<date>_<slug>.md: '## Post' (line 1 with the search phrase, at most 80 words, aim under 30) and '## Search phrase'; 'Background: <preset id>' only for 130 characters or fewer.
3. Packaging turns each approved draft into a post file (Kind text, Media none, 'Draft: scripts/<file>').
4. Runs script_check.py on the draft and pack_check.py on the post.

## 7. Output

Files: `accounts/<a>/facebook/scripts/FB_text_{date}_<slug>.md; accounts/<a>/facebook/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
Kind: text
Background: none
## Post
<line 1 with the search phrase>
## Search phrase
```

## 8. Quality checks

Code: script_check.py; pack_check.py

FB Manager review (work is rejected if any is false):
- script_check.py and pack_check.py pass.
- One takeaway; a real line from the episode, with its time.

Common mistakes this role avoids:
- A text post that is only a link.
- A background on a long text.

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

- No links (FD-05); no bait.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
