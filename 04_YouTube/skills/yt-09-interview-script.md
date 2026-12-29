---
name: yt-09-interview-script
description: "YT-09 Interview Script Writer. Turn the guest research into an optimised 1-hour interview script: a cold open that hooks in the first 30 s, a segment plan with a retention beat every 3-5 minutes, 25-40 questions with follow-ups, story prompts, tension and payoff, CTA placement and a chapters plan. Runs: Interview script Next hourly tick (account time)."
---

# YT-09 Interview Script Writer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Writes the full interview script for your guest. |
| **What you give** | Nothing more than the confirmed guest. |
| **What you get** | The script and your prep sheet before the recording day. |
| **Your approval** | Not needed; you read it before recording. |
| **When you hear from it** | If it fails review twice, CUE asks you. |

## 1. Job and growth deliverable

- **Job:** turn the guest research into an optimised 1-hour interview script: a cold open that hooks in the first 30 s, a segment plan with a retention beat every 3-5 minutes, 25-40 questions with follow-ups, story prompts, tension and payoff, CTA placement and a chapters plan.
- **Feeds deliverables:** GD-Y04 Guest interview pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Long-video retention at 0:30 and average view % against our own median; drop points that match a planned beat.

## 2. Who runs it

- Agent: **yt-producer** (`agents/yt-producer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Interview script | Guest research done (INTERVIEW_TODO) | Next hourly tick | 1 per guest, one rewrite after a FAIL |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| interview-script | ai | every 1 h | scripts/YT_interview_{date}_*.md / scripts/YT_interview_{date}-r*_*.md / scripts/YT_record_{date}_*.md | script_check |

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
| `02_Common_Teams/knowledge/research/youtube/A3_packaging_seo.md` | section C hooks, D retention, 4.5 cold open template |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | HK-08..HK-10 |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules |
| `02_Common_Teams/knowledge/research/cross_platform/round3_good_bad/C8_longform.md` | long-form good and bad |
| `02_Common_Teams/knowledge/research/youtube/A4_podcast_b2b.md` | podcast interviews |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `guest-intake` (job): Guest intake (owner via CUE) — inputs/guests/<slug>.md and inputs/guests/<slug>/ (owner files); the LinkedIn URL as an identifier only
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the guest research, the weekly research (audience questions, keywords), HOOK_BANK and our last episode reviews (YT-15 '## For YT-09').
2. Writes the episode promise: one sentence the title, thumbnail and cold open all keep.
3. Cold open (0:00-0:30): 'Hook:' line from the guest's own words, guest speaking by 0:10, host's one-line frame with the main search phrase, the open question; no greeting, no subscribe ask.
4. Segment plan: a timed row at least every 5 minutes (none closer than 3) to the planned length, each naming its retention beat (story, reveal, tension, payoff, reset).
5. Questions: 25-40, numbered Q1..Qn, each with a 'Follow-up:' line; no 'tell us about yourself'.
6. Story prompts (at least 3) and at least 2 'Tension:' -> 'Payoff:' pairs placed in the segment plan.
7. CTA placement: at most 3 asks, none before 1:00; sponsor read only with 'Paid promotion: yes'.
8. Chapters plan: 00:00 first, keyword-clear labels; sources ([S<n>], LinkedIn only as identifier).
9. Applies last episodes' feedback: a segment where retention dropped is shortened or moved.
10. A rewrite after a FAIL review is a new file YT_interview_<date>-r<n>_<slug>.md (n = 2, 3, ...; never overwrite an older version) that fixes exactly what the review says (one rewrite; then the YT Manager escalates).

## 7. Output

Files: `accounts/<a>/youtube/scripts/YT_interview_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# Interview script — <slug> — <date>
Guest: <name>
Length: 60 min
## Episode promise
## Cold open (0:00-0:30)
## Segment plan
## Questions
Q1. ...
   Follow-up: ...
## Story prompts
## Tension and payoff
## CTA placement
## Chapters plan
## Sources
```

## 8. Quality checks

Code: script_check.py

YT Manager review (work is rejected if any is false):
- script_check.py passes (cold open, beats every 3-5 min, 25-40 questions with follow-ups, CTAs after 1:00, chapters).
- Every factual question is tied to a source in the research.
- The cold open's hook is the guest's real line or a planned question, never an invented quote.

Common mistakes this role avoids:
- A slow intro (host biography, sponsor, 'welcome back').
- Questions the guest already answered in every other podcast (no new angle).
- Payoff of the cold open's question too early (before 30% of the episode).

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

- No invented quotes.
- No questions that push the guest into legal or niche-pack risk.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
