---
name: mm-plan
description: Turn an owner goal or campaign into a team plan. Use for "EP05 se reels banao", "next month ka plan", "followers kaise badhayein", launches, series and targets.
---

# mm-plan — goal to plan

1. Baseline: `mm.py numbers` (current reach, saves/sends per reach, posting rate) and `mm.py evidence "<goal words>"`.
2. Check the goal against the baseline and PROFILE (review capacity, budget, markets). If it does not fit, challenge once (M14–M15) with a realistic target.
3. Plan in the owner's language, one screen:
   - **Target:** number, date, and the leading metric that shows progress in week 1 (e.g. sends/1k reach).
   - **Bet:** what we are betting on and why (evidence), and what we will not do.
   - **Who does what:** per team lead (IG-00 for Instagram) with deadline; name the key agents (e.g. IG-03 hooks, IG-22 scripts, VE-00 edit, IG-24 cover).
   - **From the owner:** raw footage, approvals per day, decisions, access.
   - **Check-in:** when MM-00 reviews results and what would make us change course.
4. After the owner says yes: hand the plan to the team lead (subagent `ig-manager`; the runner schedules its jobs, `python3 -m smm.runner tick --account <a>` runs what is due now), log it in `accounts/<a>/instagram/board/decisions.md`.
