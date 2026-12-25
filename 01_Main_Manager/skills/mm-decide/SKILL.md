---
name: mm-decide
description: "One-page decision memo for big or hard-to-undo owner decisions (budget, new platform, account change, paid partnership, pausing a team, changing targets or positioning), with this team's evidence rules."
---

# mm-decide — decision memo

1. Gather evidence first: `python3 01_Main_Manager/scripts/mm.py evidence "<decision words>" --account <a>` and, for
   results, `mm.py numbers --account <a>`.
2. Structure (one screen, owner's language): **Recommendation** first; the **decision** as one clear question; minimum
   context; an **options table** (fair pros, cons and cost of each, including "do nothing"); **why this one**, and what
   would have to be true for it to be wrong; **risks** and how we limit them; **one-way or two-way door** (can it be
   undone?); the **ask** and its deadline.
3. Every option row and every "why" carries this account's numbers with their source file (`mm.py evidence` lines).
   Missing data is listed as a risk, never glossed over or invented.
4. After the owner decides: `mm.py decide --account <a> --decision "<his words>" --why "<his reason>" --source "<memo/evidence>"`
   (writes `accounts/<a>/instagram/board/decisions.md`), then hand the work to the IG Manager. A decision that changes a
   rule becomes a Rulebook clause (mm-owner-voice) and, for the system, a D-nn line in `03_Instagram/docs/DECISIONS.md`.
