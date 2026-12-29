# Platform team template (D-27)

Run `python3 01_Main_Manager/tools/new_team.py --folder 0N_<Name> --platform <Name> --prefix XX` (only with the owner's
yes): it copies this folder with the names filled in (PLATFORM_ID, PLATFORM_NAME, PX, PKG) and never overwrites a file.
The layout is the YouTube team's (`04_YouTube/`, the newest reference team). The common engine
(`02_Common_Teams/engine/smm_core`) finds the team by its `platform.json`; nothing in the engine changes. CUE and the
installer skip the team until `"built": true`.

| Path | What goes here |
| --- | --- |
| `platform.json` | id, name, prefix, `built`, `data_dir` (accounts/<a>/<data_dir>/), Postiz provider, hooks |
| `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `.gitignore` | as in 04_YouTube |
| `team/jobs.json` | the team's one schedule (times in the account's own timezone: `"timezone": "account"`) |
| `team/src/roster_src.py` -> `team/roster.json` | agents, skills, deliverables (then `tools/build_team_docs.py`, copied from 04_YouTube) |
| `team/tools.json` | the team's tools (install, check, login steps in English) for `smm.setup_tools` |
| `agents/` | `<id>-manager.md` (the platform manager, reports to CUE) and its agents |
| `skills/` | one file per job, named `<prefix>-NN-<name>.md`; account facts only from the profile |
| `rules/` | CONSTITUTION, PLAYBOOK, PLATFORM_FACTS for this platform; niche rules come from `02_Common_Teams/niche_packs/` |
| `src/<pkg>/` | platform-only Python: `<pkg>_jobs.py` (the jobs hook, every name the engine uses), later post_check, media_spec, api, community, postiz_settings |
| `tools/` | `_common.py`, `postiz_publish.py` (the one Postiz sender) and the team's check tools |
| `tests/` | `conftest.py` (hermetic: no network, no keep-awake) and `test_platform.py` (the plug-in contract) |
| `accounts/_template/` | `.env.example` (key names only) and the team's PROFILE.md lines |
| `docs/`, `workflows/`, `templates/knowledge/` | team decisions, workflows, first-run knowledge files |

Hooks the engine can call (platform.json "hooks", all optional; a missing one = `smm_core.null_hooks`): `jobs`
(`<pkg>.<pkg>_jobs`), `community` (comments/DMs), `api` (the platform API GET), `media_spec` (check(files) -> fails,
warns), `post_check` (the post-pack checker), `postiz_settings` (the Postiz provider settings).
Rule: no user, brand, niche, country, language or timezone in this folder; read them from the account profile. Owner-
facing lines only through `02_Common_Teams/messages/catalogue.json`.
