---
name: fb-18-image-cards
description: "FB-18 Quote Cards and Albums. Brief quote cards and albums on a 4:5 canvas from the episode's real frames and real quotes; CUE renders them locally with HyperFrames, nothing generated. Runs: Drafts Tuesday 10:15; Cover briefs Daily 13:15 (account time)."
---

# FB-18 Quote Cards and Albums

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Designs quote cards from real lines and real frames of your episode. |
| **What you give** | Nothing. |
| **What you get** | Card briefs; the rendered card in the pack. |
| **Your approval** | Part of the pack approval. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** brief quote cards and albums on a 4:5 canvas from the episode's real frames and real quotes; CUE renders them locally with HyperFrames, nothing generated.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Engagements per card and album against the median.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 4 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:15 | 1-3 a week |
| Cover briefs | cover-briefs | Daily 13:15 | with new frames |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| cover-frames | py | every 3 h | (Python) | - |
| scripts | ai | Tue 10:15 + first run | scripts/FB_text_{date}_*.md / scripts/FB_card_{date}_*.md / scripts/FB_story_{date}_*.md | script_check |
| cover-briefs | ai | daily 13:15 | designs/FB_covers_{date}.md | compliance_check |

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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | section 3 V-3 4:5 canvas |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | F11 images still engage |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (Reel 3-90 s and 9:16, story 60 s), cover and card frames from our own video.
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: build new team skills, design direction for our HTML brand templates and covers, PDF reports, sponsor decks, Word briefs and Excel analytics workbooks.
- `skill-diagram-design` (claude-skill, nice): diagram-design skill — Clean diagrams, timelines and charts for Facebook image cards and albums (FB-18).
- `skills-hyperframes` (claude-skill, nice): HyperFrames skills (hyperframes, hyperframes-cli, hyperframes-registry) — How to plan and render covers, title cards and explainer graphics with HyperFrames (pinned at the CLI's tag).
- `cover-frames` (job): Cover and card frames — media/<video>/frames/*.jpg and media/<video>/INDEX.md (real frames only)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads media/<video>/frames/INDEX.md (real frames) and the clip picks (the quote and its time).
2. Writes scripts/FB_card_<date>_<slug>.md: '## Card text' (at most 20 words, 3 lines), '## Frame' (a real frame file or 'none: text only'), '## Caption', '## Search phrase', '## Alt text'.
3. CUE renders the card (HyperFrames, local only) into designs/<folder>/slide_NN.png; the post names that file as Media (Kind photo or album).

## 7. Output

Files: `accounts/<a>/facebook/scripts/FB_card_{date}_<slug>.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Card text
## Frame
media/<video>/frames/<file>.jpg
## Caption
## Search phrase
## Alt text
```

## 8. Quality checks

Code: script_check.py

FB Manager review (work is rejected if any is false):
- script_check.py passes.
- The quote is word for word from the transcript, with its time.
- Real frames only (FC-11).

Common mistakes this role avoids:
- A made-up quote.
- A stock or AI face.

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

- No generated faces; never `hyperframes share` or a cloud render.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
