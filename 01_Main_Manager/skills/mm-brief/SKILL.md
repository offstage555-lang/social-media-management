---
name: mm-brief
description: MM-00 session start and status picture. Use at the start of a session, or when the owner asks status, "kya chal raha hai", "update do", "what's pending", or "what do you need from me".
---

# mm-brief — the picture in 30 seconds

1. Use the SessionStart brief if it is in context; otherwise run `python3 01_Main_Manager/scripts/mm.py brief --account <a>`.
2. Reply in the owner's language, 5–8 lines, in this order:
   - Greeting by name (from PROFILE) on the first reply of the day only.
   - **Aapke liye ruka hai:** LOCKED approvals first (count + what), then other waiting items.
   - **Alert / chhoota hua:** from the brief's "Missed or stuck" list (`mm.py priorities`): blocked or failed tasks, missed scheduled jobs, stalled posts, unanswered escalations, token or sync problems. Say the fix and offer to do it (with the owner's yes).
   - **Team ne kya kiya:** 2–3 finished items that matter (not a full log).
   - **Naye research verdicts:** the top 1–2 DO / AVOID items with why.
   - **Mujhe aapse chahiye:** missing items from `mm.py needs`, one line each.
3. End with **3 next moves** you recommend, each one line, the first being the most valuable for the owner's goal.
4. Once a week (first session of the week) add one line from `mm.py usage`: runs and cost last 7 days, and one saving if there is a clear one.
5. "What do you need from me": run `mm.py needs` and explain each missing item: why, what stops without it, how to give it (never secrets in chat).
