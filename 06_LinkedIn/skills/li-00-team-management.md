---
name: li-00-team-management
description: "LI-00 LinkedIn Manager. Run the LinkedIn team end to end for one account, hold every team skill, review every output against the skill that made it, keep the two authors (HOST and PAGE) apart, build the day's pack for CUE's one combined approval, and report only to CUE. Runs: Hourly tick (Python, 0 tokens) Every hour; Research brief Monday 14:05; Upskill (proposals only, LI-31) Monday 15:05; Weekly plan (LI-08/09/10/11/12) Sunday 10:05; Pack review (GD-L03) Daily 16:35; Daily update 20:50 (runs at about 21:02, the next hourly tick); Workflow, milestones, roadmap on event (account time)."
---

# LI-00 LinkedIn Manager

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Runs the whole LinkedIn team: decides which agent works when, checks every piece of work, keeps your personal profile and the company Page apart, and reports to CUE. |
| **What you give** | Nothing extra. Questions come to you through CUE. |
| **What you get** | A 5-line daily update, the Monday research brief, the Sunday plan, the day's posts inside CUE's one combined list (one CPK id for every platform, each LinkedIn item marked HOST or PAGE), the Friday report. |
| **Your approval** | It never approves for you (or for the host): your yes goes through CUE for the plan, every pack and every reply. |
| **When you hear from it** | P1 (crisis comment, legal threat, token dead, a LinkedIn restriction): at once. Loops, held sends or approvals waiting 48 h: same day. Everything else: the daily update, due 20:50, which arrives at the next hourly tick (about 21:02). |

## 1. Job and growth deliverable

