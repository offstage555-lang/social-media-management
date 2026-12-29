# social-media-management

One master repository for the AI social media team. Each folder is one team, on one standard. **General (D-27): any channel, any user.** Nothing about one account is in code, rules or skills; every account fact (brand, hosts and their name keywords/hashtags, niche pack, audience regions and language, timezone, posting window, handles, episode link, approval mode, ...) comes from `accounts/<a>/config.json` + `PROFILE.md`, asked once at setup (`python3 -m smm.onboard`, the Input Master sheet first). Example profiles: `examples/accounts/`. Code, agents, skills and docs live here; account data, media and outputs never do (they stay on Drive or the owner's machine).

| Folder | What it is | Status |
| --- | --- | --- |
| `01_Main_Manager/` | CUE, the main manager: the only one who talks to the owner, manages every platform team | `CLAUDE.md`, `agents/cue.md`, 13 `mm-*` skills; one report, approval list and calendar across platforms (`python3 -m smm.cue`) |
| `02_Common_Teams/` | Shared by all platforms: the common engine `engine/` (`smm_core`), `platform_template/`, `niche_packs/`, `onboarding/` (question bank, profile schema), core rules, knowledge, third-party skills | engine v0.13; video editing and design teams planned |
| `03_Instagram/` | Instagram team (a platform plug-in, `platform.json`): IG Manager, 6 agents, 33 skills, rules, Instagram checks, Graph API collectors and tools | v0.13 |
| `04_YouTube/` | YouTube team (a platform plug-in, D-28): YT Manager, 6 agents, 34 skills, guest-episode pipeline (LinkedIn as identifier only), upload checker, Postiz YouTube settings, Data API fallback with quota ledger, Analytics collector | v0.1 |
| `05_Facebook/` | Facebook team (a platform plug-in, D-34): FB Manager, 6 agents, 32 skills, the posts-a-day ramp, caption checker (line 1 with the search phrase, host-name keywords, no bait, link allowance), Postiz Facebook settings, Graph API fallback, Insights collector, comment and Messenger replies, Collab invites only with the guest's permission | v0.1 |
| `06_LinkedIn/` | LinkedIn team | planned |
| `07_X_Twitter/` | X (Twitter) team | planned |
| `08_Others/` | Other platforms and tools | planned |
| `INPUT/` | Description of the input folders; real inputs stay on Drive | reference only |
| `accounts/` | Real account data on the owner's machine (git-ignored) | README only |
| `examples/` | Example account profiles (no secrets, no real IDs): `offstage` (the first user), `greenleaf` (made up) | reference |

## Install

One command on any machine (Mac, Linux server, Windows, or a Claude Code cloud session; installs every free tool, then asks only for logins):

```
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management
python3 install.py <account>     # Windows: py install.py <account>; Mac/Linux shortcut: ./install.sh <account>
```

Where it runs (D-24): the owner's own PC (MacBook first; Windows and Linux PCs too). No 24-hour server: the hourly run, Postiz (Docker) and the Tailscale Funnel run only while the PC is on; off = nothing runs, and when it wakes missed posts move to the next free slots in the posting window (10:00-23:00 in the account's timezone (profile `posting_window`)) and missed weekly jobs run once. A Claude Code cloud task (`01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`) is optional and also needs the PC on. Approvals: the owner approves a day's or week's pack in one go (D-23). Exact steps per target: `INSTALL_GUIDE.md` section 0.

Then open the `social-media-management/` folder in Claude Code and say **"start, account <name>"**. CUE introduces itself and the tools, asks the account's profile questions once (onboarding; most answers come from the Input Master sheet), then only logins and approvals. Every day: `python3 -m smm.cue report --account <name>` (one report for all platforms). Instagram checklist: `01_Main_Manager/setup/DEPLOY.md`. **Final installation of the whole project (cloud, Mac, Linux server or Windows, every platform, Postiz scheduler, HTTPS, backups): [`INSTALL_GUIDE.md`](INSTALL_GUIDE.md).** Status any time: `python3 -m smm.setup_tools --account <name> --check` (from `03_Instagram/`). Third-party Claude skills and CLIs (skill finder, HyperFrames, humanizer, marketing SEO, Anthropic design skills, ...) install pinned and licence-checked from `02_Common_Teams/third_party/skills.lock.json`; new ones only after the owner's yes and the auditor's review (D-26, `python3 -m smm.skillfinder status`).

## Scheduling

Every scheduled post on every platform goes through our self-hosted [Postiz](https://github.com/gitroomhq/postiz-app) (AGPL-3.0) via `03_Instagram/tools/postiz_publish.py`, only after the owner's yes for that exact version (decisions D-14, D-20 in `03_Instagram/docs/DECISIONS.md`). Finished clips come from the owner's own model through Drive `INPUT/02_EDITED/<platform>` (D-21).

## Safety

This repository is public. Never commit tokens, `.env` files, account data, media, DMs, comments or leads.

## Common engine and platform teams (D-27)

`02_Common_Teams/engine/smm_core` holds everything platform-independent (runner core and sandbox, queue, registry,
approval ledger, publisher and the one Postiz sender, setup and install, host and scheduler adapters, file I/O, skill
finder, cloud mode, checker framework, profile, niche packs, onboarding, CUE's cross-platform views). A platform team
is a numbered folder with a `platform.json` (template: `02_Common_Teams/platform_template/`); `python3 -m smm.<module>`
keeps working from `03_Instagram/` through thin shims. Platform-only code sits behind hooks named in `platform.json` (`community`, `api`, `media_spec`, `jobs`: Instagram's NEEDS, secret names and dry-run fixtures are `03_Instagram/src/smm/ig_jobs.py`). Teams install into Claude Code side by side: `.claude/.smm_install.json` records each team's agents and skills; `python3 -m smm.install <team folder> [--remove]` touches only that team's files (another team's or the owner's own files are kept and reported as conflicts). Tests: `cd 03_Instagram && python3 -m pytest -q` and
`cd 02_Common_Teams/engine && python3 -m pytest -q`.
