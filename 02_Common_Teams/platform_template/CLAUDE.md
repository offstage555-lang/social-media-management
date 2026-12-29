# CLAUDE.md (PLATFORM_NAME team, PLATFORM_ID) — planned

Not active until `platform.json` says `"built": true` and the owner said yes (root CLAUDE.md). When built, this file tells
CUE how to work with the PLATFORM_NAME team, like `04_YouTube/CLAUDE.md` (the newest reference team):

- CUE hands **all PLATFORM_NAME work to `PLATFORM_ID-manager`** (agents/PLATFORM_ID-manager.md). It appoints the other
  agents, checks their work and reports back to CUE. Agents never talk to the owner, never post and never install.
- Account facts only from `accounts/<a>/config.json` + `PROFILE.md` (D-27). Paths below are relative to this folder;
  account data lives in `accounts/<a>/PLATFORM_ID/` (git-ignored).
- The one schedule is `team/jobs.json`, the one tool list `team/tools.json`, the one roster `team/roster.json`
  (generated from `team/src/roster_src.py`; skills and team docs from `tools/build_team_docs.py`, copy it from 04_YouTube).
- Every scheduled post goes through Postiz (`tools/postiz_publish.py`, D-20) after the owner's yes for that exact version.
- Owner-facing lines only through `02_Common_Teams/messages/catalogue.json` (`owner_language`); English in every prompt.
- Questions for the owner (facts that cannot be found) go through the jobs hook `owner_questions` / `answer_question`
  (CUE: `smm.cue questions`, `smm.cue done <id> [answer]`); never guessed.
