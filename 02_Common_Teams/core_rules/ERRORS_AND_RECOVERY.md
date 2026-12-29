# Errors and recovery (v1.9, 17 Dec 2026, owner clause C-59)

> **Partly historical (2026-12-25).** Written for the old kit: `hive.py`, `hive/config.json`, the 15-minute tick and its run budgets are now `smm.runner` (hourly tick at :02, max 3 AI runs a tick and 40 a day, `03_Instagram/team/jobs.json`), `smm.registry` (retry once, then blocked, loop freeze after 3 fails) and `smm.queue`. Where this file and the code differ, the code and `03_Instagram/docs/DECISIONS.md` win. IDs here (D01-D36 = deadlocks) are not the decisions D-01..D-23.

**Rule:** no error may repeat silently. Every error is either fixed by the system or reported once (and then at most once per period) as an **ALERT**.

**Where alerts show:**
- `board/ALERTS.md`;
- section 0 of OWNER_DIGEST;
- the Live Activity log;
- CUE's brief, at the top.

Agent-level stuck cases (D01-D36) stay in DEADLOCKS_AND_ESCALATION.md. This file covers the **system** errors (E-codes) and how the router recovers from them. All of it is code in `03_Instagram/src/smm/runner.py` and `registry.py` (watchdog, alerts), with tests in `03_Instagram/tests/test_runner.py` and `test_registry.py`.

## How recovery works (the order is always the same)
1. **Self-repair.** Retry once if a retry can help; wait if waiting helps (usage limit, rate limit).
2. **Escalate to IG-00.** An escalation item runs by itself in Autopilot. IG-00 re-plans, re-schedules or parks the work; it never moves work to another agent (RTOR §12.9).
3. **Alert the owner.** This happens when IG-00 cannot fix it, or when only the owner can (token, payment, a person missing). Each alert says what happened, what was done, and what the owner should do.
4. **Close the alert.** When the condition clears, the alert closes by itself and is logged ("ALERT CLEARED").

## System errors

| Code | What goes wrong | How it is detected | Automatic recovery | What the owner is told (if anything) |
|---|---|---|---|---|
| E-01 | Claude Code is missing on the computer or runner; no agent can run | `claude` not on PATH while work is queued | Work waits; nothing is lost | Install Claude Code or fix PATH (once a day) |
| E-02 | Claude usage limit reached | Run output says usage/rate limit | All runs pause for `usage_pause_hours`, then resume; the attempt is not counted | Paused until <time>, resumes by itself |
| E-03 | Instagram numbers cannot be read (token expired, permission lost) | `ig_collect --facts` fails 3 times in a row | Retries only every 6 h (no hammering every tick); unknown facts never block work | Renew the token with set_secret.py |
| E-04 | Zombie run: the computer slept or crashed while an agent was running, so the item stayed "running" forever | "running" older than 2× the run timeout | Reset to ready (one retry); a second time = failed + escalation | Nothing (unless it repeats, then via E-05) |
| E-05 | A scheduled job fails again and again (it used to fail every week in silence) | 2 failed or blocked runs in a row | The job is **suspended** (no more wasted runs); IG-00 gets the escalation | Job Jxx suspended; resume with `python3 -m smm.runner clear --account <a> --job <job>` after the fix |
| E-06 | Daily or weekly run budget used up | Budget is 0 while work is queued | Queue waits for tomorrow, highest priority first | Raise the cap if it repeats |
| E-07 | A queue file is broken (half-written, edited by hand) | Cannot be read as JSON | Moved to `queue/_corrupt/`; the rest of the team keeps working | That task must be re-sent |
| E-08 | A tick seems hung (3 h+) | The lock holder is alive for 3 h+ | The new tick takes over | Possible hang (once) |
| E-09 | IG-00 itself cannot resolve an escalation (risk of an escalation loop) | An escalation about an escalation, or IG-00 blocked | No new escalation (the loop is cut) | The problem in plain words, for a decision |
| E-10 | The router crashes (bug, bad state file) | Exception inside a tick | The lock is released, the error is saved to `hive/last_tick_error.txt`, and the next tick runs normally | Router crashed: <error> (at most every 6 h) |
| E-11 | Final work waits for the owner for 48 h+ | `pending_owner` older than 48 h | — | Reminder with the item IDs (every 48 h; D11) |
| E-12 | Work waits for a person (editor, checker) for 72 h+ | `human` older than 72 h | — | Who is waiting and for what |
| E-13 | Something has been parked 14+ days and its condition never came true | `parked` older than 14 days | Stays parked | Which items, and their wake condition (weekly) |
| E-14 | Backlog: work piles up or waits 48 h+ | > 25 ready items, or the oldest > 48 h | — | Budget too small or runs failing |

