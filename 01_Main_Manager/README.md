# 01_Main_Manager

CUE, the main manager: the only agent that talks to the owner; runs every platform team's manager (IG Manager first).

| Path | What |
| --- | --- |
| `CLAUDE.md` | CUE's full instructions (start, onboarding, report, approvals, emergency, how CUE works) |
| `agents/cue.md` | CUE's agent file (installed into `.claude/agents/`) |
| `skills/mm-*` | CUE's skills: brief, report, approvals, calendar, onboard, inputs, intake, plan, decide, advise, owner-voice, setup, skill-finder |
| `scripts/mm.py` | read-only views (brief, needs, intake, priorities, evidence, numbers, usage) and `decide` |
| `scripts/input_master.py`, `input_master/` | the Input Master sheet link and its Apps Script (account profile rows: `PROFILE_FIELDS`) |
| `setup/` | set_secret (hidden prompt), bootstrap, setup wizard, DEPLOY.md, cloud task prompt, state sync |
| `tools/new_team.py` | start a new platform team folder (with `platform.json` from `02_Common_Teams/platform_template/`) |

Cross-platform commands (common engine `smm_core.cue`, 0 tokens): `python3 -m smm.cue report | approvals | calendar |
tick | budget | platforms --account <a>`. Onboarding: `python3 -m smm.onboard --account <a>` (question bank
`02_Common_Teams/onboarding/questions.json`).
