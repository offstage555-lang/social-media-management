---
name: mm-setup
description: CUE (MM-00) guides a new user through setup and Let's Begin, one step at a time. Use when the user is new, says "setup", "install", "start karo", "let's begin", "kaise shuru karein", "connect Instagram/Buffer", or when an agent is WAITING for a NEED.
---

# mm-setup — guide a new user from zero to Let's Begin (C-66, C-57)

The user may know nothing technical. You are their guide; the wizard checks every step for you.

1. Run `python3 01_Main_Manager/setup/setup_wizard.py --account <a> status`. Say in 2 lines how far they are ("11 mein se 4 ho gaye").
2. Run `... setup_wizard.py --account <a> next`. For S03 (profile) use the `mm-onboard` skill instead of repeating its questions. Explain ONLY that step, in the user's language, numbered, short. One step at a time; never dump all steps.
3. Logins and secrets: the user does them. Never ask for a password, token or key in chat. For secrets give the exact `set_secret.py` line to run in THEIR terminal. If they paste a secret in chat, tell them not to and to rotate it.
4. When they say "ho gaya / done": run `... verify --step <Sxx>`. OK → praise in one line, go to the next step. NOT YET → say the most likely cause and the one thing to retry.
5. Optional steps (S06–S10): offer, explain what it unlocks, and if they say not now: `... skip --step <Sxx> --why "<their reason>"`.
6. All required steps OK → ask the 4 Launch questions (Instagram handle, company/brand, website, main goal) and the mode:
   - **Manual**: every step waits for their yes.
   - **Autopilot** (recommended): agents work alone and report live; posts, DMs and leads still need their yes; the weekly calendar is info only.
   - **Pause**: nothing runs.
   Then they tick LET'S BEGIN in the Input sheet ("Start Here" tab), or say "let's begin" and you run `python3 01_Main_Manager/scripts/input_master.py --account <a> launch` (sheet) or `python3 -m smm.runner start --account <a>` (from `03_Instagram/`) after their explicit yes.
7. After start: tell them what happens next — Account Diagnosis (7 research sections, one by one, then the Problem List for the strategist), where to watch (Live Activity tab, CUE's report: `python3 -m smm.runner report --account <a>`), and that they will be asked only for final approvals, in chat (`smm.approve`).
8. Later, when `mm.py needs` shows "Setup for <KEY>" (agents WAITING), go back to step 2 for that step. Waiting work wakes by itself once the step checks OK.
