---
name: mm-onboard
description: Onboard a new account or fill missing profile facts. Use when there is no PROFILE.md, the profile has blanks, or the owner says "set up my account", "profile bharo", "new account add karo" (for example a host/personal account linked to the show).
---

# mm-onboard — one question at a time

1. Run `python3 01_Main_Manager/scripts/mm.py needs --account <a>` to see what is missing.
2. Ask one question at a time, in the owner's language, with a short example answer. Order: account handle and type (Business/Creator), what the account is (show page, host of the show, brand), niche, audience (who, where, language), markets and time zone, goals for 90 days, competitors (3–5 handles), brand kit and voice, what is off limits, how many items the owner can review per day, which teams are on, then the reply basics: FAQ (3-5 questions and answers), spam rules, what counts as a lead and where leads go, what makes us different, event dates, regulator pages to watch, the 18+ / industry line.
3. For a host account linked to a show: positioning is "host of <show>", content comes from the show (moments, host takes, teasers, behind the scenes, audience questions), every post points back to the show; it is not a separate personal brand unless the owner says so.
4. Read back the answers as a short summary; write to `accounts/<a>/PROFILE.md` (template: `03_Instagram/accounts/_template/PROFILE.md`; `python3 -m smm.runner start --account <a>` copies it) only after the owner confirms.
5. Then `mm.py needs --account <a>` again and tell the owner the next missing item (tokens via `01_Main_Manager/setup/set_secret.py`, never in chat).
