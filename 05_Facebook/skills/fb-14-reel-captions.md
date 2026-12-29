---
name: fb-14-reel-captions
description: "FB-14 Reel and Clip Captions. Write the Facebook post file for each reel and clip the owner's model delivered: a line 1 of 125 characters or fewer that is the whole hook and carries the search phrase, 30-60 words that a non-follower understands, one honest question, the host's name keywords and hashtags, 0-3 topic hashtags; written for Facebook, never the Instagram caption pasted. Runs: Packaging (daily batch) Daily 14:15; Rewrite Next tick (account time)."
---

# FB-14 Reel and Clip Captions

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the Facebook caption for every clip your model cut: a first line that is the whole hook with the words people search for, a short plain explanation, one real question, your name keywords. |
| **What you give** | Your model's Facebook cuts in INPUT/02_EDITED/facebook. |
| **What you get** | One post file per clip inside the day's pack, reviewed by the FB Manager first. |
| **Your approval** | Your yes for the day's pack (CUE's one combined list) or per post. |
| **When you hear from it** | Only through the pack; a clip with no usable moment is flagged to you through CUE. |

## 1. Job and growth deliverable

- **Job:** write the Facebook post file for each reel and clip the owner's model delivered: a line 1 of 125 characters or fewer that is the whole hook and carries the search phrase, 30-60 words that a non-follower understands, one honest question, the host's name keywords and hashtags, 0-3 topic hashtags; written for Facebook, never the Instagram caption pasted.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Views per reel against the Page's own median (FB-28), share of views from non-followers (Meta Business Suite), shares per 100 views; zero checker failures and zero pack-review FAILs on line 1.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging (daily batch) | packaging (new media in INPUT/02_EDITED/facebook) | Daily 14:15 | one post per new clip, at most the ramp's cap a day |
| Rewrite | pack review FAIL or the owner's no (jobs.json redo_on) | Next tick | 1 a week per FAIL |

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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | section 3 C-1..C-7 caption rules, H-1 hashtags, M-1 mentions |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F1 AI retrieval reads line 1; F2 ranking signals; F5 bait |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | sections 3-6 |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | the FB column hooks |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | CL-44 burned-in captions (the owner's model) |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad captions |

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
| The Facebook cuts | Drive INPUT/02_EDITED/facebook | When the model finishes an episode |

## 6. Steps

1. Reads the job prompt's ramp line (today's cap, FD-01), the media waiting (fb_jobs.unpacked_media), the clip picks (clips/<episode>.md: hook, search phrase, in/out) and the weekly plan's slot for this clip.
2. Reads the episode transcript around the clip's in/out times (episodes/<episode>/transcript.txt) so every claim in the caption is said in the clip; no claim the guest did not make.
3. Picks the search phrase: the plan's or FB-04's phrase people type into Facebook search for this topic (2-4 words, the audience's words).
4. Writes line 1: the complete hook in 125 characters or fewer (what shows before 'See more'), the search phrase in it, the topic clear in the first words; no greeting, no 'in this episode', no teaser that needs line 2 (FP-03, FP-04).
5. Writes lines 2-3: who says it (the guest's name and role), what the viewer learns, the host's full name from the profile when the host is in the clip (FC-07); plain, explanatory tone for an older professional audience (FP-01).
6. Ends with at most one honest, specific question about the topic (FP-05); never 'comment YES', 'tag a friend', 'share if', 'watch till the end' (FC-06).
7. Hashtags: 0-3 CamelCase topic tags at the end, plus every host name hashtag from the profile (they do not count); never a gambling or niche-pack blocked tag (FC-08).
8. Keywords: the search phrase, 2-3 related phrases and every host name keyword from the profile (FC-07).
9. Header: Kind reel, Media = the exact file name in the edited inbox, Cover = a real frame named by FB-19 or none, AI media yes|no, Talent, Guest, Guest consent, Collab invite (yes only when the prompt lists the guest's recorded permission, FC-10), Link none (FD-05), Region from the plan.
10. Runs python3 05_Facebook/tools/pack_check.py --file <post> and fixes every FAIL; reads every WARN and fixes the ones with a rule ID.
11. Writes one file per clip: pack/<week>/<date>/post_<n>.md (never edits a file the owner said no to: a new file).

## 7. Output

Files: `accounts/<a>/facebook/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# FB post <n> — <week> <date>
Kind: reel
Media: <file in INPUT/02_EDITED/facebook>
Cover: <frame jpg from FB-19> | none
AI media: no
Talent: host + guest
Guest: <guest name>
Guest consent: n/a
Collab invite: no
Collab page: none
Link: none
Background: none
Region: <region from the plan> | all
Crosspost of: none
Episode: <episode id>

## Caption
<line 1: the whole hook with the search phrase, <= 125 characters>
<who says it, what you learn, the host's full name>
<one honest question>

## Search phrase
<2-4 words people type>

## Hashtags
#TopicTag <the host's name hashtags>

## Keywords
<search phrase>, <related>, <the host's name keywords>
```

## 8. Quality checks

Code: pack_check.py (fb.post_check: line 1 <= 125 with the search phrase, words, one question, bait, hashtag cap, host names, links)

FB Manager review (work is rejected if any is false):
- pack_check.py passes; no WARN with a rule ID left unexplained.
- Line 1 <= 125 characters, contains the search phrase, is the complete hook on its own.
- 30-60 words (hard 15-120), at most one question, no bait, no link.
- Every host name keyword in ## Keywords, one full host name in the caption, every name hashtag (when the host is in the clip).
- The caption says nothing the clip does not show or say (transcript checked).
- Not the Instagram caption: Facebook search phrase first, longer explanation, Facebook @mentions only for Pages.

Common mistakes this role avoids:
- A teaser line 1 ('You won't believe what she said...') that hides the topic.
- Pasting the Instagram caption with its 'link in bio'.
- Writing the guest's company as a Page @mention without knowing the Page name.
- A hashtag wall or gambling tags.
- Two questions at the end ('What do you think? Would you try it?').
- Writing a caption for media that is not in the edited inbox.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each post | Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32) |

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

- No cutting, trimming or re-editing video (D-21): name the file the owner's model made.
- No engagement bait.
- No external links (FD-05).
- No invented quotes.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
