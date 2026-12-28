---
name: yt-10-host-prep
description: "YT-10 Host Prep and Recording Tips. Give the host a one-page prep sheet for the recording day: the exact first 30 seconds, recording tips that make good thumbnail frames and clean Shorts, a do-not-say list and guest logistics. Runs: Host prep Same run (account time)."
---

# YT-10 Host Prep and Recording Tips

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | A one-page sheet for your recording day. |
| **What you give** | Record by the date on the sheet. |
| **What you get** | With the script, before the recording. |
| **Your approval** | None. |
| **When you hear from it** | CUE reminds you a day before. |

## 1. Job and growth deliverable

- **Job:** give the host a one-page prep sheet for the recording day: the exact first 30 seconds, recording tips that make good thumbnail frames and clean Shorts, a do-not-say list and guest logistics.
- **Feeds deliverables:** GD-Y04 Guest interview pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Recordings that needed no re-shoot of the cold open; thumbnails made from real frames on the first try.

## 2. Who runs it

- Agent: **yt-producer** (`agents/yt-producer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Host prep | With the interview script | Same run | 1 per guest |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| interview-script | ai | every 1 h | scripts/YT_interview_{date}_*.md / scripts/YT_interview_{date}-r2_*.md / scripts/YT_record_{date}_*.md | script_check |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, timezone, posting window, channel) | Yes |
| Rules | 04_YouTube/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/youtube/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/research/youtube/A4_podcast_b2b.md` | section 6 production checklist |
| `02_Common_Teams/knowledge/research/youtube/R2_yt_shorts_editing.md` | editing for Shorts |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `guest-intake` (job): Guest intake (owner via CUE) — inputs/guests/<slug>.md and inputs/guests/<slug>/ (owner files); the LinkedIn URL as an identifier only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Title line '# Host prep — <slug> — record by YYYY-MM-DD' (the recording date from the guest card; CUE's report shows it).
2. First 30 seconds (say exactly): the host's lines only, never the guest's.
3. Recording tips: two cameras (wide two-shot and tight singles), eyes in the top third, 5 seconds of idle light smiles at start and end (thumbnail and Shorts-cover frames), room tone, backup recorder, full-sentence answers, on-camera consent to publish and clip.
4. Do not say: greetings, subscribe asks in the first minute, niche-pack blocked phrases.
5. Guest logistics: topics (not questions) two days before; the guest's channel for a Collab invite (consent first).
6. File name: the owner saves the raw recording as INPUT/01_VIDEO/<slug>_<anything>.mp4 (e.g. <slug>_ep1.mp4): CUE's record-by reminder clears itself when that file lands.

## 7. Output

Files: `accounts/<a>/youtube/scripts/YT_record_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# Host prep — <slug> — record by <date>
## First 30 seconds (say exactly)
## Recording tips
## Do not say
## Guest logistics
```

## 8. Quality checks

Code: script_check.py

YT Manager review (work is rejected if any is false):
- script_check.py passes (title line, 4 sections, 5+ tips).
- Only the host's lines are scripted word for word.

Common mistakes this role avoids:
- Scripting what the guest must say.
- Tips about gear the owner does not have (read PROFILE.md).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Output | None: internal, reviewed by the YT Manager |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | YT Manager (NEED, never guessed) | Same run |
| P1 (legal, policy strike, token leak) | YT Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the YT Manager or the owner clears it (`smm.runner clear --platform youtube`).
- A platform limit (quota, upload bucket, audit lock) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (YT-33) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No lines written for a guest to say.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
