---
name: mm-decide
description: One-page decision memo for big or hard-to-undo owner decisions (budget, new platform, account change, paid partnership, pausing a team, changing targets or positioning). Builds on the vendored decision-memo skill with this team's evidence rules.
---

# mm-decide — decision memo

1. Gather evidence first: `mm.py evidence "<decision words>"` and, for results, `mm.py numbers`.
2. Follow the `decision-memo` skill (vendored, MIT) for the structure: recommendation first; the decision as a clear question; minimum context; options table with fair pros/cons and cost; why this recommendation and what would have to be true for it to be wrong; risks and mitigations; one-way or two-way door; the explicit ask and deadline.
3. Every option row and every "why" carries this account's numbers with sources (M8–M11). Missing data is listed as a risk, not glossed over.
4. Keep it to one screen. Owner's language for prose.
5. After the owner decides: `mm.py decide --account <a> --decision "..." --why "..." --source "<memo/evidence>"`, then hand the work to the team lead(s).
