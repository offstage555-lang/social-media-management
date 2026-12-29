---
name: fb-19-cover-brief
description: "FB-19 Cover Brief. Pick each reel's and video's cover from the video's own frames: exact faces, guest and host together podcast-style, shoulders not cut, idle and lightly smiling (never mid-speech), at most 3 words of cover text. Runs: Cover briefs Daily 13:15 (account time)."
---

# FB-19 Cover Brief

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Picks a real, natural frame of you and your guest for every cover. |
| **What you give** | Nothing. |
| **What you get** | Cover briefs with the frame named. |
| **Your approval** | You set or check the cover in Meta Business Suite. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** pick each reel's and video's cover from the video's own frames: exact faces, guest and host together podcast-style, shoulders not cut, idle and lightly smiling (never mid-speech), at most 3 words of cover text.
- **Feeds deliverables:** GD-F03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Views per reel with a picked cover against those without; zero covers with a changed face.

## 2. Who runs it

- Agent: **fb-writer** (`agents/fb-writer.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 4 (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Cover briefs | cover-briefs (new frames) | Daily 13:15 | 1 per new video |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| cover-frames | py | every 3 h | (Python) | - |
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
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | covers |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | section 10 cover tests |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (Reel 3-90 s and 9:16, story 60 s), cover and card frames from our own video.
- `drive-folders-facebook` (login, must): Drive INPUT folders for Facebook — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/facebook (the owner's model's Facebook cuts, the full episode, covers and cards; D-21).
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: build new team skills, design direction for our HTML brand templates and covers, PDF reports, sponsor decks, Word briefs and Excel analytics workbooks.
- `skills-hyperframes` (claude-skill, nice): HyperFrames skills (hyperframes, hyperframes-cli, hyperframes-registry) — How to plan and render covers, title cards and explainer graphics with HyperFrames (pinned at the CLI's tag).
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — Cover text briefs now; LinkedIn posts and X threads for those teams.
- `skill-prompt-master` (claude-skill, nice): Prompt Master skill (prompt-master) — Writes a precise, ready-to-paste prompt for a named AI tool: cover and image-card generators for Facebook reels, videos and cards (FB-19), and prompts for new team agents.
- `cover-frames` (job): Cover and card frames — media/<video>/frames/*.jpg and media/<video>/INDEX.md (real frames only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads media/<video>/frames/INDEX.md (tools/cover_frames.py: real frames every 20 s for a clip, 90 s for an episode).
2. Picks 1-2 frames per video with both people in view, shoulders in, idle and lightly smiling; never mid-speech or awkward.
3. Cover text at most 3 words; never changes, swaps or invents a face (FC-11).
4. Writes the owner step: set the cover in Meta Business Suite when Postiz has no cover field, and recheck both faces.

## 7. Output

Files: `accounts/<a>/facebook/designs/FB_covers_{date}.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
## Frames picked (real frames only, FC-11)
| Frame | Who | Why |
## Cover text
## Owner step
```

## 8. Quality checks

Code: compliance_check.py

FB Manager review (work is rejected if any is false):
- compliance_check.py passes.
- Every frame named exists in media/<video>/frames/.

Common mistakes this role avoids:
- A frame with eyes closed or mouth open mid-word.
- Cropping a shoulder or a face.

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

- No face changes; no AI-generated covers.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
