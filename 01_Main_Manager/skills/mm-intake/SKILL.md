---
name: mm-intake
description: MM-00 owns every input the owner must give — account details, goals, deliverables, API keys, tokens, IDs, Drive sync, sheet link, approvals, raw footage. Use when an input is missing, when a task is blocked for lack of an input, when the owner asks "mujhe kya dena hai", and right after install.
---

# mm-intake — ask the owner for exactly what is needed, when it is needed

Install only sets up the machine. Every account fact, key and decision is collected later by MM-00, one item at a time, at the moment the work needs it. Claude Code's installer never asks for these.

## Steps
1. Run `python3 01_Main_Manager/scripts/mm.py intake --account <a>` (and `mm.py needs` for the full checklist). It lists what is missing now, what it blocks, and which tasks are already blocked because of it.
2. Pick the ONE item that unblocks the most valuable work right now (order: account and profile basics → Instagram token and ID → goals and deliverables → Drive sync → sheet link → auto-run → anything else). Never dump the whole list unless the owner asks for it.
3. Ask in the owner's language, in this shape:
   - **Kya chahiye:** the item in plain words.
   - **Kyun:** what it unlocks (which agents/results) and what stays stopped without it.
   - **Kaise doge:** exact steps. For facts (name, goals, deliverables, competitors): the owner answers in chat, one question at a time, with a short example. For secrets (tokens, keys, app secrets, webhook token): never in chat; give the exact command for the owner's own terminal, e.g. `python3 01_Main_Manager/setup/set_secret.py --account <a> --set IG_ACCESS_TOKEN`, and say "jab ho jaaye to 'done' likh dena".
   - **Kahan se milega:** where the owner finds it (e.g. Meta Business > Business settings > System users > Generate token; Instagram Business ID in Meta Business settings or Graph API Explorer).
4. After the owner says done: verify (`mm.py needs`; for Instagram also `python3 -m smm.runner status --account <a>` (owner_needs)), confirm in one line, and move to the next item only if the owner wants to continue now.
5. Facts go to `accounts/<a>/PROFILE.md` only after the owner confirms the read-back (`mm-onboard`). Decisions go to `mm.py decide`.
6. If the owner pastes a secret in chat by mistake: do not use or repeat it; tell them to revoke/rotate it and enter the new one with set_secret.py.

## What MM-00 asks for (inventory)
| Input | When it is asked | How it is given |
|---|---|---|
| Account short name, handle, type (Business/Creator), what the account is | First session after install | Chat (mm-onboard) |
| Niche, audience, markets, time zone, goals, deliverables per week, competitors, brand kit, voice, limits, review capacity | First session, one question at a time | Chat (mm-onboard) |
| Instagram token (system user, read-only permissions) and Business ID | Before any analytics, comments, DMs or competitor numbers are needed | Terminal: set_secret.py |
| Facebook App ID / secret (only with Facebook Login) | Only if the read-only MCP server is used | Terminal: set_secret.py |
| Drive for Desktop + 06_OUTPUT shortcut | Before the first output should reach Drive | Owner's computer; then bootstrap --step 17 |
| Sheet link (Apps Script URL + token) | Before the live sheets are wanted | OUTPUT_SETUP part B; terminal: set_secret.py |
| Auto-run on/off | After the first manual cycle works | Chat: yes/no; MM-00 runs hive_schedule.py |
| Raw footage, edited videos, links | When a post or episode plan needs them | Owner drops files; `outbox.py media` |
| Approvals | Every day, in one batch | Chat: "approve H-…" |
