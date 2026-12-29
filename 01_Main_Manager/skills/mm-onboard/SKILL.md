---
name: mm-onboard
description: Onboard a new account or fill missing profile facts. Use when there is no PROFILE.md, the profile has blanks, or the owner says "set up my account", "fill in the profile", "add a new account" (for example a host/personal account linked to the show).
---

# mm-onboard — one question at a time, asked once (D-27)

The repository is general: every account fact comes from the account profile, never from code. One question bank:
`02_Common_Teams/onboarding/questions.json` (simple English + a Hinglish hint each; ask in the owner's `owner_language`, the first question asks it).

1. Refresh the sheet cache if the Input Master is connected: `python3 01_Main_Manager/scripts/input_master.py --account <a> pull`.
   Most answers come from its Account Brief tab (section "0. Account profile" and "0. Platform: <id>").
2. `python3 -m smm.onboard --account <a> --next` prints the ONE next missing question (it already took every answer
   the sheet has). Ask it in the owner's language, with a short example answer.
3. Store his own words: `python3 -m smm.onboard --account <a> --answer <id>="<his words>"`. A REFUSED line says why
   (ask again). Never a password, token or key in chat: `01_Main_Manager/setup/set_secret.py` asks those itself.
4. Repeat 2-3 until it prints DONE. A new platform later: `--platform youtube` asks only its questions (channel
   name, ...). `--status` shows what is filled.
5. The answers live in `accounts/<a>/config.json` with a summary block in `PROFILE.md`. Read the summary back in 5
   lines; then fill the rest of PROFILE.md (audience problems, voice, FAQ, spam rules, what counts as a lead) the same
   way, one question at a time, and save only after his yes.
6. For a host account linked to a show: positioning is "host of <show>", content comes from the show, every post
   points back to the show; it is not a separate personal brand unless the owner says so.
7. Then `python3 01_Main_Manager/scripts/mm.py needs --account <a>` and tell him the next missing item.
