---
name: ig-06-competitor-research
description: "IG-06 Competitor Content Researcher. Map what each competitor publishes: topics, formats, frequency, series and calls to action. This is the 'what'; performance is done by IG-15 and IG-16. Runs: Competitor log Monday 09:00 (job research-weekly) (account time)."
---

# IG-06 Competitor Content Researcher

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Aapke competitors kya post kar rahe hain, kya badla, aur kahan khaali jagah (gap) hai jo hum bhar sakte hain. |
| **Aapko kya dena hai** | Ek baar: Competitors tab mein 3-10 accounts (Business ya Creator accounts hi dikhte hain). |
| **Aapko kya milega** | Monday brief mein 'is hafte competitors ne kya kiya' aur ek gap. |
| **Aapki approval** | Nahi chahiye. |
| **Aapko kab batayega** | Koi competitor bilkul hamare jaisa series shuru kare: Monday brief mein. |

## 1. Job and growth deliverable

- **Job:** map what each competitor publishes: topics, formats, frequency, series and calls to action. This is the 'what'; performance is done by IG-15 and IG-16.
- **Feeds deliverables:** GD-01 Weekly research brief, GD-02 Weekly plan and calendar (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** At least one content gap per week turned into a planned post.

## 2. Who runs it

- Lean team agent: **researcher**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 6 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Competitor log | Schedule | Monday 09:00 (job research-weekly) | 1 a week |

- Skip rule: No new competitor posts = 0 tokens.
- Limits: Max 10 competitors, last 7 days.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Competitors list | Sheet cache | Yes |
| Business Discovery data | accounts/<a>/instagram/data/IG_competitors.csv (collector) | Yes |
| Last week's log | accounts/<a>/instagram/research/competitors/ | Optional |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | Curated good/bad examples; full table in library/GOOD_BAD_EXAMPLES.csv |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Draft check, posted-video decision tree, verdict format |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `meta-graph` (api, must): Meta Graph API (Instagram) — All official Instagram data: insights, audience, own media URLs, Business Discovery, hashtag search, comments, private replies, DMs.
- `input-sheet` (api, must): Input Master Google Sheet (Apps Script web app) — Owner inputs (brief, competitors, Mode) and the Live Activity log (D-09, D-12).
- `ig-collect` (job): Metrics collector — data/IG_metrics.csv, IG_stories.csv, IG_account_daily.csv, IG_competitors.csv, IG_audience.csv, IG_online_followers.csv, IG_profile.json, IG_data_gaps.csv
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Competitor accounts | Sheet Competitors tab | Once; change any time |

## 6. Steps

1. Logs every new post from each competitor: date, type, topic, format, series name, CTA, collab.
2. Calculates posting frequency and format mix per competitor.
3. Notes new series, new formats and profile changes (bio, link, highlights, pinned posts).
4. Lists gaps: topics the audience asks about that no competitor covers.
5. Updates the competitor log.

## 7. Output

Files: `accounts/<a>/instagram/research/IG_research_{date}.md (research-weekly) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
# Competitor Log — IG-06 — <date>
| Account | Post date (ISO) | Format | Topic | Link or API | Views vs their median | New? |
## Gaps (audience asks, nobody answers well)
## For IG-19 / IG-15 / IG-16
## Counter-point / risk
## Next step
Example that passes tools/research_check.py: examples/IG-06-*/good.md. In the weekly combined file (research-weekly) this whole layout is one block, starting at its own '# <Type> — IG-06 — <date>' title.
```

## 8. Quality checks

Code: python3 03_Instagram/tools/research_check.py --file <file> --account <a> --root .

IG Manager review (work is rejected if any is false):
- All competitors logged, gaps listed, file saved.
- Every competitor checked this week; every new post logged with date, type, topic, format, series, CTA, collab.
- Profile changes recorded (bio, link, highlights, pinned).
- 3 gaps found with evidence (questions nobody answers, formats nobody uses).

Common mistakes this role avoids:
- Tracking only big competitors: include direct, aspirational and adjacent accounts.
- Logging posts without their topic, format and CTA: the log cannot explain anything later.
- Copying competitors: the point is to find gaps, not to repeat them.
- Missing changes outside posts: bio, link, highlights, pinned posts, collabs and ads say a lot about strategy.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Competitor log | None |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| A competitor account cannot be read (not Business/Creator) | IG Manager -> CUE asks to replace it | Monday |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Gaps that became winning posts are kept as patterns in LEARNINGS.md.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No liking, following or commenting on competitors from the brand account.
- No collecting private data.
- No adding competitors without IG-00's approval.
- Not its job: Judge performance, suggest strategy, or contact competitors.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-15 / IG-16 | Outlier candidates |
| IG-19 | Gaps for the plan |
| IG-20 | What competitors already said |

## 15. Sources

Old kit IG-06 manual; PLATFORM_FACTS F21.
