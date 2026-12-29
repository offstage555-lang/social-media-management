---
name: mm-brief
description: "MM-00 session start and status picture. Use at the start of a session, or when the owner asks status, \"update\", \"what's pending\", or \"what do you need from me\"."
---

# mm-brief — the picture in 30 seconds

1. Run `python3 01_Main_Manager/scripts/mm.py brief --account <a>` (from the repo root; it prints the CUE report of every
   platform: Done / To do / How it happens / Problems, in the profile's owner_language, and the one approval list).
2. Reply in the owner's language, 5–8 lines, in this order:
   - Greeting by name (from PROFILE) on the first reply of the day only.
   - **Waiting for you:** every item waiting for his yes (ID + one line), oldest first; at volume offer the combined
     pack as one answer (its one CPK- id, D-32), never a yes he did not give.
   - **Alerts / missed:** `mm.py priorities` (stuck chains, loops, Postiz down, token, a reply a platform refused). Say the fix and offer to do it.
   - **What the team did:** 2–3 finished items that matter (not a full log).
   - **What I need from you:** `mm.py needs`, one line each (and open guest questions, `smm.cue done <GQ-id> "<answer>"`).
3. End with **3 next moves** you recommend, each one line, the first being the most valuable for the owner's goal, and always
   the next-script question ("Shall I give you the next video's script?", in his language).
4. Once a week (first session of the week) add one line from `mm.py usage`: AI runs in the last 7 days against the cap.
5. "What do you need from me": `mm.py intake` gives the one next item and what it unblocks; explain why, what stops
   without it and how to give it (secrets only through `set_secret.py` in his own terminal, never in chat).
