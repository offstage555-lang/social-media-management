---
name: mm-intake
description: "MM-00 owns every input the owner must give: account details, goals, logins, keys, IDs, Drive folders, sheet link, approvals, raw footage. Use when an input is missing, when a task is blocked for lack of an input, when the owner asks \"what do I need to give\", and right after install."
---

# mm-intake — ask the owner for exactly what is needed, when it is needed

Install only sets up the machine (`python3 install.py <a>`). Every account fact, login and decision is collected
by CUE, one item at a time, at the moment the work needs it.

## Steps
1. Run `python3 01_Main_Manager/scripts/mm.py intake --account <a>` (the one next item and what it unblocks) and
   `mm.py needs --account <a>` (the full list: PROFILE gaps, tools and logins from `03_Instagram/team/tools.json`,
   jobs waiting on a NEED).
2. Pick the ONE item that unblocks the most valuable work now (order: PROFILE basics → Meta token → Postiz → Drive folders
   → Input Master sheet → the rest). Never dump the whole list unless he asks for it.
3. Ask in the profile's `owner_language` (the labels in that language):
   - **What is needed:** the item in plain words.
   - **Why:** what it unlocks and what stays stopped without it.
   - **How to give it:** facts (name, goals, competitors) in chat, one question at a time, with a short example. Secrets
     never in chat: the exact command for his own terminal, e.g.
     `python3 01_Main_Manager/setup/set_secret.py --account <a> --set IG_ACCESS_TOKEN`, and "type 'done' when it is finished".
     Each login's steps are in each team's `team/tools.json` (`login.steps`): `python3 install.py <a>` from the repo root (or `SMM_PLATFORM=<id> python3 -m smm_core.setup_tools --account <a>`) walks them.
   - **Where to find it:** where he finds it (the tools.json link).
4. After "done": `cd 03_Instagram && python3 -m smm.setup_tools --account <a> --check` (and `--verify` for a live call),
   confirm in one line, move to the next item only if he wants to continue now.
5. Facts go to `accounts/<a>/PROFILE.md` only after he confirms the read-back (mm-onboard). Decisions go to `mm.py decide`.
6. A secret pasted in chat by mistake: do not use or repeat it; tell him to revoke it and enter a new one with set_secret.py.

## What CUE asks for (inventory)
| Input | When | How |
| --- | --- | --- |
| Account handle, type, what it is, niche, audience, markets, goals, competitors, FAQ, lead definition, differentiator, event dates | First session (mm-onboard) | Chat, one question at a time |
| Meta token with comments and messages permissions (D-18) + IG user id | Before numbers, comments or DMs | Terminal: set_secret.py (tools.json meta-graph) |
| Postiz: admin sign-up, public HTTPS address, Meta app keys, channel, API key (D-20) | Before the first post is scheduled | His browser + terminal (tools.json postiz-*) |
| Drive folders INPUT/01_VIDEO, 02_EDITED/instagram, 03_PHOTO (D-16, D-21) | Before transcripts and posting | Drive for Desktop (Mac/Windows), rclone or the Drive API (Linux server, Claude Code cloud) |
| Input Master sheet web app URL + init code | When the live sheet is wanted | SETUP_INPUT_MASTER.md, then input_master.py init |
| The hourly run | After the first manual tick works | `python3 -m smm.host --install <a>` (or the cloud scheduled task, CLOUD_TASK_PROMPT.md) |
| Recordings | When a recording brief asks | He uploads to INPUT/01_VIDEO with the brief's file names |
| Approvals | Whenever items wait | Chat with CUE: a day's or week's pack he was shown (bulk approval is the policy, D-23: `smm.approve yes --pack`; single posts can still be rejected or left out); the weekly plan, pillars and replies one by one; never a yes he did not give |
