---
name: li-23-media-format-check
description: "LI-23 Media Format Check. Check every media file against LinkedIn's limits before the owner sees it: MP4 3 s-30 min and 500 MB, images under 36,152,320 pixels, PDF 100 MB and 300 pages, our 4:5 canvas, 6-12 carousel pages. Runs: Packaging Daily 14:35 (account time)."
---

# LI-23 Media Format Check

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Makes sure every file fits LinkedIn's limits. |
| **What you give** | Nothing. |
| **What you get** | Only a problem line when a file does not fit. |
| **Your approval** | None. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** check every media file against LinkedIn's limits before the owner sees it: MP4 3 s-30 min and 500 MB, images under 36,152,320 pixels, PDF 100 MB and 300 pages, our 4:5 canvas, 6-12 carousel pages.
- **Feeds deliverables:** GD-L09 Reviews and audits (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Zero sends refused for media.

## 2. Who runs it

- Agent: **li-auditor** (`agents/li-auditor.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging | Daily 14:35 | every post with media |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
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
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | LF-03, LF-04 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `ffmpeg` (system, must): FFmpeg and ffprobe — Video facts for the publish spec (MP4 3 s-30 min, 500 MB, 4:5 for our clips), cover and card frames from our own video.
- `skill-ffmpeg-format` (claude-skill, nice): cm-ffmpeg-format skill (ours) — Our own rules for ffmpeg-skill: reformat a finished clip to 4:5 or fix loudness, never cut (D-21).
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the media spec results (li.media_spec via pack_check.py and the publisher).
2. Fails a 9:16 clip and any limit breach; warns on a non-4:5 ratio or a deck outside 6-12 pages.
3. Asks the owner's model for a new cut through CUE (never edits a file).

## 7. Output

Files: `accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md (checked)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
pack_check.py output
```

## 8. Quality checks

Code: pack_check.py (media_spec)

LI Manager review (work is rejected if any is false):
- Every media file checked.

Common mistakes this role avoids:
- Passing a 9:16 file.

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

- No editing media (D-21).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
