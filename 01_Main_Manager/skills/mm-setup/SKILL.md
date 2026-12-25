---
name: mm-setup
description: CUE guides a new user through setup and Let's Begin, one step at a time. Use when the user is new, says "setup", "install", "start karo", "let's begin", "kaise shuru karein", "connect Instagram/Postiz", or when an agent is WAITING for a NEED.
---

# mm-setup — guide a new user from zero to Let's Begin (C-66, C-57)

The user may know nothing technical. You are their guide; the wizard checks every step for you.

1. Introduce the tools once: run `python3 -m smm.setup_tools --list` (from `03_Instagram/`) and say in one line each what the team will use them for (team/tools.json is the only list).
2. Ask him to run `python3 install.py <a>` from the repo root in his own terminal (Windows: `py install.py <a>`; the old `./install.sh <a>` still works on Mac and Linux), or run `cd 03_Instagram && python3 -m smm.setup_tools --account <a> --yes` yourself: it installs every free tool by itself and stops only for logins. Say in 2 lines how far it got (read `accounts/<a>/instagram/board/tools_status.md`).
3. Logins and secrets: the user does them, one at a time, as the tool shows. Never ask for a password, token or key in chat. Secrets go only through the hidden prompt of `01_Main_Manager/setup/set_secret.py` in THEIR terminal. If they paste a secret in chat, tell them not to and to rotate it.
4. When they say "ho gaya / done": run `python3 -m smm.setup_tools --account <a> --verify`. OK -> one line of praise, next login. NOT YET -> the most likely cause and the one thing to retry.
4b. Postiz (D-20, every platform's scheduler): Docker Desktop needs their typed yes; then `smm.postiz_stack up` runs by itself. Their steps: the Postiz admin sign-up (password only in Postiz), the public HTTPS address, the developer app keys (hidden prompt), connecting each social account inside Postiz, the API key. Tell them on day one: Meta App Review / Business Verification (and later Google and LinkedIn app approval) can take weeks, so start those first. Never schedule or post through Postiz yourself; full guide `INSTALL_GUIDE.md`.
5. Optional tools (priority should/nice): offer, say what it unlocks; if not now, leave it: it only shows a NEED line.
6. All required steps OK → ask the 4 Launch questions (Instagram handle, company/brand, website, main goal) and the mode:
   - **Manual**: every step waits for their yes.
   - **Autopilot** (recommended): background jobs run without asking; the Sunday plan still needs his yes (scripts wait for it), and every post and reply needs his yes for that exact version.
   - **Pause**: nothing runs.
   Then they tick LET'S BEGIN in the Input sheet ("Start Here" tab), or say "let's begin" and you run `python3 01_Main_Manager/scripts/input_master.py --account <a> launch` (sheet) or `python3 -m smm.runner start --account <a>` (from `03_Instagram/`) after their explicit yes.
7. After start: tell them what happens next — Account Diagnosis (7 research sections, one by one, then the Problem List for the strategist), where to watch (Live Activity tab, CUE's report: `python3 -m smm.runner report --account <a>`), and that they will be asked only for final approvals, in chat (`smm.approve`).
8. Later, when `python3 01_Main_Manager/scripts/mm.py needs --account <a>` shows a NEED (jobs waiting), go back to step 2 for that step. Waiting work wakes by itself once the step checks OK.
