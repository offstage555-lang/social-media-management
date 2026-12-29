---
name: fb-16-long-video-posts
description: "FB-16 Full Episode and Long Cuts. Write the post for the full episode (one native video per episode, FD-03) and the 3-5 minute expertise cuts: title, a caption that states what the viewer learns, chapters text. Runs: Packaging Daily 14:15 (account time)."
---

# FB-16 Full Episode and Long Cuts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Posts each full episode natively on Facebook, with a clear title. |
| **What you give** | Your model's full episode file in INPUT/02_EDITED/facebook (name it with 'full'). |
| **What you get** | The post in the day's pack. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the post for the full episode (one native video per episode, FD-03) and the 3-5 minute expertise cuts: title, a caption that states what the viewer learns, chapters text.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Watch time per full video (video view time); views per post of long cuts against reels.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 3 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:15 | 1 full episode per episode + long cuts |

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
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F6 every video is a Reel, long ones too |
| `02_Common_Teams/knowledge/research/facebook/R2_fb_deeper.md` | N12 expertise videos |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 2 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, should): faster-whisper — Episode transcripts when the Instagram or YouTube team has not transcribed the episode already.
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the episode's transcript, the YouTube team's chapters when shared, and the clip picks' full row.
2. Kind video; '## Title' (1-100 characters, the topic first, no hashtag); '## Caption' with the search phrase in line 1, 30-80 words; '## Chapters' MM:SS lines when useful.
3. The host's name keywords and hashtags (FC-07); the episode link only when the month's allowance has room (FD-05).
4. Runs pack_check.py and fixes every FAIL.

## 7. Output

Files: `accounts/<a>/facebook/pack/{week}/{date}/post_<n>.md (Kind: video)`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
Kind: video
## Title
## Caption
## Chapters
00:00 <label>
```

## 8. Quality checks

Code: pack_check.py

FB Manager review (work is rejected if any is false):
- pack_check.py passes.
- Title and line 1 say the same promise.
- One full video per episode.

Common mistakes this role avoids:
- Uploading the YouTube description as the caption.
- Two full uploads of one episode.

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

- No cutting; no second full upload.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
