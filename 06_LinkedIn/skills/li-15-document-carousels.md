---
name: li-15-document-carousels
description: "LI-15 Document Carousels. Turn one episode idea into a 6-12 slide PDF carousel (1080x1350, 60 words or fewer a slide, a claim on the cover, one CTA on the last slide) with its post text (300-1,200 characters) and a real document title; CUE renders the PDF locally from the slide brief. Runs: Drafts Tuesday 10:05; Packaging Daily 14:35; Rewrite Next tick (account time)."
---

# LI-15 Document Carousels

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Turns one idea from the episode into a swipeable PDF carousel people save, with its post text. |
| **What you give** | Nothing (your brand template once, through LI-21). |
| **What you get** | The slide plan on Tuesday; the rendered carousel as one post in the pack. |
| **Your approval** | Your yes for the post (the PDF is part of it). |
| **When you hear from it** | Only through the pack. |

## 1. Job and growth deliverable

- **Job:** turn one episode idea into a 6-12 slide PDF carousel (1080x1350, 60 words or fewer a slide, a claim on the cover, one CTA on the last slide) with its post text (300-1,200 characters) and a real document title; CUE renders the PDF locally from the slide brief.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Saves per 1,000 impressions (the carousel's job is to be saved, LF-12) against the account's own median; completion of the deck where the export shows it; zero pack-review FAILs on LP-09.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts (after the plan's yes) | Tuesday 10:05 | the plan's document slots (1-2 a week) |
| Packaging | packaging (the rendered PDF or the owner's PDF in the edited inbox) | Daily 14:35 | one post per approved carousel |
| Rewrite | draft or pack review FAIL | Next tick | 1 a week per FAIL |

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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | section 3 R16 carousel rules, section 4.2 template |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F11 saves, F13 formats (documents ~1.3-1.4x) |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 2 |
| `02_Common_Teams/knowledge/research/linkedin/R2_li_deeper.md` | N16 slide counts |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | row 52 benchmark posts |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: canvas-design, frontend-design, theme-factory, pdf and pptx for carousel and quote-card briefs (CUE renders the PDF locally), skill-creator for skill gaps.
- `skill-diagram-design` (claude-skill, nice): diagram-design skill — Clean diagrams, timelines and charts for LinkedIn document slides and image posts (LI-21).
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the plan's document slots, the clip picks and the transcript; picks one framework, checklist or numbered lesson from the episode that a buyer would save (L1 F11).
2. Writes the slide plan (## Slides): slide 1 the claim with a specific and the guest's name (the cover is what the feed shows), slide 2 the problem in one sentence, one idea per slide after that, one exact guest quote slide with its time, a summary slide, the last slide with the takeaway and ONE call to action (the full episode or one question).
3. Keeps every slide at 60 words or fewer and large type (24 pt or more at 1080x1350); no slide is a wall of text (L3 R16).
4. Writes the design brief for LI-21 (brand template, a real frame of the guest for the cover, never a changed face, LC-11); CUE renders designs/<folder>/carousel.pdf with the pinned tools (canvas-design, pdf, HyperFrames) on the owner's machine.
5. Writes the document ## Title readers see: '<topic keyword>: <n> <lessons|defaults|steps> from <guest>, <company>' (L3 4.2), 150 characters or fewer.
6. Writes the post text (300-1,200 characters): line 1 with the number and the topic, why we made it, the one slide not to miss, the guest's name (a Page mention only with the guest's recorded yes, LC-10), one question; no link (LD-06).
7. Sets the author from the plan: HOST (with ## Host line, his view) or PAGE (the brand's voice).
8. Writes scripts/LI_doc_<date>_<slug>.md and runs script_check.py; packaging writes the post file (Kind document, Media designs/<folder>/carousel.pdf or the PDF in the edited inbox) and runs pack_check.py (the media spec checks 100 MB, 300 pages, 6-12 pages warned).

## 7. Output

Files: `accounts/<a>/linkedin/scripts/LI_doc_{date}_<slug>.md; accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Slides
### Slide 1 (cover)
<the claim with a specific>. <guest>, <company>. Swipe.
### Slide 2
<the problem in one sentence>
### Slide 3 .. Slide 10
<one idea per slide, 60 words or fewer>
### Slide <last> (CTA)
<takeaway> + <one call to action>

## Title
<topic keyword>: <n> <lessons> from <guest>, <company>

## Post
<300-1,200 characters, one question>
```

## 8. Quality checks

Code: script_check.py (slides 6-12, 60 words, cover claim, one CTA, title) and pack_check.py (Kind document, one PDF, 300-1,200 characters)

LI Manager review (work is rejected if any is false):
- script_check.py and pack_check.py pass.
- 6-12 slides, each 60 words or fewer; the cover states the claim with a specific; the last slide has one CTA.
- A real document title with the topic keyword.
- Post text 300-1,200 characters, one question, no link.
- The guest quote slide matches the transcript word for word.

Common mistakes this role avoids:
- A slide deck that is the episode transcript in pieces.
- A cover that says only the show's name.
- Three CTAs on the last slide.
- Tiny text on a busy background.
- Leaving the document title as 'carousel.pdf'.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each post | Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32) |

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

- No PDF the owner did not approve as part of the post (the PDF's sha256 is in the yes).
- No invented quotes.
- No link in the post.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
