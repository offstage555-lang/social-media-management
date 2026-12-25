---
name: mm-brief
description: "MM-00 session start and status picture. Use at the start of a session, or when the owner asks status, \"kya chal raha hai\", \"update do\", \"what's pending\", or \"what do you need from me\"."
---

# mm-brief — the picture in 30 seconds

1. Run `python3 01_Main_Manager/scripts/mm.py brief --account <a>` (from the repo root; it prints `smm.runner report`:
   Ho gaya / Karna hai / Kaise hoga / Dikkat / Agli video) and `cd 03_Instagram && python3 -m smm.approve --account <a> list`.
2. Reply in the owner's language, 5–8 lines, in this order:
   - Greeting by name (from PROFILE) on the first reply of the day only.
   - **Aapke liye ruka hai:** every item waiting for his yes (ID + one line), oldest first; at volume offer the day's pack
     as one answer (`list --pack <day>`, D-23), never a yes he did not give.
   - **Alert / chhoota hua:** `mm.py priorities` (stuck chains, loops, Postiz down, token, a reply Instagram refused). Say the fix and offer to do it.
   - **Team ne kya kiya:** 2–3 finished items that matter (not a full log).
   - **Mujhe aapse chahiye:** `mm.py needs`, one line each.
3. End with **3 next moves** you recommend, each one line, the first being the most valuable for the owner's goal, and always
   **"Agli video ki script doon?"**.
4. Once a week (first session of the week) add one line from `mm.py usage`: AI runs in the last 7 days against the cap.
5. "What do you need from me": `mm.py intake` gives the one next item and what it unblocks; explain why, what stops
   without it and how to give it (secrets only through `set_secret.py` in his own terminal, never in chat).
