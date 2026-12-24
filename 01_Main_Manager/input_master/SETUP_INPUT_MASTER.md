# Input Master + Owner Rulebook: one-time setup (for the Main Manager, run on the owner's Mac)

Version 1.2 (12 Dec 2026). Use the files WITHOUT "OLD" in the name.

What exists already in Drive:
- Folder `INPUT` (1nYYKlNIreQUbRH5OtkFd_9LqMpKYDQzY) with `01_VIDEO`, `02_AUDIO`, `03_PHOTO`, `04_LINK`
- Sheet `INPUT MASTER SHEET` (1lxh5JIU5p6MahHCUNzaqf7nHy4aF75wwEQNMvjznD24)
- Tabs: Start Here, Rulebook (one-line pointers C-01...), All Inputs, Account Brief, Strategy, Strategy Log, Idea Proposals, References (approved only), Competitors, Content Sources, AI Questions, Lists
- This folder `_SYSTEM (do not edit)`

## 1. Copy files into the project (do not overwrite without keeping a backup copy named *.bak)
| File in _SYSTEM | Goes to |
|---|---|
| `input_master.py` | `main_manager/scripts/input_master.py` (next to `mm.py`) |
| `mm-inputs_SKILL.md` | `.claude/skills/mm-inputs/SKILL.md` |
| `mm-owner-voice_SKILL.md` | `.claude/skills/mm-owner-voice/SKILL.md` |
| `ig-expert-playbook_SKILL.md` | `.claude/skills/ig-expert-playbook/SKILL.md` |
| `MM_RULES v1.3.md` | replaces the Main Manager rules file (M46-M53 added) |
| `02_Common_Teams/core_rules/OWNER_RULEBOOK.md` | `02_Common_Teams/core_rules/OWNER_RULEBOOK.md` |
| `02_Common_Teams/core_rules/DEADLOCKS_AND_ESCALATION.md` | `02_Common_Teams/core_rules/DEADLOCKS_AND_ESCALATION.md` |
| `GROWTH_STAGES.md` | `03_Instagram/rules/GROWTH_STAGES.md` |
| old kit team-rules file v1.3 | not used: the Instagram team's rules are `03_Instagram/rules/CONSTITUTION.md` and `rules/PLAYBOOK.md` |
| `CLAUDE (instagram team) v1.3.md` | replaces `teams/instagram/CLAUDE.md` |
| `InputMaster.gs` + `appsscript.json` | `apps_script/input_master/` |

Also add `mm-inputs`, `mm-owner-voice` and `ig-expert-playbook` to the skills list the agents and MM-00 load (TEAM_MANIFEST / verify list), and tell every agent file: "Before planning read 02_Common_Teams/core_rules/OWNER_RULEBOOK.md, DEADLOCKS_AND_ESCALATION.md and GROWTH_STAGES.md."

## 2. Bound script and web app
```
cd apps_script/input_master
clasp create --title "Input Master Sync" --parentId 1lxh5JIU5p6MahHCUNzaqf7nHy4aF75wwEQNMvjznD24
clasp push -f
```
Owner step (browser): open the sheet > Extensions > Apps Script > choose `setup` > Run > allow access.
Then `clasp deploy --description "Input Master Sync v1.1"`. If it is not a web app yet, owner: Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone > Deploy, copy the URL ending in `/exec`.

## 3. Connect
- Save the URL in `accounts/<account>/.env` as `INPUT_SHEET_URL=...` (not a secret).
- Within 60 minutes of running `setup`: `python main_manager/scripts/input_master.py init` (token saved to .env, never printed).

## 4. Test
1. `input_master.py pull`: must show the Rulebook count (36 active clauses) and empty inputs.
2. Drop any photo into `03_PHOTO`, wait 5 minutes, `pull`: it must show as a new input. Set its status to Ignore after.
3. `input_master.py propose --what test --how test --why test`, set it to Rejected in the sheet: the Decided on date fills in, nothing goes to References.
4. Change one Strategy decision by hand, wait 5 minutes: Strategy Log gets a row with old and new value.
5. Report the results to the owner in plain words (mm-owner-voice).

If `init` says the window has passed, run `setup` again, then `init`.
