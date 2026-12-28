---
name: yt-28-channel-seo
description: "YT-28 Channel SEO. Keep the channel page findable: name and handle, About text with keywords, channel keywords, links, banner text, featured sections, trailer. Runs: Channel SEO First Monday 16:00 (account time)."
---

# YT-28 Channel SEO

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Keeps your channel page findable. |
| **What you give** | Apply the changes in Studio after your yes. |
| **What you get** | Monthly. |
| **Your approval** | Yes for each change. |
| **When you hear from it** | - |

## 1. Job and growth deliverable

- **Job:** keep the channel page findable: name and handle, About text with keywords, channel keywords, links, banner text, featured sections, trailer.
- **Feeds deliverables:** GD-Y06 Channel and community (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Channel page conversion (subscribers per channel-page view).

## 2. Who runs it

- Agent: **yt-seo** (`agents/yt-seo.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 5 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Channel SEO | channel-seo | First Monday 16:00 | 1 a month |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| channel-seo | ai | Mon 16:00 (first Monday) | plans/YT_channel_seo_{date}.md | compliance_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section F |
| `02_Common_Teams/knowledge/research/youtube/A2_growth.md` | growth |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- None beyond the Claude Code tools in the agent's frontmatter.
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the first audit and the keywords file.
2. Writes the About text (first 150 characters carry the promise and keywords; the host's name from the profile).
3. Channel keywords list; featured sections order; trailer choice.
4. Marks every change as an owner step (Studio > Customisation).

## 7. Output

Files: `accounts/<a>/youtube/plans/YT_channel_seo_{date}.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
## About
## Channel keywords
## Sections
## Owner steps
```

## 8. Quality checks

Code: compliance_check.py

YT Manager review (work is rejected if any is false):
- compliance_check.py passes.
- Every change is listed as an owner step.

Common mistakes this role avoids:
- Changing the handle often.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Channel changes | Owner yes through CUE; the owner applies them in Studio |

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

- No change applied without the owner's yes.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
