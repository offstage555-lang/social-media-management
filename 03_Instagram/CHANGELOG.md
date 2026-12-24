# Changelog

## 0.7.0 (24 December 2026)

Fixes from the Instagram sample test run (30 items, owner approved all).
- One script format (ig-22 section 7) and one script checker (`tools/script_check.py`); `smm.checker` checks the post pack only and hands `scripts/*.md` files to `script_check.py`. One recording-brief format (host/owner lines only; guests get questions).
- Rules aligned across skills, agents, PLAYBOOK and the shared knowledge: main payoff after 30% and before the last 2-3 s (RR-68, old 70% rule removed); reel length 30-60 s default, 45-60 s target (RR-87, CL-55); loop line or one ask, never both (RR-72); no links in captions/comments, no "link in bio" (RR-75, CL-69); out-point about 0.3 s after the last word (CL-27).
- Checker: new header fields (Job, Lane, Guest, Last line, End type, Self-score), HK-ID hook source, guest lower third by 0:05, topic word in spoken line 1, "payout" allowed, en-dash times.
- HOOK_BANK: archetype to HK-ID table; one hook results file (`knowledge/hook_results.csv`).
- New job `draft-review` (auditor, ig-07) between scripts and captions; PREDICTED verdicts for drafts in DIAGNOSIS Part C.
- Dead rule IDs (R77-R82, G4, TEAM_RULES, install/scripts) replaced with real ones.

## 0.6.0 (19 December 2026)

- Runner (`smm.runner`): start, hourly tick, status, CUE report (Ho gaya / Karna hai / Kaise hoga / Dikkat / Agli video), pause and resume. Jobs in `team/jobs.json` (IST), dependencies, NEED parking, priority and capacity, 3 runs a tick and 40 a day, watchdog, heartbeat, dry run (`--fake`). Agents run with `claude -p --agent <name> --permission-prompts none --permission-mode acceptEdits` and a fixed tool list; a job is done only when its output file exists.
- Publishing job: approved version only, into the Buffer queue (D-14).
- Input Master sheet: hourly pull and one Live Activity line per job.
- New tools: `transcribe.py` (free Whisper, video inbox from Drive), `refresh_token.py` (weekly token refresh).
- CUE start flow in `CLAUDE.md`; `01_Main_Manager/setup/DEPLOY.md`; new cloud task prompt.
- 10 dry-run tests for the runner (73 in total).

## 0.5.0 (19 December 2026)

- All 33 jobs (IG-00 to IG-32) have full specs in `skills/`: owner box (Hinglish), deliverables, KPI, lean agent and model, schedule (IST), inputs from the system and the owner, steps, output format, quality checks, approvals, escalation, errors, learning, never, hand-offs, sources. IG-01, IG-22, IG-30 hand-written (approved samples); 30 generated.
- One source: `team/roster.json`; `tools/build_team_docs.py` builds the specs and `team/DELIVERABLES.md`, `SCHEDULE.md`, `APPROVALS.md`, `OWNER_IO.md`, `ESCALATION.md`, and `skills/README.md`, and cross-checks them (`--check`).
- 11 growth deliverables (GD-01 to GD-11); analyst thresholds aligned with `rules/METRICS_DICTIONARY.md`.

## 0.4.0 (19 December 2026)

- Ported from the old kit (approved): collector, metrics, analytics, compliance, research and script checkers, Buffer publisher, NEED registry, collectors, agent examples, metrics dictionary, platform facts, growth stages, workflows, knowledge templates; core rules into `02_Common_Teams/core_rules/`; setup scripts, Input Master and CUE skills into `01_Main_Manager/`. See `docs/PORTING.md`.
- Account data moves to the repo root: `accounts/<account>/instagram/` (git-ignored).
- 32 ported tests run with the 28 existing ones (60 total).

## 0.3.1 (19 December 2026)

- Master repo layout: everything Instagram moved into `03_Instagram/`; other platform and team folders added at the root.
- `smm.install` writes `.claude/` at the repo root when run inside the master repo.

## 0.3.0 (19 December 2026)

- 33 skills in `skills/` (one file each), one per job of the old IG-00 to IG-32 team, each with who uses it, when, inputs, steps, output, quality checks, limits and hand-off. Index and agent-to-skill map in `skills/README.md`.
- Agents moved to `agents/`; `python -m smm.install` copies agents and skills into `.claude/` for Claude Code.
- README install steps.

## 0.2.0 (19 December 2026)

- IG Manager (IG-00): appoints agents, audits new accounts, writes tailored workflow, milestones and roadmap, quality-checks every output (captions included), keeps lessons per agent, handles errors and loops, weekly upskill, reports to CUE.
- New agents: community (comments, DMs, follow suggestions; drafts only), auditor (new-account audit).
- Python: error and loop registry (retry, blocked, loop, escalate); job queue with priorities 1-6, capacity limit, skip-unchanged and pause.
- docs/OPERATING_MODEL.md: owner's job, update rhythm, open decisions.
- Owner decisions D-01 to D-13 (docs/DECISIONS.md); Input Master sheet spec with Live Status, Activity Log, Owner To-do, Brand Kit, Milestones tabs; tools list.
- Capacity 4 agents; P1 auto-pause; approvals expire after 48 h; constitution C11-C15 carried from the old rulebook.

## 0.1.0 (19 December 2026)

First structure of the lean rebuild.

- Constitution C1-C10 and the growth playbook (research and creator videos, December 2026).
- Four AI roles as Claude Code subagents: researcher, clip-finder, writer, analyst. CUE runs as the main session.
- Python: post checker (hooks, on-screen text, hashtags, caption, alt text, iGaming blocks), approval ledger (sha256 of the approved version), publisher guards (Buffer call not wired yet), collector snapshot timing.
- Account template; real account folders are ignored by git.
- Tests for the checker, approval guard and .gitignore.
