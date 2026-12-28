# Platform team template (D-27)

Copy this folder to `0N_<Name>/` (or run `python3 01_Main_Manager/tools/new_team.py --folder 0N_<Name> --platform <Name>
--prefix XX`), then fill it in. The common engine (`02_Common_Teams/engine/smm_core`) finds the team by its
`platform.json`; nothing in the engine changes. CUE and the installer skip the team until `"built": true`.

| Path | What goes here |
| --- | --- |
| `platform.json` | id, name, prefix, `built`, `data_dir` (accounts/<a>/<data_dir>/), Postiz provider, hooks |
| `team/jobs.json` | the team's one schedule (times in the account's own timezone: `"timezone": "account"`) |
| `team/roster.json` | agents, skills, deliverables |
| `team/tools.json` | the team's tools (install, check, login) for `smm.setup_tools` |
| `agents/` | `<id>-manager.md` (the platform manager, reports to CUE) and its agents |
| `skills/` | one file per job, named `<prefix>-NN-<name>.md`; account facts only from the profile |
| `rules/` | CONSTITUTION, PLAYBOOK, PLATFORM_FACTS for this platform; niche rules come from `02_Common_Teams/niche_packs/` |
| `src/<pkg>/` | platform-only Python (API collectors, comments/DMs, media spec), exposed as `hooks` in platform.json |
| `tools/` | platform tools the jobs call |
| `tests/` | the team's tests |

Hooks the engine can call (all optional; a missing one = `smm_core.null_hooks`): `community` (comments/DMs:
new_items, sent_shas, send, ...), `api` (the platform API GET), `jobs` (NEEDS, secret names, dry-run fixtures), `media_spec` (check(files) -> fails, warns).
Rule: no user, brand, niche, country, language or timezone in this folder; read them from the account profile.
