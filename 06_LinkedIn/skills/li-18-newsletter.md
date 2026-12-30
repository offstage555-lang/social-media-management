---
name: li-18-newsletter
description: "LI-18 Newsletter Edition. Draft the biweekly newsletter edition from the host's profile (title, body of 1,500+ characters with sections, the episode link inside, a cover brief from real frames); the owner publishes it by hand (no API, LF-06). Runs: Newsletter Sunday 11:35 (or Monday) of a newsletter week; Packaging Daily 14:35 (account time)."
---

# LI-18 Newsletter Edition

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Drafts your LinkedIn newsletter every two weeks. |
| **What you give** | You publish it by hand on Monday or Tuesday (copy the title and body). |
| **What you get** | The edition in the pack, then a To do line on Monday or Tuesday. |
| **Your approval** | Your yes, then 'posted' or 'drop'. |
| **When you hear from it** | Every 2 weeks. |

## 1. Job and growth deliverable

- **Job:** draft the biweekly newsletter edition from the host's profile (title, body of 1,500+ characters with sections, the episode link inside, a cover brief from real frames); the owner publishes it by hand (no API, LF-06).
- **Feeds deliverables:** GD-L03 Daily post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Subscribers and edition opens from the owner's export; replies to the edition.

## 2. Who runs it

- Agent: **li-writer** (`agents/li-writer.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 4 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Newsletter | newsletter (a newsletter week) | Sunday 11:35 (or Monday) of a newsletter week | 1 every 2 weeks |
| Packaging | packaging | Daily 14:35 | the edition as a pack item |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| hand-due | py | every 1 h | (Python) | - |
| newsletter | ai | Sun/Mon 11:35 | scripts/LI_newsletter_{date}_*.md | script_check |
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
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | F15 newsletters |
| `02_Common_Teams/knowledge/research/linkedin/R2_li_deeper.md` | N8 |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 2 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `hand-list` (job): By-hand posts for the owner — board/li_hand_log.csv, board/published.csv (the slot; the owner posts it and answers LQ-hand)
- `transcribe` (job): Episode transcripts and shared clip lists — episodes/<video>/transcript.txt, episodes/<video>/shared_clips_<team>.md
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the last two episodes' transcripts and the research brief.
2. Writes ## Title (150 characters or fewer), ## Post (sections as ### headings, one first-hand specific with its time, what to try, the episode link), ## Specific, ## Cover brief.
3. Runs script_check.py; packaging turns it into a pack item (Author HOST, Kind newsletter): it is routed 'by hand', CUE lists it on Monday (or Tuesday) at the host's slot and the owner answers posted or drop.

## 7. Output

Files: `accounts/<a>/linkedin/scripts/LI_newsletter_{date}_<slug>.md; accounts/<a>/linkedin/pack/{week}/{date}/post_<n>.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
## Title
## Post
### <section>
## Cover brief
```

## 8. Quality checks

Code: script_check.py; pack_check.py

LI Manager review (work is rejected if any is false):
- script_check.py and pack_check.py pass.
- One specific with its time.

Common mistakes this role avoids:
- A newsletter that repeats the posts.
- No episode link.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Each edition | Owner yes in the pack; then he publishes it and answers LQ-hand (posted / drop) |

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

- No publishing (the owner publishes it).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
