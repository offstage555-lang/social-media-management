# 02_Common_Teams

What every platform team shares (D-27: the repository is general, any brand, niche, language and timezone).

| Folder | What |
| --- | --- |
| `engine/` | the common engine, Python package `smm_core`: runner core (hourly tick, sandbox, shared AI-run budget), queue, registry, approval ledger, publisher and the one Postiz sender, setup_tools / install, host and scheduler adapters, fileio, skill finder, cloud mode, checker framework, `profile` (account facts + timezone), `niche` (packs), `onboard`, `cue` (one report, approval list, calendar, tick for all platforms), `platforms` (the platform interface). Tests: `engine/tests/`. |
| `platform_template/` | the shape of a platform team (`platform.json`, team/, agents/, skills/, rules/, src/, tools/, tests/) |
| `niche_packs/` | niche rules as data: `default` (none) and `igaming` (blocked phrases and hashtag families, 18+, India-law note). The account profile's `niche_pack` picks one. |
| `onboarding/` | `questions.json` (the one question bank) and `profile.schema.json` (accounts/<a>/config.json) |
| `core_rules/` | the rules every team follows |
| `knowledge/` | shared research (hooks, retention, platform digests, good/bad examples); researched for the example account, applied through each account's profile |
| `third_party/` | pinned third-party skills and CLIs (D-26) |

Video editing and design teams: planned (clips come from the owner's own model, D-21).
