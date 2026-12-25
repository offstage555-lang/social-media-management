# Token economy: do the work with the least usage, and keep running (v1.0, 13 Dec 2026)

> **Partly historical (2026-12-25).** Written for the old kit: `hive.py`, `hive/config.json`, the 15-minute tick and its run budgets are now `smm.runner` (hourly tick at :02, max 3 AI runs a tick and 40 a day, `03_Instagram/team/jobs.json`), `smm.registry` (retry once, then blocked, loop freeze after 3 fails) and `smm.queue`. Where this file and the code differ, the code and `03_Instagram/docs/DECISIONS.md` win. IDs here (D01-D36 = deadlocks) are not the decisions D-01..D-23.

Owner clauses C-17 and C-47: use as little Claude usage as possible, and keep working within the budget instead of
stopping. Every agent and the Main Manager follow this file (R70).

## 1. Who does what (cheapest tool first)
| Work | Done by | Claude usage |
|---|---|---|
| Pulling Instagram numbers, metrics maths, file moves, sheet rows | Python scripts / Apps Script (`ig_collect.py`, `metrics_calc.py`, `outbox.py`, `input_master.py`) | none |
| Deciding what to run, routing, dedupe, retries, parking, budgets | `hive.py` router | none |
| Routine checks and short drafts (captions from a brief, tag lists, QC checklists) | smaller model (today: one `model` for all runs in hive config; per-job model is planned, Phase 1) | low |
| Strategy, weekly review, hard creative calls, owner replies | Main Manager / strategist on the strong model | high, so rare |
Never ask an agent to do what a script already does.

## 2. Reading rules (most usage is reading)
1. Read the item's file from its `## For <your ID>` section only (R49). Do not open whole reports of other agents.
2. Read the **cache**, not the source: `cache/input_master.json`, `knowledge/PLAYBOOK.md` (current), `board/hive_status.md`.
3. Never re-read a file you already read in this run. Never paste long data into your output; link the file.
4. Do not read old chats or logs to "understand context"; the knowledge base is the memory.
5. Big data (CSV, transcripts): read the summary or the rows you need (grep/head), not the whole file.

## 3. Writing rules
- Outputs are short: the decision, the evidence lines, the actions. Detail goes in the file, the hand-off summary is ≤ 60 words (R49).
- One run, one deliverable. Combine small related tasks into one run when the same agent does them.
- No re-writing a report when its inputs did not change (D25, router-enforced).

## 4. Run limits (all configurable in `hive/config.json`)
| Setting | Default | Meaning |
|---|---|---|
| `max_runs_per_tick` | 3 | runs started per 15-minute tick |
| `max_runs_per_day` | 40 | daily cap |
| `max_runs_per_week` | 200 | weekly cap |
| `max_turns` | 40 | turns per agent run |
| `run_timeout_min` | 30 | minutes per run |
| `dedupe_days` | 7 | same work is not repeated inside this window |
| `max_pair_hops` | 2 | hand-offs of one item between the same two agents |
| `usage_pause_hours` | 5 | pause after a usage-limit error |
| `model` | "" | default model; jobs may name a cheaper one |

## 5. Keep running inside the budget (priority ladder)
When budget is short (near a cap, or after a usage pause), the Manager runs work in this order and parks the rest
with a resume time (router-level priority ordering is planned for Phase 1; today the router runs ready items oldest first):
1. Owner-requested items and approved posts due to publish.
2. Measurement at 24h / 72h / 7d (time-bound; data is lost if missed).
3. Items unblocking others (a parked chain waiting on one result).
4. Weekly review and refresh.
5. New research and ideas.
Nothing is dropped silently: parked items show in the digest (section 4b) with when they wake.

## 6. Signs of waste the Manager checks every week
- Runs that ended BLOCKED or FAILED (each one cost usage for nothing): find the cause, fix the rule.
- Same agent running many times for one goal: tighten its brief.
- Reports nobody read (no hand-off, no decision used it): stop producing them.
- Owner messages that repeated known information: the knowledge base or Input Master missed it; fix there.
Write the findings in the weekly review with the number of runs saved.
