# Agent Master Standard (owner clause C-54, v1.0, 17 Dec 2026)

> **Partly historical (2026-12-25).** Written for the old kit: `hive.py`, `hive/config.json`, the 15-minute tick and its run budgets are now `smm.runner` (hourly tick at :02, max 3 AI runs a tick and 40 a day, `03_Instagram/team/jobs.json`), `smm.registry` (retry once, then blocked, loop freeze after 3 fails) and `smm.queue`. Where this file and the code differ, the code and `03_Instagram/docs/DECISIONS.md` win. IDs here (D01-D36 = deadlocks) are not the decisions D-01..D-23.

The owner asked for every agent to become a master, one at a time. An agent is a **master** only when every point below is true. "Prompt written" is not mastery. Progress is tracked per team when its pilot starts (a team's `docs/MASTER_PROGRESS.md`, made then).

## The 10 points

| # | Point | What it means | Proof |
|---|---|---|---|
| 1 | One clear job | Purpose, when it runs, inputs, outputs and what it does NOT do, in plain words | AGENT.md |
| 2 | Craft knowledge | A role playbook built from current, dated sources: frameworks, rules of thumb, numbers with their source, and myths to ignore | SKILL.md "Sources checked" list with dates |
| 3 | Decision rules | How it chooses between options (scores, thresholds, tie-breaks), so two runs on the same input choose alike | Rubric in SKILL.md |
| 4 | Fixed output format | A template that the next agent and the checker can both read | Template + example files |
| 5 | Good and bad examples | At least one example of each, written for this account type, with the reason | `examples/` folder |
| 6 | Code checks | Every rule that can be checked by a script IS checked by a script, and the router refuses a hand-off that fails it | `03_Instagram/tools/<checker>.py` + the runner's quality gate (jobs.json "check") |
| 7 | Golden tests | Test files with a good and a bad sample; the checker must pass the good one and fail the bad one | `03_Instagram/tests/tools/test_<checker>.py` |
| 8 | Self-check and challenge | A scored self-check before every hand-off, and the right to push back on a weak brief (R14-R21) | AGENT.md "Self-check" |
| 9 | Learning loop | It reads results for its own work and writes what it learns (knowledge base), with the metric it owns | "Learning" section + metric |
| 10 | Pilot proof | It has run on the real account, and the owner or CUE has reviewed its first 5 outputs. Until then the status is "Master v1, pilot pending" | MASTER_PROGRESS.md |

## Process for each agent
1. Read the current agent files and list the gaps against the 10 points.
2. Research the role's craft (current year, dated sources, official sources first, vendor blogs labelled as such).
3. Rewrite the playbook and the agent file. Keep the honeycomb routes and file paths unchanged, so the other agents do not break.
4. Build the checker and the golden tests. Wire the checker into the runner (`team/jobs.json` "check", run by `smm.runner`).
5. Run all tests. Update MASTER_PROGRESS.md and the CHANGELOG. Commit and push.
6. Tell the owner in plain words what changed, and what he will see differently.
7. After 5 real outputs, review them and mark the agent "Master v1 (proven)", or fix it.

## Rules
- Mastery never loosens a safety rule (C-43, Instagram CONSTITUTION C7, compliance_check.py).
- Third-party skills (D-26) are help, never rules, on every team: official APIs and public pages only; no scrapers or scraping MCPs (firecrawl, Apify, PhantomBuster, ScrapeCreators), no browser cookies, no yt-dlp; no posting tool or skill (x-api, crosspost ...): posting only through our Postiz sender after the owner's yes; brand context only from `accounts/<a>/PROFILE.md` and `config.json`; no skill skips an owner-approval step.
- Numbers that come from vendor blogs are labelled "industry guidance, not Meta". Only PLATFORM_FACTS are treated as platform truth.
- Each master update bumps the agent's version line, e.g. `Master v1 — 17 Dec 2026`.

## Technology choices (owner asked, 17 Dec 2026)
- **Code language: Python 3, standard library only** for every checker, router and collector. It is already on every Mac and cloud runner, needs no installs, and Claude writes and reads it best. No second language.
- **Data: Markdown for documents agents hand over, JSON for state and rules, CSV for numbers.** Agents read these without parsing code.
- **Speed comes from not running the model**, not from the language: scripts do counting, checking and fetching in milliseconds; the model runs only for judgement, once per job (TOKEN_ECONOMY).
