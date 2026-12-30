---
name: li-16-video-posts
description: "LI-16 Clip Posts. Write the post for each 4:5 clip the owner's model delivered: 300-1,200 characters, line 1 with the claim and a specific, who the guest is, what the clip shows, the host's line, one question; a video title; never the Shorts caption. Runs: Packaging Daily 14:35 (account time)."
---

# LI-16 Clip Posts

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the post for each LinkedIn clip. |
| **What you give** | Your model's 4:5 cuts. |
| **What you get** | One post per clip in the pack. |
| **Your approval** | Your yes in the pack. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** write the post for each 4:5 clip the owner's model delivered: 300-1,200 characters, line 1 with the claim and a specific, who the guest is, what the clip shows, the host's line, one question; a video title; never the Shorts caption.
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Saves and sends per 1,000 impressions and watch time per clip against the median.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 3 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Packaging | packaging (a new cut in INPUT/02_EDITED/linkedin) | Daily 14:35 | one per clip, within the cadence |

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
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | R17 video, 4.3-4.4 templates |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | CL-59 |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F14 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-ootto-text` (claude-skill, nice): Content text skills (cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy) — linkedin-thought-leadership for host and Page posts (picked up by the linkedin- prefix rule), cover-thumbnail-brief for video covers; the repo's scraping, autopilot and DM skills are never installed.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the clip pick, the transcript around it and the media file name.
2. Writes the post (Kind video, Media the exact file, ## Title, ## Topic, ## Specific, ## Host line for HOST).
3. Notes burned-in captions in the post only when true.
4. Runs pack_check.py (the media spec: MP4, 3 s-30 min, 500 MB; 4:5 warned, 9:16 failed).

## 7. Output

Files: `accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
Author: HOST
Kind: video
Media: <file>
## Post
## Title
```

## 8. Quality checks

Code: pack_check.py

LI Manager review (work is rejected if any is false):
- pack_check.py passes.
- The post says only what the clip says.

Common mistakes this role avoids:
- Pasting the YouTube Shorts caption.
- A 9:16 file.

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

- No cutting.
- No link.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
