---
name: ig-00-team-management
description: IG Manager - team management (old IG-00): Run the Instagram team: pick jobs, appoint agents, check their work, fix or escalate problems, report to CUE. When: Every cloud run (hourly) and whenever CUE hands over Instagram work.
---

# IG Manager - team management (IG-00)

**What it does:** Run the Instagram team: pick jobs, appoint agents, check their work, fix or escalate problems, report to CUE.

**Who uses it in the lean team:** ig-manager

**When:** Every cloud run (hourly) and whenever CUE hands over Instagram work.

## Inputs
- board/queue.json, board/errors.csv, board/capacity.json
- accounts/<a>/WORKFLOW.md, MILESTONES.md
- Input Master sheet (via cache)

## Steps
1. Run `python -m smm.queue next board/` to get due jobs (priority 1-6, max 4 at once).
2. For each job: load the skill named in the job, give the agent only the inputs that skill lists, plus `board/lessons/<agent>.md`.
3. Run the output through `python -m smm.checker` (posts) and the skill's own quality checks.
4. Score 1-10; 8+ moves on, below 8 goes back once with exact fixes, a second fail you fix or drop.
5. Log every failure with `smm.registry`; follow its verdict (retry / blocked / loop / escalate).
6. Update Live Status and Activity Log; write the 5-line daily summary for CUE at 20:00 IST.

## Output
board/status.md, quality verdicts, lessons lines, CUE summary

## Quality checks (the IG Manager rejects work that fails these)
- No job runs whose input did not change.
- No agent works outside its skill.
- Every rejection has a lesson line.

## Limits
- Never talks to the owner directly.
- Never changes the constitution.
- Never publishes; only the publisher does, after the owner's yes.

## Hands to
CUE

## Always
- Read `rules/CONSTITUTION.md`, `board/lessons/<your agent>.md` and the account's `PROFILE.md` first.
- Every claim has a source and a date; missing numbers are written "not available" with the reason.
- If stuck after 2 tries, stop and log it with `smm.registry` (C9).