| E-15 | Work needs a setup step that is missing (token, key, folder) | a job's `needs` check fails (`smm.runner` NEEDS) | Task parked as WAITING (`need:<KEY>`); wakes by itself when the step checks OK | Which step, from CUE (`mm-setup`) |
| E-16 | The same data gap 3 times in 14 days (e.g. stories expire every night) | IG-09 collector gap counts | Collection continues; every report lists the gap with its reason | One alert with the fix (keep the computer awake, or the cloud task) |
| E-17 | A snapshot was read late (computer off/asleep) | post age past the snapshot window | Row kept with its real age and `late`; never compared with on-time rows | Gap line on the activity log sheet |
| E-18 | Instagram retires or refuses a metric | API error naming the metric | Marked unsupported for that media type and skipped from then on; other metrics continue; J40 upskill scan proposes the replacement | Alert once + proposal |
| E-19 | The AI changed the Python numbers block in a report | hash mismatch in `analytics_check.py` | Block restored, one retry with the exact error; then D23 to IG-00 | Only if IG-00 cannot fix it |
| E-20 | A data file is unreadable or lost a column | CSV read fails | Moved to `data/_corrupt/`, rebuilt from the daily backup; collection continues | Alert once |

| E-21 | A slot step passes its deadline (production line) | the runner: step not done at its due time (`smm.runner` waiting / due lines) | Step marked late; IG-00 gets one escalation; IG-21 may move the slot (CW-06) | The slot and step in the digest |
| E-22 | A reel's final cut has not come from the editor folder by its due time | `smm.publisher`: the post's `Media:` file is not in `INPUT/02_EDITED` | Slot waits (`waiting:edit`); after the posting time it is re-planned, never forced | One line: which slot waits for the editor |
| E-23 | Brand kit or design renderer missing | the job's `needs` (brand kit, renderer) in `smm.runner` | Design work WAITS (NEED); wakes when setup S12/S13 checks OK | CUE guides the setup |
| E-24 | A post pack fails the final checks twice | `tools/pack_check.py` (captions job, retried once) | Slot held; IG-00 decides (D23) | Only if IG-00 cannot fix it |

## Dead loops that are now blocked in code

| Loop | Blocked by |
|---|---|
| The same work sent again and again | Fingerprint dedupe (D16, D25) |
| Two agents passing one item back and forth | Third hop blocked (D18) |
| A circle of three or more agents (A→B→C→A) | Chain longer than `max_chain` (12) → escalation **D19** |
| An agent retrying the same step | Stops after 2 tries (D17) |
| A job failing every week | Suspended after 2 failures in a row (E-05) |
| Escalation → escalation → ... | The second level goes to the owner as an alert (E-09) |
| A failing data collector running every 15 min | Retries only every 6 h (E-03) |
| A dead tick lock stopping every later tick | PID check; taken over at once (E-08) |
| One broken file stopping the team | Quarantined (E-07) |
| A crash repeating every 15 min unseen | Alert + saved trace (E-10) |
| A runaway agent session | max_turns and the run timeout; zombie reset (E-04) |
| An event log growing without limit | Rotated at 2 MB |

## Bugs found and fixed in this round (v1.9)
1. **Failed twice was silent.** The code said "IG-00 gets the escalation", but no escalation was created. Fixed.
2. **BLOCKED escalations waited for the owner** (status pending_owner), so IG-00 never acted on them in Autopilot. They now run by themselves (C-55); in Manual mode they still ask.
3. **Escalation loop.** A blocked escalation created another escalation without end. Cut (E-09).
4. **A failing facts collector ran every tick.** It now backs off (E-03).
5. **Items stuck "running" after a crash or sleep** were never retried. The watchdog resets them (E-04).
6. **A corrupt queue file crashed every tick.** It is now quarantined (E-07).
7. **A router crash repeated every 15 minutes with no report.** It is now an alert (E-10).
8. **A stale lock from a dead process** blocked ticks for up to 3 hours. It is taken over at once (E-08).
9. **Circles of 3+ agents were not detected.** They are now caught by D19.
10. **The event log grew without limit** and was re-read fully on every event. It is now rotated.

## Commands
- `python3 -m smm.runner report --account <a>` lists the open alerts (Problems); `board/errors.csv` keeps them.
- `python3 -m smm.runner clear --account <a> --job <job> --by owner` resumes a frozen job.
