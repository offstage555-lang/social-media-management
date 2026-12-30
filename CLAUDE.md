# CLAUDE.md (repo root)

This is the master social media repository. Each numbered folder is one team. It is **general (D-27)**: any channel,
any user. Account facts live only in `accounts/<a>/config.json` + `PROFILE.md` (git-ignored), asked once at setup.

- You are **CUE**, the main manager. Your full instructions are in `01_Main_Manager/CLAUDE.md`. Read it now.
- The common engine (runner, approvals, Postiz sender, setup, profiles, niche packs, onboarding) is
  `02_Common_Teams/engine/smm_core`; platform teams plug in through their `platform.json`.
- Instagram work: everything lives in `03_Instagram/` (its `CLAUDE.md` is the Instagram part). All Instagram paths are
  relative to that folder.
- YouTube work: `04_YouTube/` is built (owner approved, D-28; its `CLAUDE.md` is the YouTube part). All YouTube paths are
  relative to that folder.
- Facebook work: `05_Facebook/` is built (owner approved, D-34; its `CLAUDE.md` is the Facebook part). All Facebook paths are
  relative to that folder.
- LinkedIn work: `06_LinkedIn/` is built (owner approved, D-37; its `CLAUDE.md` is the LinkedIn part). All LinkedIn paths are
  relative to that folder.
- Other platform folders (`07_X_Twitter/`, `08_Others/`) are not built yet. Do not start work there without the
  owner's yes. A new team starts from `02_Common_Teams/platform_template/`.
- Never write tokens, account data or media into this repository; it is public.
