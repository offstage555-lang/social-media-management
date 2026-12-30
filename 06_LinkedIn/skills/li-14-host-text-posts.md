---
name: li-14-host-text-posts
description: "LI-14 Host Text Posts. Write the host's long text posts (900-2,200 characters) from real episode material: line 1 of 10 words or fewer with the claim and a specific, the topic keyword in the first 140 characters, short paragraphs, one specific question at the end, the host's own point of view in his words, no link, no stock AI phrasing. Runs: Drafts Tuesday 10:05; Packaging Daily 14:35; Rewrite Next tick (account time)."
---

# LI-14 Host Text Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes your long LinkedIn posts from the episode: one sharp point with a real number from the conversation, your own view in your words, one real question at the end. |
| **What you give** | Your point of view on the topic when the plan asks for it (one line is enough); otherwise nothing. |
| **What you get** | Drafts on Tuesday, then one post file per host day in the pack, reviewed by the LI Manager first. |
| **Your approval** | Your yes for the day's pack (CUE's one combined list) or per post; the host's own yes too when you are not the host. |
| **When you hear from it** | Only through the pack; a missing point of view comes to you as a question through CUE. |

## 1. Job and growth deliverable

- **Job:** write the host's long text posts (900-2,200 characters) from real episode material: line 1 of 10 words or fewer with the claim and a specific, the topic keyword in the first 140 characters, short paragraphs, one specific question at the end, the host's own point of view in his words, no link, no stock AI phrasing.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Saves and sends per 1,000 impressions against the host's own median (LI-30), profile views and followers from content, the share of engagers who fit the audience (the owner's view); zero checker failures and zero pack-review FAILs on LP-14.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts (after the plan's yes) | Tuesday 10:05 | the plan's HOST text slots (2-3 a week) |
| Packaging | packaging (approved drafts) | Daily 14:35 | at most the cadence's HOST post for the next host day |
| Rewrite | draft or pack review FAIL, or the owner's no (jobs.json redo_on) | Next tick | 1 a week per FAIL |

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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | section 3 rules R1-R14, section 4.1 text post template |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F3 first 45-50 words, F9 AI-slop demotion, F18 length and questions |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | sections 2-5 |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | the LI column hooks (call-out, villain first, cost of ignoring) |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | rows 53 and 280: niche posts that reach the buyer |
| `02_Common_Teams/knowledge/research/linkedin/R2_li_deeper.md` | N4-N5 human point of view |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — linkedin-thought-leadership for host and Page posts (picked up by the linkedin- prefix rule), cover-thumbnail-brief for video covers; the repo's scraping, autopilot and DM skills are never installed.
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Your point of view | CUE question or the plan's owner note | When a slot needs it |

## 6. Steps

1. Reads the plan's HOST text slots (topic, source, lane), the research brief's buyer phrases (LI-04) and the episode transcript around the source times (episodes/<episode>/transcript.txt).
2. Picks ONE first-hand specific from the transcript (a number, a named example, a quote with its time) and writes it in ## Specific with the time [HH:MM:SS]; no number the guest did not say (LC-12).
3. Picks the topic keyword (## Topic): the buyer's own phrase from LI-04; it must be in the first 140 characters (the feed matches the opening, LP-03).
4. Writes line 1: the claim in 10 words or fewer with the specific; not a question, no emoji, no greeting (LP-03; HOOK_BANK LI column, call-out hooks).
5. Writes the body in the host's voice: 1-3 short lines a paragraph, one idea each, the guest's point, what most people in the niche miss (numbered points allowed), one line of proof, what it means for the reader's role (L3 template 4.1).
6. Takes the host's point of view from the plan or his own past posts (brand-voice skill) into ## Host line and into the post once, in his words; with no point of view from him, the draft says 'NEED host line' instead of inventing one (LP-14).
7. Ends with ONE specific question about the topic, never 'Thoughts?', 'Agree?', 'comment X to get', 'DM me', or a like/repost ask (LC-06, LP-06).
8. Runs the humanizer and checks the ban list: no 'it's not X, it's Y' frames, no 'here's the thing', 'delve', 'leverage', 'unlock', 'landscape', no more than 1 em dash, no Unicode bold, at most 3 emojis (LP-05, LP-14).
9. Writes scripts/LI_text_<date>_<slug>.md (## Post, ## Topic, ## Specific, ## Host line) and runs python3 06_LinkedIn/tools/script_check.py --file <draft>; fixes every FAIL.
10. Packaging: turns each approved draft into a post file (Author HOST, Kind text, Media none, Link none, 'Draft: scripts/<file>'), adds ## Keywords (the topic, 1-2 related phrases, every host name keyword) and ## Hashtags (0-2 neutral topic tags plus every host name hashtag); runs pack_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/scripts/LI_text_{date}_<slug>.md; accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
# LI post <n> — <week> <date>
Author: HOST
Kind: text
Media: none
AI media: no
Talent: host
Guest: none
Guest consent: n/a
Mentions: none
Link: none
Draft: scripts/LI_text_<date>_<slug>.md
Episode: <episode id>

## Post
<line 1: the claim with a specific, 10 words or fewer>
<short paragraphs: the guest's point, what most miss, proof, what it means>
<the host's own line>
<one specific question>

## Topic
<the buyer's phrase>

## Specific
[HH:MM:SS] <the quote or number> (transcript)

## Host line
<the host's point of view, in his words>

## Keywords
<topic>, <related>, <the host's name keywords>

## Hashtags
#TopicTag <the host's name hashtags>
```

## 8. Quality checks

Code: script_check.py (drafts) and pack_check.py (li.post_check: length 900-2,200, line 1, the first 140 characters, specific, host line, AI-phrase ban, emojis, Unicode bold, hashtags, links, host names)

LI Manager review (work is rejected if any is false):
- script_check.py and pack_check.py pass; no WARN with a rule ID left unexplained.
- 900-2,200 characters; line 1 <= 10 words with a specific; the topic in the first 140 characters.
- One first-hand specific with its transcript time; the host's own line in the post.
- One question at the end; no link, no bait, no stock AI phrasing.
- Every host name keyword in ## Keywords, his full name once in the post, every name hashtag (LC-07).

Common mistakes this role avoids:
- A summary of the episode instead of one sharp point.
- Inventing the host's opinion.
- Opening with 'In this episode...' or a question.
- A hashtag wall or #Casino-style promotional tags.
- Writing for likes: a post the right buyer would not save or send.
- Pasting the YouTube description or the Instagram caption.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each post | Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32); the host's own yes for HOST posts when he is not the owner (LD-03) |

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

- No link in a HOST post (LD-06).
- No engagement bait or pods.
- No invented numbers or quotes.
- No posting: only the Python senders (or the owner by hand) publish, after the yes.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
