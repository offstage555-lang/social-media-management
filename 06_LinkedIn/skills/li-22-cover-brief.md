---
name: li-22-cover-brief
description: "LI-22 Video Cover Brief. Brief each clip's cover and first frame from real frames: the guest and the host both in view, exact faces, shoulders not cut off, an idle, lightly smiling frame (never mid-speech), 6 words or fewer of text. Runs: Cover briefs 13:05 (account time)."
---

# LI-22 Video Cover Brief

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Picks the cover frame for each clip by your rules on faces. |
| **What you give** | Nothing. |
| **What you get** | A brief per clip. |
| **Your approval** | Part of the post's yes. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** brief each clip's cover and first frame from real frames: the guest and the host both in view, exact faces, shoulders not cut off, an idle, lightly smiling frame (never mid-speech), 6 words or fewer of text.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Clips whose cover needed no redo.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Cover briefs | cover-briefs (new frames) | 13:05 | on new media |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| cover-frames | py | every 3 h | (Python) | - |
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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R15 visuals |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | cover rules |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (MP4 3 s-30 min, 500 MB, 4:5 for our clips), cover and card frames from our own video.
- `drive-folders-linkedin` (login, must): Drive INPUT folders for LinkedIn — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/linkedin (the owner's model's 4:5 LinkedIn cuts, covers and quote cards; D-21).
- `skills-hyperframes` (claude-skill, nice): HyperFrames skills (hyperframes, hyperframes-cli, hyperframes-registry) — How to plan and render covers, title cards and explainer graphics with HyperFrames (pinned at the CLI's tag).
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — linkedin-thought-leadership for host and Page posts (picked up by the linkedin- prefix rule), cover-thumbnail-brief for video covers; the repo's scraping, autopilot and DM skills are never installed.
- `skill-prompt-master` (claude-skill, nice): Prompt Master skill (prompt-master) — Writes a precise, ready-to-paste prompt for a cover or quote-card generator from real frames (LI-22), and prompts for new team agents.
- `cover-frames` (job): Cover and card frames — media/<video>/frames/*.jpg and media/<video>/INDEX.md (real frames only)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads media/<video>/INDEX.md (frames by tools/cover_frames.py).
2. Picks one frame per clip by the owner's rules and writes the text.
3. Runs compliance_check.py.

## 7. Output

Files: `accounts/<a>/linkedin/designs/LI_covers_{date}.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Video cover: <clip>
- Frame: <file>
- Text: <6 words>
```

## 8. Quality checks

Code: compliance_check.py

LI Manager review (work is rejected if any is false):
- compliance_check.py passes.
- Both faces exact and in view.

Common mistakes this role avoids:
- A mid-word frame.
- Cut-off shoulders.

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
