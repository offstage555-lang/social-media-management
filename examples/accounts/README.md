# Example account profiles (D-27)

The repository is general: any brand, any niche, any language, any timezone. Account facts live only in
`accounts/<a>/config.json` + `accounts/<a>/PROFILE.md` (git-ignored), asked once at setup by
`python3 -m smm.onboard --account <a>` (reads the Input Master sheet first). These folders are **examples** only:

| Folder | What it shows |
| --- | --- |
| `offstage/` | The first user's settings: an English B2B iGaming podcast (niche pack `igaming`), one host with name keywords and hashtags (D-25), timezone Asia/Kolkata, pack approvals. No handles, IDs or secrets. |
| `greenleaf/` | A made-up generic brand: Spanish plant-based cooking, niche pack `default`, Europe/Madrid, item approvals. Used by the general E2E test. |

Copy one to start: `cp examples/accounts/greenleaf/config.json accounts/<a>/config.json`, then run onboarding to fix
every answer. Schema: `02_Common_Teams/onboarding/profile.schema.json`.
