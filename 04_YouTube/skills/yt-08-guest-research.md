---
name: yt-08-guest-research
description: "YT-08 Guest Researcher. Research a confirmed guest from PUBLIC sources only (company pages, talks, podcasts, articles, press, regulator registers) plus the owner's own files, and flag what is missing. Runs: Guest research Next hourly tick (account time)."
---

# YT-08 Guest Researcher

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Researches your confirmed guest from public sources and your own files. |
| **What you give** | Tell CUE the guest is confirmed, with the LinkedIn link; drop any profile PDF you saved in INPUT/04_GUESTS/<name>/. |
| **What you get** | A guest research file within the next hour, with what is missing. |
| **Your approval** | None (internal). |
| **When you hear from it** | Missing facts come to you as questions through CUE. |

## 1. Job and growth deliverable

- **Job:** research a confirmed guest from PUBLIC sources only (company pages, talks, podcasts, articles, press, regulator registers) plus the owner's own files, and flag what is missing.
- **Feeds deliverables:** GD-Y04 Guest interview pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Interview scripts that needed no factual fix from the guest or the owner (target 100%).

## 2. Who runs it

- Agent: **yt-producer** (`agents/yt-producer.md`), model **sonnet**.
- Appointed by: the YT Manager, through the queue, priority 3 (`agents/yt-manager.md` section 2). Reviewed by the YT Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Guest research | A new guest card (owner via CUE: tools/guest_intake.py) | Next hourly tick | 1 per guest |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| guest-research | ai | every 1 h | research/YT_guest_{date}_*.md | research_check |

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
| `02_Common_Teams/knowledge/research/youtube/A4_podcast_b2b.md` | B2B podcast guests |
| `02_Common_Teams/knowledge/platforms/YOUTUBE.md` | section 6 Collabs |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `drive-folders-youtube` (login, must): Drive INPUT folders for YouTube — INPUT/01_VIDEO (raw episode, shared with Instagram), INPUT/02_EDITED/youtube (the owner's model's long cut, Shorts, thumbnails, caption files; D-21), INPUT/04_GUESTS (the owner's own files about a guest).
- `guest-intake` (job): Guest intake (owner via CUE) — inputs/guests/<slug>.md and inputs/guests/<slug>/ (owner files); the LinkedIn URL as an identifier only
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the YT Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Confirmed guest + LinkedIn URL | Chat with CUE -> tools/guest_intake.py | When confirmed |
| Owner's files about the guest | Drive INPUT/04_GUESTS/<slug>/ | Optional |

## 6. Steps

1. Reads the guest card inputs/guests/<slug>.md and the owner's files in inputs/guests/<slug>/ (PDF, notes, and owner_answers.md: his answers to earlier Missing info questions, facts from the owner tagged [Owner]; drop the answered questions from Missing info).
2. Uses the LinkedIn URL ONLY as an identifier: to search the public web for the same name and company. Never opens, fetches or scrapes LinkedIn or any logged-in site (YC-04).
3. Web search: the guest's company page, conference talks, podcast appearances, articles, press releases, regulator or company registers; one [S<n>] per source.
4. Identity check: do the sources describe the same person as the card (name, company, role)? Writes match / unsure.
5. Career and credentials: one claim per line, each with its source tag.
6. Public talks and podcasts: the strongest lines with time stamps (cold-open candidates).
7. Angles for the interview: 3-5, each tied to a source and to an audience question when there is one.
8. Missing info: what could not be found publicly (the owner or the guest confirms; never guessed).

## 7. Output

Files: `accounts/<a>/youtube/research/YT_guest_{date}_<slug>.md`. Outputs stay in `accounts/<a>/youtube/` on the owner's machine (never in git).

```
# Guest research — <slug> — <date>
## Guest
## Identity check
## Career and credentials
- <claim> [S1]
## Public talks and podcasts
## Company and context
## Angles for the interview
## Missing info
## Sources
- [S1] <url>
```

## 8. Quality checks

Code: research_check.py

YT Manager review (work is rejected if any is false):
- Every claim has a source tag; at least 3 public sources or owner files.
- The LinkedIn URL appears only as 'identifier only, not opened'.
- ## Missing info lists the gaps.
- research_check.py passes.

Common mistakes this role avoids:
- Copying a LinkedIn summary from memory or a cached page.
- Mixing two people with the same name (no identity check).
- Unsourced numbers about the guest's company.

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

- No LinkedIn or any logged-in site, no scraping, no people-search sites, no private data (home address, family).
- Public, professional information only.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
