---
name: mm-report
description: "One report across all platforms. Use at the start of every session and when the owner asks \"what happened\", \"report\", \"status\" (in any language)."
---

# mm-report — one report, every platform

1. From the repo root: `python3 -m smm.cue report --account <a>` (from `03_Instagram/`: `python3 -m smm.cue ...`;
   both work). It runs each enabled platform's `smm.runner report` in its own process and merges them.
2. Pass it on in the profile's `owner_language` (the section titles come from the messages catalogue), short, in this
   order: **Done** - **To do** (his to-dos first, every item waiting for his yes with its ID and platform, and the open
   guest questions with their GQ- ids) - **How it happens** (who, when, in the account's timezone; the shared AI-run
   budget line) - **Problems** (stuck chains, loops, outages) - then always ask the next-script question.
3. If he says yes: the latest recording brief of the platform he records for first (Instagram: `scripts/IG_record_*.md`).
