---
name: li-24-publishing
description: "LI-24 Publisher (Python) and Posting Rules. Know how an approved post goes out (one sender per post: Postiz linkedin / linkedin-page, the REST fallback, or the owner by hand), what can stop it (PAUSE, the yes expired, the host's yes missing, the guest's yes missing, a channel or token missing, a lost answer) and report it. Runs: Hourly Every hour (account time)."
---

# LI-24 Publisher (Python) and Posting Rules

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | Explains how and when each approved post goes out. |
| **What you give** | For posts routed by hand: you post them and answer posted or drop. |
| **What you get** | Lines in the daily update. |
| **Your approval** | Nothing beyond the pack yes. |
| **When you hear from it** | When something is stuck. |

## 1. Job and growth deliverable

- **Job:** know how an approved post goes out (one sender per post: Postiz linkedin / linkedin-page, the REST fallback, or the owner by hand), what can stop it (PAUSE, the yes expired, the host's yes missing, the guest's yes missing, a channel or token missing, a lost answer) and report it.
- **Feeds deliverables:** GD-L05 Published posts (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Approved posts out at their author's slot; zero duplicates; held sends answered the same day.

## 2. Who runs it

- Agent: **li-manager** (`agents/li-manager.md`), model **sonnet**.
- Appointed by: the LI Manager, through the queue, priority 2 (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Hourly | publish-due, api-publish, hand-due (Python) | Every hour | - |

| Job (team/jobs.json) | Kind | When (account time) | Output | Checker |
| --- | --- | --- | --- | --- |
| publish-due | py | every 1 h | (Python) | - |
| api-publish | py | every 1 h | (Python) | - |
| hand-due | py | every 1 h | (Python) | - |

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
| `06_LinkedIn/rules/PLATFORM_FACTS.md` | LF-01, LF-02, LF-13, LF-14 |
| `02_Common_Teams/knowledge/platforms/LINKEDIN.md` | section 12 |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; jobs are Python runs whose output files the agent reads):

- `li-developer-app` (login, must): LinkedIn developer app (Share on LinkedIn, OpenID Connect; Advertising API for Postiz) — One LinkedIn developer app for the host's profile and Postiz: products Share on LinkedIn (w_member_social, self-serve), Sign In with LinkedIn using OpenID Connect, and the Advertising API request Postiz needs to refresh tokens (it may be refused for a gambling-related brand under the gambling-ads policy: then the host token is renewed by hand every 60 days, LF-14).
- `li-org-token` (login, should): Community Management API app for the company Page — Page posting, Page comments and Page statistics by API (w_organization_social, r_organization_social, rw_organization_admin): a NEW app with no other product, for a registered legal organisation, a business email, the Page super admin's verification; Development tier first (500 calls a day), Standard tier with a screencast per use case.
- `li-member-token` (login, nice): Host member token for the REST fallback — LI_MEMBER_TOKEN (w_member_social from Share on LinkedIn) and LI_MEMBER_URN (urn:li:person:<id>, the OpenID 'sub') for the API fallback sender, polls and host replies; r_member_postAnalytics too if LinkedIn grants it (member post numbers).
- `postiz-channel-linkedin` (login, must): LinkedIn profile connected in Postiz — The Postiz channel for the host's personal profile (accounts/<a>/postiz.json channels.linkedin); posts of the other author never go to it (LD-01).
- `postiz-channel-linkedin-page` (login, should): LinkedIn Page connected in Postiz — The Postiz channel for the company Page (accounts/<a>/postiz.json channels.linkedin-page); posts of the other author never go to it (LD-01).
- `drive-folders-linkedin` (login, must): Drive INPUT folders for LinkedIn — INPUT/01_VIDEO (the raw episode, shared) and INPUT/02_EDITED/linkedin (the owner's model's 4:5 LinkedIn cuts, covers and quote cards; D-21).
- `postiz-sender` (job): Postiz LinkedIn sender (linkedin / linkedin-page) — board/published.csv, board/postiz_log.csv (Python only; the approved version only; the post's own author's channel)
- `api-sender` (job): LinkedIn REST API fallback sender — board/li_api_log.csv, board/published.csv (post URNs; only posts routed 'api')
- `hand-list` (job): By-hand posts for the owner — board/li_hand_log.csv, board/published.csv (the slot; the owner posts it and answers LQ-hand)
- `host-yes` (job): The host's own yes (PIN) — board/li_host_yes.csv (by host-pin), board/li_host_pin_events.csv (sets, resets, wrong tries); the PIN verifier only in accounts/<a>/.env (LI_HOST_PIN_VERIFIER, the local secrets store); run by the host himself, never by an agent or from CUE's chat
- `token-check` (job): LinkedIn token check — board/li_token.json (per author: ok, scopes, missing scopes, expiry; never the token)
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Nothing | - | - |

## 6. Steps

1. Reads board/published.csv, postiz_log.csv, li_api_log.csv, li_hand_log.csv (Python only).
2. Reports posts waiting just in time, routed by hand (the owner's To do), held after a lost answer (LQ-send) and refused ones.
3. Never runs a sender.

## 7. Output

Files: `accounts/<a>/linkedin/board/updates/{date}.md (publishing lines)`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
- <post>: <author> <sender> <state>
```

## 8. Quality checks

Code: -

LI Manager review (work is rejected if any is false):
- Every waiting post has its reason in the daily update.

Common mistakes this role avoids:
- Asking the owner to resend without the exact word.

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

- Agents never run senders or get tokens.
- Not its job: -
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
