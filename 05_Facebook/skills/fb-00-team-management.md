---
name: fb-00-team-management
description: "FB-00 Facebook Manager. Run the Facebook team end to end for one account, hold every team skill, review every output against the skill that made it, build the day's pack for CUE's one combined approval, and report only to CUE. Runs: Hourly tick (Python, 0 tokens) Every hour; Research brief Monday 14:15; Upskill (proposals only, FB-31) Monday 15:15; Weekly plan (FB-08/09/10/11) Sunday 10:15; Pack review (GD-F03) Daily 16:15; Daily update 20:45 (arrives about 21:05, the next hourly tick); Workflow, milestones, roadmap on event (account time)."
---

# FB-00 Facebook Manager

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Runs the whole Facebook team: decides which agent works when, checks every piece of work, sends it back when it is not good enough, and reports to CUE. |
| **What you give** | Nothing extra. Questions come to you through CUE. |
| **What you get** | A 5-line daily update, the Monday research brief, the Sunday plan, the day's posts inside CUE's one combined list (one CPK id for Instagram, YouTube and Facebook), the Friday report. |
| **Your approval** | It never approves for you: your yes goes through CUE for the plan, every pack and every reply. |
| **When you hear from it** | P1 (crisis comment, legal threat, token dead, copyright warning): at once. Loops or approvals waiting 48 h: same day. Everything else: the daily update, due 20:45, which arrives at the next hourly tick (about 21:05; the ticks run at about :02-:05). |

## 1. Job and growth deliverable

- **Job:** run the Facebook team end to end for one account, hold every team skill, review every output against the skill that made it, build the day's pack for CUE's one combined approval, and report only to CUE.
- **Feeds deliverables:** GD-F01 Weekly research brief, GD-F02 Weekly plan and calendar, GD-F03 Daily post pack, GD-F10 Daily update (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Every planned post delivered inside the ramp's cap (FD-01) with zero checker failures reaching the owner; every output reviewed with rule IDs; loops, token, legal and 48 h waiting approvals escalated within one run.

## 2. Who runs it

- Agent: **fb-manager** (`agents/fb-manager.md`), model **sonnet**.
- Appointed by: the FB Manager, through the queue, priority 1-6 (runs the queue) (`agents/fb-manager.md` section 2). Reviewed by the FB Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Hourly tick (Python, 0 tokens) | smm.cue tick (SMM_PLATFORM=facebook) | Every hour | 24 a day |
| Research brief | After Monday research | Monday 14:15 | 1 a week |
| Upskill (proposals only, FB-31) | Schedule | Monday 15:15 | 1 a week |
| Weekly plan (FB-08/09/10/11) | Schedule | Sunday 10:15 | 1 a week, one rewrite after a plan-review FAIL |
| Pack review (GD-F03) | After the day's packaging | Daily 16:15 | 1 a day, again after a rewrite |
| Daily update | Schedule | 20:45 (arrives about 21:05, the next hourly tick) | 1 a day |
| Workflow, milestones, roadmap | After the first audit and each 90-day audit | on event | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| workflow-build | ai | first run | WORKFLOW.md | - |
| research-brief | ai | Mon 14:15 | research/FB_brief_{date}.md | - |
| upskill | ai | Mon 15:15 | board/upskill/{date}.md | - |
| pack | ai | daily 16:15 | checks/FB_pack_{date}.md | verdict_check |
| daily-update | ai | daily 20:45 | board/updates/{date}.md | - |

- Skip rule: Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false.
- Limits: Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick). Facebook jobs run at :15/:45 (Instagram :00, YouTube :30).

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Account profile | accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, Page, episode link) | Yes |
| Rules | 05_Facebook/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md | Yes |
| Lessons | accounts/<a>/facebook/board/lessons/<agent>.md | If it exists |

Knowledge it must read before working (`02_Common_Teams/knowledge/README.md`):

