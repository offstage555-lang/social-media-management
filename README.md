# social-media-management

One master repository for the AI social media team. Each folder is one team, on one standard. Code, agents, skills and docs live here; account data, media and outputs never do (they stay on Drive or the owner's machine).

| Folder | What it is | Status |
| --- | --- | --- |
| `01_Main_Manager/` | CUE, the main manager: the only one who talks to the owner, manages every platform team | setup scripts, Input Master and CUE skills ported; CUE's instructions still in `03_Instagram/CLAUDE.md` |
| `02_Common_Teams/` | Teams shared by all platforms (video editing, design, research) and the core rules every team follows | core rules ported; teams planned |
| `03_Instagram/` | Instagram team: IG Manager, 6 agents, 33 skills, rules, Python checks and tools (`team/tools.json`) | v0.10.0, being built |
| `04_YouTube/` | YouTube team | planned |
| `05_Facebook/` | Facebook team | planned |
| `06_LinkedIn/` | LinkedIn team | planned |
| `07_X_Twitter/` | X (Twitter) team | planned |
| `08_Others/` | Other platforms and tools | planned |
| `INPUT/` | Description of the input folders; real inputs stay on Drive | reference only |
| `accounts/` | Real account data on the owner's machine (git-ignored) | README only |

## Install

One command on any machine (Mac, Linux server, Windows, or a Claude Code cloud session; installs every free tool, then asks only for logins):

```
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management
python3 install.py <account>     # Windows: py install.py <account>; Mac/Linux shortcut: ./install.sh <account>
```

Where it runs (D-24): the owner's own PC (MacBook first; Windows and Linux PCs too). No 24-hour server: the hourly run, Postiz (Docker) and the Tailscale Funnel run only while the PC is on; off = nothing runs, and when it wakes missed posts move to the next free slots in the posting window (10:00-23:00 IST) and missed weekly jobs run once. A Claude Code cloud task (`01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`) is optional and also needs the PC on. Approvals: the owner approves a day's or week's pack in one go (D-23). Exact steps per target: `INSTALL_GUIDE.md` section 0.

Then open the `social-media-management/` folder in Claude Code and say **"start, account <name>"** with the company and account details. CUE introduces itself and the tools (`03_Instagram/team/tools.json`), and asks only for logins and approvals. Instagram checklist: `01_Main_Manager/setup/DEPLOY.md`. **Final installation of the whole project (cloud, Mac, Linux server or Windows, every platform, Postiz scheduler, HTTPS, backups): [`INSTALL_GUIDE.md`](INSTALL_GUIDE.md).** Status any time: `python3 -m smm.setup_tools --account <name> --check` (from `03_Instagram/`). Third-party Claude skills and CLIs (skill finder, HyperFrames, humanizer, marketing SEO, Anthropic design skills, ...) install pinned and licence-checked from `02_Common_Teams/third_party/skills.lock.json`; new ones only after the owner's yes and the auditor's review (D-26, `python3 -m smm.skillfinder status`).

## Scheduling

Every scheduled post on every platform goes through our self-hosted [Postiz](https://github.com/gitroomhq/postiz-app) (AGPL-3.0) via `03_Instagram/tools/postiz_publish.py`, only after the owner's yes for that exact version (decisions D-14, D-20 in `03_Instagram/docs/DECISIONS.md`). Finished clips come from the owner's own model through Drive `INPUT/02_EDITED/<platform>` (D-21).

## Safety

This repository is public. Never commit tokens, `.env` files, account data, media, DMs, comments or leads.
