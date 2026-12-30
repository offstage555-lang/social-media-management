---
name: li-21-image-doc-briefs
description: "LI-21 Quote Card and Slide Briefs. Write the design briefs for quote cards, multi-image posts and carousel slides (1080x1350, brand template, real frames, 20 words or fewer on a quote card, exact transcript words); CUE renders them locally. Runs: Drafts Tuesday 10:05; Cover briefs 13:05 on new frames (account time)."
---

# LI-21 Quote Card and Slide Briefs

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Plans your quote cards and slides from real frames. |
| **What you give** | Your brand template once. |
| **What you get** | Briefs that CUE renders. |
| **Your approval** | Part of the post's yes. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the design briefs for quote cards, multi-image posts and carousel slides (1080x1350, brand template, real frames, 20 words or fewer on a quote card, exact transcript words); CUE renders them locally.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Briefs rendered without a redo; zero changed faces.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Drafts | scripts | Tuesday 10:05 | with the carousel drafts |
| Cover briefs | cover-briefs | 13:05 on new frames | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| cover-frames | py | every 3 h | (Python) | - |
| scripts | ai | Tue 10:05 + first run | scripts/LI_text_{date}_*.md / scripts/LI_doc_{date}_*.md / scripts/LI_page_{date}_*.md / scripts/LI_poll_{date}_*.md | script_check |
| cover-briefs | ai | daily 13:05 | designs/LI_covers_{date}.md | compliance_check |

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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R16, R18 |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | quote cards |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (MP4 3 s-30 min, 500 MB, 4:5 for our clips), cover and card frames from our own video.
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: canvas-design, frontend-design, theme-factory, pdf and pptx for carousel and quote-card briefs (CUE renders the PDF locally), skill-creator for skill gaps.
- `skill-diagram-design` (claude-skill, nice): diagram-design skill — Clean diagrams, timelines and charts for LinkedIn document slides and image posts (LI-21).
- `skills-hyperframes` (claude-skill, nice): HyperFrames skills (hyperframes, hyperframes-cli, hyperframes-registry) — How to plan and render covers, title cards and explainer graphics with HyperFrames (pinned at the CLI's tag).
- `cover-frames` (job): Cover and card frames — media/<video>/frames/*.jpg and media/<video>/INDEX.md (real frames only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the slide plan or the quote and the frames index (media/<video>/INDEX.md).
2. Writes each card: the exact words, the frame file, name, role, company, the brand mark.
3. Runs compliance_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/designs/LI_covers_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Quote card
- Exact words: <20 or fewer>
- Frame: media/<video>/frames/<file>
```

## 8. Quality checks

Code: compliance_check.py

LI Manager review (work is rejected if any is false):
- compliance_check.py passes.
- Exact transcript words.

Common mistakes this role avoids:
- Stock photos.
- A generated face.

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

- Never change or invent a face (LC-11).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
