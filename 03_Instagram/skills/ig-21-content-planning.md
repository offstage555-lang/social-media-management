---
name: ig-21-content-planning
description: "IG-21 Content Planner. Turn the strategy and research into a weekly calendar where every slot has a topic, an asset, a deadline and one owner for each task. Runs: Calendar Sunday 10:00; Re-plan on event (account time)."
---

# IG-21 Content Planner

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (for you, 1 minute)

| | |
| --- | --- |
| **What it does** | Turns the approved plan into a calendar: each post's date and time, and the deadline of each step (script, recording, edit, design, approval). |
| **What you give** | Nothing extra. The recording dates come in your Owner To-do. |
| **What you get** | The calendar (sheet + Drive), and the recording and approval dates in the Owner To-do. |
| **Your approval** | The calendar is approved together with the plan (Sunday). |
| **When you hear** | A step is late and a slot must move: the same day. |

## 1. Job and growth deliverable

- **Job:** turn the strategy and research into a weekly calendar where every slot has a topic, an asset, a deadline and one owner for each task.
- **Feeds deliverables:** GD-02 Weekly plan and calendar, GD-05 Published posts and log (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Slots on time (target 90%+); no post published without approval.

## 2. Who runs it

- Lean team agent: **ig-manager**, model **haiku**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Calendar | Inside the weekly-plan job; final once the plan is approved | Sunday 10:00 | 1 a week |
| Re-plan | A step misses its deadline (manual: next weekly-plan, or the IG Manager on CUE's ask) | on event | as needed |

- Skip rule: -
- Limits: -

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Approved plan | accounts/<a>/instagram/plans/IG_plan_*.md | Yes |
| Best times | accounts/<a>/postiz.json slots (account time, per platform; D-23) | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip choice, in/out points, packaging (CL-xx) |
| `03_Instagram/rules/PLAYBOOK.md` | Our Instagram playbook |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `docker` (system, must): Docker (Docker Desktop on Mac, Docker Engine on Linux) — Runs the self-hosted Postiz scheduler stack (Postiz, Postgres, Redis, Temporal) on this machine (D-20).
- `postiz-stack` (system, must): Postiz (self-hosted scheduler) — Every scheduled post on every platform goes through Postiz (D-20): it holds the queue and posts at the slot.
- `postiz-api` (login, must): Postiz admin account and API key — tools/postiz_publish.py talks to Postiz with this key (upload media, schedule posts, read their state). Agents never get it.
- `postiz-public-url` (login, must): Postiz public HTTPS address — Instagram (Meta) downloads the video from Postiz's uploads and the platforms send OAuth callbacks: both need a public https:// address, not localhost.
- `postiz-meta-app` (login, must): Meta developer app for Postiz (Instagram) — Postiz posts to Instagram through your own Meta app (Instagram linked to a Facebook Page).
- `postiz-channel-instagram` (login, must): Instagram channel in Postiz — The Instagram account connected inside Postiz; its channel id goes into accounts/<a>/postiz.json.
- `postiz-youtube-app` (login, nice): Google Cloud OAuth app for Postiz (YouTube) — Postiz uploads YouTube videos and Shorts through your own Google Cloud OAuth client (YouTube team, not built yet).
- `postiz-facebook-app` (login, nice): Meta app for Postiz (Facebook Pages) — Postiz posts to Facebook Pages with the same Meta app (Facebook team, not built yet).
- `postiz-linkedin-app` (login, nice): LinkedIn developer app for Postiz — Postiz posts to LinkedIn profiles and Pages through your own LinkedIn app (the LinkedIn team, 06_LinkedIn, D-37; its tool list has the full steps).
- `input-sheet` (api, must): Input Master Google Sheet (Apps Script web app) — Owner inputs (brief, competitors, Mode) and the Live Activity log (D-09, D-12).
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Recording availability | Chat / Account Brief | When it changes |

## 6. Steps

1. Lists every asset that is ready or will be ready this week.
2. Creates the number of slots allowed by the strategy and the workload.
3. Fills each slot with: date, time (IG-28), format, pillar, topic, angle, source asset, hook idea, CTA and the agent IDs for script, design, caption and SEO.
4. Balances pillars so no pillar repeats in back-to-back posts.
5. Keeps 1 open slot each week for news from IG-02.
6. Works deadlines backward: script 3 days before, edit 2 days before, owner approval 1 day before posting.
7. Marks every dependency, such as 'needs a clip from the owner's model (02_EDITED)'.

## 7. Output

Files: `The slot column of accounts/<a>/instagram/plans/IG_plan_<date>.md (weekly-plan); posting times come from accounts/<a>/postiz.json slots`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
date, time_ist, format, slug, script_due, record_due, edit_due, design_due, approval_due, status
```

## 8. Quality checks

Code: Slot ledger: approval due at least 24 h before posting; every slot has an owner per step

IG Manager review (work is rejected if any is false):
- The week is fully planned within the workload, every slot has an asset, owners and deadlines, and IG-00 has approved it.
- Each slot: date, time (IG-28), format, pillar, topic, demand source, hook source, owners and deadlines.
- Within approved workload; the clip model's lead time respected.
- Tests marked with test cards.

Common mistakes this role avoids:
- Calendars without owners and deadlines for each step.
- Topics with no proof of demand (not from trends, news, questions or past winners).
- Ignoring the clip model's lead time.
- Testing many things at once: one variable per test.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Calendar | With the Sunday plan |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Step late | IG Manager; slot moved; CUE told | Same day |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Steps that are often late get earlier deadlines.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No overfilling the week beyond the workload.
- No slot that depends on an asset nobody has requested.
- No two similar posts in a row.
- Not its job: Set strategy, write scripts or captions, design, or schedule posts.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-22 / designer / IG-26 | Due dates |
| Publisher | Approved slots |
| Owner To-do tab | Recording and approval dates |

## 15. Sources

Old kit IG-21 manual. Slots now come from the post's 'Publish at:' line and accounts/<a>/postiz.json (no slot ledger).