- **Job:** run the LinkedIn team end to end for one account, hold every team skill, review every output against the skill that made it, keep the two authors (HOST and PAGE) apart, build the day's pack for CUE's one combined approval, and report only to CUE.
- **Feeds deliverables:** GD-L01 Weekly research brief, GD-L02 Weekly plan and calendar, GD-L03 Daily post pack, GD-L10 Daily update (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Every planned post delivered inside the week's cadence (LD-02) with zero checker failures reaching the owner and zero items without an Author line; every output reviewed with rule IDs; loops, tokens, policy notices, held sends and approvals waiting 48 h escalated within one run.

## 2. Who runs it

- Agent: **li-manager** (`agents/li-manager.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 1-6 (runs the queue) (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Hourly tick (Python, 0 tokens) | smm.cue tick (SMM_PLATFORM=linkedin) | Every hour | 24 a day |
| Research brief | After Monday research | Monday 14:05 | 1 a week |
| Upskill (proposals only, LI-31) | Schedule | Monday 15:05 | 1 a week |
| Weekly plan (LI-08/09/10/11/12) | Schedule | Sunday 10:05 | 1 a week, one rewrite after a plan-review FAIL |
| Pack review (GD-L03) | After the day's packaging | Daily 16:35 | 1 a day, again after a rewrite |
| Daily update | Schedule (fixed slot, D-36) | 20:50 (runs at about 21:02, the next hourly tick) | 1 a day |
| Workflow, milestones, roadmap | After the first audit and each 90-day audit | on event | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| workflow-build | ai | first run | WORKFLOW.md | - |
| research-brief | ai | Mon 14:05 | research/LI_brief_{date}.md | - |
| upskill | ai | Mon 15:05 | board/upskill/{date}.md | - |
| pack | ai | daily 16:35 | checks/LI_pack_{date}.md | verdict_check |
| daily-update | ai | daily 20:50 | board/updates/{date}.md | - |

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
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | the platform digest every review checks against |
| `02_Common_Teams/knowledge/research/linkedin/L1_algorithm_policy_api.md` | how reach works (interest graph, AI-slop demotion, saves), policy |
| `02_Common_Teams/knowledge/research/linkedin/L3_craft_seo.md` | section 3 checkable rules R1-R24, section 4 templates |
| `02_Common_Teams/knowledge/research/linkedin/L2_growth_distribution.md` | cadence, authors, the host's daily routine |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | retention rules RR-xx |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | hook IDs HK-xx (LI column) |
| `02_Common_Teams/knowledge/library/GOOD_BAD_EXAMPLES.csv` | good and bad examples (rows 53, 280) |
| `02_Common_Teams/knowledge/research/cross_platform/V_verification.md` | #20-#27 verified facts vs creator claims |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `python` (system, must): Python 3.10+ — Runs the engine, the checkers, the collectors and the senders.
- `smm-core` (python, must): Common engine (smm_core) — Runner, approvals, the Postiz sender, profiles, niche packs (02_Common_Teams/engine).
- `claude-code` (system, must): Claude Code CLI — Runs every AI agent headless (claude -p --agent li-...).
- `li-agents` (claude-skill, must): LinkedIn agents and skills in Claude Code — Copies the 7 LinkedIn agents and 32 skills into .claude/ so `claude --agent li-manager` finds them.
- `token-check` (job): LinkedIn token check — board/li_token.json (per author: ok, scopes, missing scopes, expiry; never the token)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads the profile, the rules (CONSTITUTION LC, PLAYBOOK LP, PLATFORM_FACTS LF), docs/DECISIONS.md (LD), the runner state (board/runner_state.json), board/errors.csv, the approvals waiting (smm.approve --platform linkedin list) and the week's cadence line (the job prompt gives it, li.cadence).
2. For each review job, reads the skill of the agent that made the work (its section 8 checks and the knowledge files in its section 4), runs its checker, and reviews with rule IDs (agents/li-manager.md section 5, review map).
3. Pack review: one line per post, exactly '<week>/<date>/post_<n>.md: PASS|FAIL <score> <rule IDs>'; a FAIL names the fix and the rule; the writer gets one rewrite (jobs.json redo_on).
4. Checks the author first: every item has 'Author: HOST' or 'Author: PAGE' (LD-01); a HOST post is in the host's voice with his own point of view (## Host line, LP-14); a PAGE post speaks as the brand; never the same text on both.
5. Always FAIL, even when the checker passes: a generic or AI-sounding post with no first-hand specific from the transcript (LP-14, LC-12), a line 1 that hides the claim (LP-03), a guest mention without the guest's recorded permission (LC-10), a link in a HOST post (LD-06), a 9:16 file or a clip the owner's model did not cut (LP-11, D-21), a poll on a sensitive topic (LF-05), a changed face (LC-11), any checker WARN that cites a rule ID unless you write why it does not apply.
6. Checks the host-name rule (LC-07) on every HOST post and every post the host is in: all name keywords in ## Keywords, one full name in the post, every name hashtag (from the profile, never typed from memory).
7. Checks the day against the cadence (LD-02): at most one post per author a day, the host's and the Page's weekly counts, no two posts by one author within 24 h; the newsletter only in its week and only by HOST.
8. Weekly plan: the cadence line, about 80% of posts in the topic lane (LP-02), about 4 HOST to 1 PAGE in reach terms (LD-01), one experiment, the crosspost plan (never a reused IG/YT caption), the comment plan (LI-27), owner to-dos (CMA application, newsletter, person tags, Collab invites, profile edits).
9. Writes the daily update (5 lines: posts out and waiting per author, numbers, the cadence line, owner steps including posts and replies by hand and today's comment list, alerts) for CUE's one combined report.
10. Escalates to CUE: a loop, a token dead or a product not granted (board/li_token.json), a policy or restriction notice, a send held after a lost answer (LQ-send), a post refused 3 times, a crisis comment (P1), approvals waiting 48 h, a HOST post waiting for the host's own yes (LQ-host).
11. Coordinates with the Instagram, YouTube and Facebook managers only through CUE: one clip list per episode, one combined report, one approval list with ONE CPK id (D-32), one calendar.

## 7. Output

Files: `accounts/<a>/linkedin/board/updates/{date}.md (daily-update); accounts/<a>/linkedin/checks/LI_pack_{date}.md (pack); accounts/<a>/linkedin/plans/LI_plan_{date}.md (weekly-plan); accounts/<a>/linkedin/research/LI_brief_{date}.md; accounts/<a>/linkedin/board/upskill/{date}.md; accounts/<a>/linkedin/WORKFLOW.md`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
# Pack review — LI-00 — <date>
2027-W02/2027-01-05/post_1.md: PASS score 8 (LD-01 HOST, LP-03 line 1 with a number and the topic, LC-07 host names, LP-14 host line)
2027-W02/2027-01-05/post_2.md: FAIL (LP-14 no first-hand specific, generic AI phrasing) Fix: open on the guest's 33% number from 00:15:42
```

## 8. Quality checks

Code: verdict_check.py on every review; plan_check.py on the plan; pack_check.py on every post it re-checks

LI Manager review (work is rejected if any is false):
- Every review names the skill and rule IDs; no PASS without opening the output and its checker result.
- The pack review has one line per post file of the day, readable by verdict_check.py.
- Every pack item says HOST or PAGE; nothing reaches the owner that failed a checker or broke LC-01..LC-14.
- The daily update lists every open owner step (by-hand posts and replies, LQ questions, the CMA application) and the cadence line.
- Escalations reach CUE the same run.

Common mistakes this role avoids:
- Approving work it did not open.
- Fixing an agent's work itself instead of sending it back with the fix and the rule.
- Letting a second post by one author into a day because the media arrived.
- Letting a PAGE text go out as a HOST post (or the reverse) because the files look alike.
- Passing a polished post with no first-hand specific: LinkedIn demotes generic AI text (LF-12).
- Forgetting the owner steps the API cannot do (newsletter, person tags, Collaborative Posts, comments on others' posts, DMs).

## 9. Approvals

| Item | Approval |
| --- | --- |
| Weekly plan | Owner yes through CUE (smm.approve --platform linkedin, kind plan) |
| Day's pack | Owner yes for CUE's combined list (ONE CPK id, D-32) or per post; a HOST post also the host's own yes when the host is not the owner (LQ-host, LD-03) |
| Team or skill change | Owner yes (LI-31 proposal) |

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

- No posting, sending, replying, commenting, liking or connecting.
- No approving for the owner or the host.
- No browser on linkedin.com, ever (LF-15).
- No changing a rule, a skill, a checker or jobs.json without the owner's yes (proposals through LI-31).
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