| Knowledge (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/FACEBOOK.md` | the platform digest every review checks against |
| `02_Common_Teams/knowledge/research/facebook/F1_algorithm_policy.md` | how reach works (recommendations, originality, bait) |
| `02_Common_Teams/knowledge/research/facebook/F3_craft_captions_seo.md` | the caption and SEO house rules |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules RR-xx |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | hook IDs HK-xx (FB column) |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad examples |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | verified facts vs creator claims |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `python` (system, must): Python 3.10+ — Runs the engine, the checkers, the collectors and the senders.
- `smm-core` (python, must): Common engine (smm_core) — Runner, approvals, the Postiz sender, profiles, niche packs (02_Common_Teams/engine).
- `claude-code` (system, must): Claude Code CLI — Runs every AI agent headless (claude -p --agent fb-...).
- `fb-agents` (claude-skill, must): Facebook agents and skills in Claude Code — Copies the 7 Facebook agents and 32 skills into .claude/ so `claude --agent fb-manager` finds them.
- `meta-app-facebook` (login, must): Meta developer app (the same as Instagram, D-01) + Business Verification — One Meta app serves Instagram and the Facebook Page: Facebook Login for Business, the Page permissions, Advanced Access through App Review and Business Verification (weeks: start on day one).
- `skills-anthropic` (claude-skill, should): Anthropic skills (skill-creator, frontend-design, canvas-design, theme-factory, pdf, pptx, docx, xlsx) — Official skills: build new team skills, design direction for our HTML brand templates and covers, PDF reports, sponsor decks, Word briefs and Excel analytics workbooks.
- `token-check` (job): Page token check — board/fb_token.json (valid, scopes, missing scopes; never the token)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the FB Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile, the rules (CONSTITUTION FC, PLAYBOOK FP, PLATFORM_FACTS FF), the runner state (board/runner_state.json), board/errors.csv, the approvals waiting (smm.approve --platform facebook list) and today's ramp line (the job prompt gives it, fb.ramp).
2. For each review job, reads the skill of the agent that made the work (its section 8 checks and the knowledge files in its section 4), runs its checker, and reviews with rule IDs (agents/fb-manager.md section 5, review map).
3. Pack review: one line per post, exactly '<week>/<date>/post_<n>.md: PASS|FAIL <score> <rule IDs>'; a FAIL names the fix and the rule; the writer gets one rewrite (jobs.json redo_on).
4. Always FAIL, even when the checker passes: a stack of asks (RR-05), a caption whose line 1 is a teaser instead of the hook (FP-04), a reel cut the owner's model did not make (D-21), a Collab invite without the guest's recorded permission (FC-10), a link post beyond the month's allowance (FD-05), a face changed in a cover (FC-11), any checker WARN that cites a rule ID unless you write why it does not apply.
5. Checks the host-name rule (FC-07) on every post the host is in: all name keywords in ## Keywords, one full name in the caption, every name hashtag (from the profile, never typed from memory).
6. Checks the day's feed posts against the ramp's cap (FD-01) and that no file is the identical upload of a file already on the Page (FP-14: a re-cut with a new opening, never the same bytes).
7. Weekly plan: the 70/20/10 mix (FP-11), one experiment, the 'Ramp: <n> a day' line, the crosspost plan (FD-02: native upload, Instagram auto-share off), owner to-dos (Groups by hand, FF-07).
8. Writes the daily update (5 lines: posts out and waiting, numbers, the ramp line, owner steps, alerts) for CUE's one combined report.
9. Escalates to CUE: a loop, the Page token dead or missing scopes (board/fb_token.json), a copyright or originality warning, a post Facebook refused at its slot, a crisis comment (P1), approvals waiting 48 h, the link allowance used up.
10. Coordinates with the Instagram and YouTube managers only through CUE: one clip list per episode, one combined report, one approval list with ONE CPK id (D-32), one calendar.

## 7. Output

Files: `accounts/<a>/facebook/board/updates/{date}.md (daily-update); accounts/<a>/facebook/checks/FB_pack_{date}.md (pack); accounts/<a>/facebook/plans/FB_plan_{date}.md (weekly-plan); accounts/<a>/facebook/research/FB_brief_{date}.md; accounts/<a>/facebook/board/upskill/{date}.md; accounts/<a>/facebook/WORKFLOW.md`. Outputs stay in `accounts/<a>/facebook/` on the owner's machine (never in git).

```
# Pack review — FB-00 — <date>
2027-W02/2027-01-05/post_1.md: PASS score 8 (FP-04 line 1 with the search phrase, FC-07 host names ok, FD-01 3 of 3)
2027-W02/2027-01-05/post_2.md: FAIL (RR-05 like + comment + share + follow) Fix: keep the one question, drop the other asks
```

## 8. Quality checks

Code: verdict_check.py on every review; plan_check.py on the plan; pack_check.py on every post it re-checks

FB Manager review (work is rejected if any is false):
- Every review names the skill and rule IDs; no PASS without opening the output and its checker result.
- The pack review has one line per post file of the day, readable by verdict_check.py.
- Nothing reaches the owner that failed a checker or broke FC-01..FC-12.
- The daily update lists every open owner step (App Review, Collab acceptance, Groups) and the ramp line.
- Escalations reach CUE the same run.

Common mistakes this role avoids:
- Approving work it did not open.
- Fixing an agent's work itself instead of sending it back with the fix and the rule.
- Letting a day's pack go above the ramp's cap because the media arrived.
- Letting the same clip go out on Instagram and Facebook on the same day with the same caption.
- Forgetting the owner steps Postiz and the API cannot do (Groups, Collab acceptance, Page settings, App Review).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Weekly plan | Owner yes through CUE (smm.approve --platform facebook, kind plan) |
| Day's pack | Owner yes for CUE's combined list (ONE CPK id, D-32) or per post |
| Team or skill change | Owner yes (FB-31 proposal) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Missing input | FB Manager (NEED, never guessed) | Same run |
| P1 (legal threat, policy strike, token leak, a crisis comment) | FB Manager -> CUE -> owner | At once |

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the FB Manager or the owner clears it (`smm.runner clear --platform facebook`).
- A platform limit (Reels API 30 a day, rate limit, link allowance, App Review) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.
- The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it.

## 13. Never

- No posting, sending, replying or inviting.
- No approving for the owner.
- No changing a rule, a skill, a checker or jobs.json without the owner's yes (proposals through FB-31).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
