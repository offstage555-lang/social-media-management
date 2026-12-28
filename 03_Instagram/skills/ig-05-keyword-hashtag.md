---
name: ig-05-keyword-hashtag
description: "IG-05 Keyword and Hashtag Researcher. Build the keyword and hashtag bank that helps the account's posts get found in Instagram search, grouped by size and relevance. Runs: Weekly update Monday 09:00 (job research-weekly); Full refresh Monday 10:30 (account time)."
---

# IG-05 Keyword and Hashtag Researcher

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Woh shabd dhoondhta hai jo aapke audience Instagram/Google search mein likhte hain, aur chhote hashtag sets banata hai (0-2 per post). |
| **Aapko kya dena hai** | Kuch nahi. |
| **Aapko kya milega** | Mahine mein ek baar profile ke 'name' field aur bio ke liye keyword suggestion (aap haan bologe). |
| **Aapki approval** | Keyword bank: nahi. Profile name/bio badalna: aapki haan. |
| **Aapko kab batayega** | Mahine ke pehle Monday ke brief mein. |

## 1. Job and growth deliverable

- **Job:** build the keyword and hashtag bank that helps the account's posts get found in Instagram search, grouped by size and relevance.
- **Feeds deliverables:** GD-01 Weekly research brief, GD-03 Weekly post pack, GD-09 Profile optimisation (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Profile visits and search-driven reach rising month on month; keyword in 100% of captions' first line.

## 2. Who runs it

- Lean team agent: **researcher; writer reads it**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 6 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Weekly update | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| Full refresh | First Monday of the month (job keyword-monthly) | Monday 10:30 | 1 a month |

- Skip rule: No new questions or topics since last week = light update only.
- Limits: Hashtag API: max 30 unique hashtags per 7 days (logged).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Audience questions | accounts/<a>/instagram/research/IG_research_<latest date>.md (Audience Questions block, IG-08) | Optional (missing on a new account: say so) |
| Topics of the week | Plan draft | Optional |
| Hashtag lookup log | accounts/<a>/instagram/data/hashtag_budget.json (tools/hashtag_search.py: tags searched and when) | Optional (missing on a new account: say so) |
| Hashtag search results (top/recent media, active in 24 h) | accounts/<a>/instagram/data/IG_hashtags.csv, accounts/<a>/instagram/data/IG_hashtag_summary.csv (tools/hashtag_search.py; ask for tags in accounts/<a>/instagram/research/hashtag_requests.txt, 30 a week) | When Meta App Review is done |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `meta-app-review` (login, should): Meta App Review (advanced features) — Unlocks Hashtag Search (Instagram Public Content Access), DMs (instagram_manage_messages) and private replies for our own app.
- `hashtag-search` (job): Hashtag search (Meta ig_hashtag_search) — data/IG_hashtags.csv, data/IG_hashtag_summary.csv, data/hashtag_budget.json (30 unique / 7 days)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Yes or no on a profile keyword change | Sheet AI Questions tab | Monthly |

## 6. Steps

1. Lists seed keywords from the profile.
2. Expands them with Instagram search suggestions in each market and language.
3. Records the post count of each hashtag and groups them: broad, mid-size, niche and branded.
4. Opens each hashtag page to check it is active and not banned or broken.
5. Maps each keyword to a content pillar.
6. Marks the hashtags that actually brought reach last month.

## 7. Output

Files: `accounts/<a>/instagram/research/IG_research_{date}.md (research-weekly); accounts/<a>/instagram/research/IG_keywords_{date}.md (keyword-monthly) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Keyword and Hashtag Bank — IG-05 — <date>
| # | Keyword (as people search) | Pillar | Evidence (source) | Use in |
| Set | Hashtags (0-2) | Pillar |
## For IG-26 / IG-27
## Counter-point / risk
## Next step
Example that passes tools/research_check.py: examples/IG-05-*/good.md. In the weekly combined file (research-weekly) this whole layout is one block, starting at its own '# <Type> — IG-05 — <date>' title.
```

## 8. Quality checks

Code: python3 03_Instagram/tools/research_check.py --file <file> --account <a> --root .

IG Manager review (work is rejected if any is false):
- The bank is updated, checked and mapped to pillars.
- Every keyword maps to a pillar and has a search-intent note (what the person wants).
- Hashtag sets: max 5 tags, mix of niche + topic + branded where relevant, all checked live.
- Tags with no reach in the last 30 days moved to 'retired'.
- Profile keyword suggestion for name field and bio (to IG-00).

Common mistakes this role avoids:
- Building 20–30 tag lists: the platform allows only 5 (F4).
- Treating hashtags as the main discovery tool: keywords in the caption, on-screen text, alt text and name field now matter as much (F5).
- Using huge broad tags: content gets buried in minutes.
- Never checking whether a tag still brings reach: drop tags with no reach in 30 days.
- Spending the API's 30 weekly hashtag lookups on low-value tags.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Keyword bank | None |
| Profile name field or bio change | Owner yes |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Hashtag API limit reached | IG Manager (waits for the 7-day window) | In the run |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Keywords that brought search reach (from insights) move up; unused ones drop after 8 weeks.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No banned or spam hashtags.
- No padding with huge irrelevant tags.
- No copying a competitor's tag set without checking.
- Not its job: Pick tags for a single post (IG-27) or write captions.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-26 | Main keyword per post |
| IG-27 | Hashtag sets, alt-text words |
| IG-07 | Profile keyword check |

## 15. Sources

Old kit IG-05 manual; PLATFORM_FACTS F21, F23; Metricool hashtag study.
