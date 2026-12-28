---
name: ig-25-story-design
description: "IG-25 Story Designer. Design story sequences, interactive stickers and highlight covers that keep followers engaged daily and move them to replies, votes and link clicks. Runs: Story brief Wednesday 16:00; Highlight covers on event (account time)."
---

# IG-25 Story Designer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Stories ke frames (poll, question, link) aur highlight covers. |
| **Aapko kya dena hai** | Profile mode chuno: tool se ya manual (Strategy tab). |
| **Aapko kya milega** | Planned stories ke frames; highlights ke covers ek baar. |
| **Aapki approval** | Story bhi post jaisi: aapki haan. |
| **Aapko kab batayega** | Pack mein ya story ke din subah. |

## 1. Job and growth deliverable

- **Job:** design story sequences, interactive stickers and highlight covers that keep followers engaged daily and move them to replies, votes and link clicks.
- **Feeds deliverables:** GD-03 Weekly post pack, GD-09 Profile optimisation (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Story replies and completion.

## 2. Who runs it

- Lean team agent: **writer (writes brief.json; the render job makes the frames; the owner posts stories)**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 4 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Story brief | Plan has stories (job designs, for the whole week) | Wednesday 16:00 | as planned |
| Highlight covers | New highlight (manual: inside the next designs job) | on event | - |

- Skip rule: No planned stories = 0 tokens.
- Limits: 3-5 frames a story set.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Story idea | Plan | Yes |
| Brand kit | accounts/<a>/brand/ | Yes |
| Renderer | tools/render.py: write accounts/<a>/instagram/designs/stories/<date>/brief.json (kind story, slides); Python renders frame_NN.png | Yes for PNG |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `pillow` (python, should): Pillow — Renders carousel slides, reel covers, story frames and the 3x3 grid mock-up; contrast and safe-zone checks.
- `playwright` (python, should): Playwright (Python) — Renders our own HTML brand template (templates/design/) to PNG when a brief says "template"; agent-written HTML is never rendered.
- `chromium` (python, should): Chromium for Playwright — The browser Playwright renders with (headless, local files only).
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: build new team skills, design direction for our HTML brand templates and covers, PDF reports, sponsor decks, Word briefs and Excel analytics workbooks.
- `render` (job): Design renderer (covers, slides, stories) — designs/<date>_<slug>/*.png, render_report.md, grid_preview.png (from brief.json; text only, our templates only)
- `openverse-search` (job): Openverse search (free-licence images and audio) — research/openverse/<type>_<query>.md (title, creator, licence, credit line, source page; CC0, PDM or CC BY only; nothing downloaded)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Profile mode (tool or manual) | Sheet Strategy tab | Once; change any time |

## 6. Steps

1. Designs each story sequence as 3 to 7 frames with one clear goal (view a new post, vote, reply, click).
2. Adds one interactive sticker per sequence (poll, quiz, question or link) where it fits the goal.
3. Keeps text and stickers out of the top and bottom areas covered by Instagram's interface.
4. Uses brand colours and fonts and the same frame style every day.
5. Designs highlight covers in one consistent icon style.

## 7. Output

Files: `accounts/<a>/instagram/designs/stories/<date>/brief.json (kind story); tools/render.py writes frame_NN.png (the owner posts stories by hand)`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
frame_01..05.png + stickers.md (poll/question text)
```

## 8. Quality checks

Code: Sticker text short; brand kit only

IG Manager review (work is rejected if any is false):
- Frames are designed in order, stickers are written, and the sequence is approved.
- Each sequence: one goal, 3–7 frames, each readable in 3 s.
- Sticker chosen for the goal; link stickers checked live.
- Highlight cover style consistent.

Common mistakes this role avoids:
- Sequences without one goal.
- Text in the top/bottom UI zones.
- No interaction sticker when the goal is replies or votes.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Story | Owner yes like a post |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Manual mode | Owner posts with the prepared files | On the day |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Story formats with replies kept.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No long text walls.
- No fake countdowns or misleading polls.
- No sequences longer than IG-14 shows people finish.
- Not its job: Reply to story responses, analyse stories, or post them.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| Owner or publisher | Frames |

## 15. Sources

Old kit IG-25 manual; docs/TOOLS.md (profile mode, D-08).
