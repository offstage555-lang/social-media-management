---
name: ig-24-reel-cover
description: "IG-24 Reel Cover Designer. Design the cover image for each reel so it makes people tap in the Reels tab and keeps the profile grid clean and consistent. Runs: Cover brief Wednesday 16:00 (account time)."
---

# IG-24 Reel Cover Designer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har reel ke liye 2 cover options (profile grid mein achhe dikhe). |
| **Aapko kya dena hai** | Kuch nahi (brand kit se kaam chalta hai). |
| **Aapko kya milega** | Pack mein har reel ke 2 cover, aap ek chuno. |
| **Aapki approval** | Cover chunna post approval ka hissa hai. |
| **Aapko kab batayega** | Pack mein. |

## 1. Job and growth deliverable

- **Job:** design the cover image for each reel so it makes people tap in the Reels tab and keeps the profile grid clean and consistent.
- **Feeds deliverables:** GD-03 Weekly post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Profile grid looks consistent; cover A/B result over time.

## 2. Who runs it

- Lean team agent: **writer (writes brief.json; the render job makes cover_a/cover_b for review)**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Cover brief | Script reviewed (job designs) | Wednesday 16:00 | per reel |

- Skip rule: No reel = 0 tokens.
- Limits: 2 options per reel.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Edited reel frame | The owner's model's edited reel in INPUT/02_EDITED/instagram (D-21) | Yes |
| Hook and title | Script | Yes |
| Brand kit | accounts/<a>/brand/ | Yes |
| Cover frame candidates with a clear face | accounts/<a>/instagram/media/edited_<file>/cover_candidates/ (tools/media_frames.py) | Yes |
| Renderer | tools/render.py: write accounts/<a>/instagram/designs/<date>_<slug>/brief.json (kind cover, title, frame); Python renders cover_a/cover_b and grid_preview.png | Yes for PNG |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | Retention rules by zone (RR-xx) |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | What the owner likes and rejects |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Frames from our reels, cover frames, video specs (ratio, size, length) and loudness.
- `scenedetect` (python, should): PySceneDetect — Cut points in our reels, so the auditor sees one frame per shot.
- `opencv` (python, should): OpenCV (headless) — Face detection to pick cover frames with a clear face (ig-24).
- `pillow` (python, should): Pillow — Renders carousel slides, reel covers, story frames and the 3x3 grid mock-up; contrast and safe-zone checks.
- `hyperframes-cli` (system, nice): HyperFrames CLI — Renders HTML compositions to MP4/PNG locally: covers, title cards, quote cards, explainer inserts (YouTube thumbnails and Shorts covers when that team starts).
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: build new team skills, design direction for our HTML brand templates and covers, PDF reports, sponsor decks, Word briefs and Excel analytics workbooks.
- `skills-hyperframes` (claude-skill, nice): HyperFrames skills (hyperframes, hyperframes-cli, hyperframes-registry) — How to plan and render covers, title cards and explainer graphics with HyperFrames (pinned at the CLI's tag).
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — Cover text briefs now; LinkedIn posts and X threads for those teams.
- `skill-prompt-master` (claude-skill, nice): Prompt Master skill (prompt-master) — Writes a precise, ready-to-paste prompt for a named AI tool: YouTube Studio's own cover/thumbnail "Get suggestions" / "Ask something" box, image tools, and prompts for new team agents.
- `google-drive` (system, must): Google Drive for Desktop — Syncs the Drive INPUT folders to the Mac (video, edited media, photos).
- `drive-folders` (login, must): Drive INPUT folders — Tells the system where INPUT/01_VIDEO, 02_EDITED and 03_PHOTO are on this machine (D-16, D-21: finished clips from the owner's own model land in 02_EDITED; Postiz gets the file uploaded, no public link needed).
- `media-frames` (job): Own media frames, transcript, cover candidates — media/<id>/ (frames/t00..t03.jpg, cuts/, cover_candidates/, transcript.txt, info.json) and media/INDEX.md
- `render` (job): Design renderer (covers, slides, stories) — designs/<date>_<slug>/*.png, render_report.md, grid_preview.png (from brief.json; text only, our templates only)
- `spec-check` (job): Publish spec check — refusal or warnings in publish-due's note (ratio, size, duration, loudness, cover)
- `openverse-search` (job): Openverse search (free-licence images and audio) — research/openverse/<type>_<query>.md (title, creator, licence, credit line, source page; CC0, PDM or CC BY only; nothing downloaded)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Pick A or B | Pack approval | With each day's pack |

## 6. Steps

1. Picks a frame with a clear face and strong expression, or a clean background for text.
2. Writes a cover headline of maximum 5 words that matches the hook.
3. Designs at 1080 x 1920 and keeps all text inside the centre area that survives the grid crop.
4. Uses the same layout for every reel in a series.
5. Makes 2 options and previews both in a grid mock-up with the last 9 posts.

## 7. Output

Files: `accounts/<a>/instagram/designs/<date>_<slug>/brief.json (kind cover); tools/render.py writes cover_a.png, cover_b.png (review only: the reel's cover is its 'Cover frame:')`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
cover_a.png, cover_b.png (1080x1920, title inside the 3:4 grid crop)
```

## 8. Quality checks

Code: Title text inside the grid crop; 3-5 words; matches the hook

IG Manager review (work is rejected if any is false):
- Two cover options and the grid preview are saved and one is approved.
- 2 options per reel; text ≤ 5 words; readable at grid size.
- Matches the hook and the series style.

Common mistakes this role avoids:
- Covers that are unreadable in the grid crop (center 1:1 / 3:4).
- Covers that promise a different reel.
- A grid that looks random: covers keep one style per series.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Cover | With the final post |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| No usable frame | Writer asks for one through CUE (the clip model's next cut) | Wednesday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Cover picks and results tracked.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No misleading covers.
- No text near the edges where Instagram crops or puts buttons.
- No random styles that break the grid.
- Not its job: Edit the reel, write the caption, or choose which reel to post.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| Post pack | Covers |

## 15. Sources

Old kit IG-24 manual.
