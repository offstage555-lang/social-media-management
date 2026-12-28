# 03_Instagram: the Instagram team

A lean AI team, run from Claude Code, that grows one Instagram account at a time, for any brand and niche (D-27: account facts from `accounts/<a>/config.json`; example profiles in `examples/accounts/`).

The goal is simple: **ship good posts every week, learn from the numbers, and never post without the owner's yes.**

## How it works (one week)

1. **Research** (Monday): trends, news, competitor outliers, hooks, keywords. One AI run.
2. **Episode in**: the owner or editor drops a new episode in the inputs folder. A script makes the transcript (Whisper, free).
3. **Clip Finder**: scores every moment of the episode and picks the best 5 to 8.
4. **Writer**: writes the week's pack: 3 reels, 1 carousel, captions, keywords, alt text.
5. **Checker** (code, no AI): compliance, hook rules, hashtag count, length. A failed post never reaches the owner.
6. **Owner**: approves each post, the weekly plan and each reply in chat with CUE (`smm.approve`; a Telegram bot later).
7. **Publisher** (code, no AI): uploads the approved media from Drive and schedules only the approved version in our self-hosted Postiz (D-20), which posts it at the slot. The owner never presses publish. Approved replies go out through the Meta API the same way (D-18).
8. **Collector** (code, no AI): pulls the numbers at 24 h, 72 h and 7 days.
9. **Analyst** (Friday) and **CUE** (Sunday): what worked, what to change, next week's plan.

AI runs: the weekly jobs plus the daily ones (news, comments, DMs, captions batch, pack, daily update). A job skips when its inputs did not change, and the runner caps AI runs at 3 per tick and 40 per day (`queue.py`). Everything else is plain Python.

## The team

| Role | Type | Job |
| --- | --- | --- |
| CUE | AI (main session) | Talks to the owner, plans the week, asks only yes/no questions |
| Researcher | AI agent | Trends, news, competitor outliers, hooks, keywords |
| Clip Finder | AI agent | Best moments from an episode transcript, with scores |
| Writer | AI agent | Scripts, carousel text, captions, keywords, alt text |
| Analyst | AI agent | Weekly report: what worked, what to change |
| Collector | Python | Instagram numbers through the official API |
| Checker | Python | Compliance and format rules, before the owner sees anything |
| Publisher | Python | Approved posts only; schedules and posts through Postiz (`tools/postiz_publish.py`) |

Above them sits the **IG Manager**, who appoints these agents, checks everything they make and reports to CUE. Community (comments, DMs) and Auditor (new accounts) are part of the team; a designer is added only when the account needs one. See `docs/ARCHITECTURE.md`.

## Folders

```
CLAUDE.md            Instagram instructions (the root CLAUDE.md points here)
agents/              One file per AI role (installed as Claude Code subagents)
skills/              33 job specs (IG-00 to IG-32); see skills/README.md
team/                roster.json (one source) + deliverables, schedule, approvals, owner I/O, escalation
rules/               The constitution (never-break rules) and the growth playbook
docs/                Architecture, roadmap, research sources
accounts/_template/  The form to fill for a new account (real accounts stay out of git)
src/smm/             Python: checker, approval ledger, publisher, queue, registry, install
tools/               Collector, metrics, checkers, Postiz sender, media frames, photo inbox, hashtag search, news, renderer
team/tools.json      Every tool: purpose, users, install, check, login (setup reads it)
examples/            Good and bad example outputs per agent
workflows/           Daily, weekly, first 30 days, incident, post lifecycle
tests/               Tests for every rule that code enforces
```

## Install (new account)

1. On any machine: `git clone https://github.com/offstage555-lang/social-media-management.git && cd social-media-management && python3 install.py <account>` (Windows `py install.py`; cloud task: `01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`).
   It makes a `.venv`, installs this package with every free tool (`pip install -e "03_Instagram[all]"`, ffmpeg, Whisper, OpenCV, Pillow, Playwright...), installs the team into Claude Code, creates `accounts/<account>/`, walks you through each login and loads the hourly job. The tool list: `team/tools.json`.
2. Developers: `pip install -e ".[dev]"` then `pytest` (all tests must pass); `python -m smm.install` after every `git pull`.
3. Open the repo root (`social-media-management/`) in Claude Code and say "start, account <name>". CUE introduces itself and the tools, fills `PROFILE.md` with you, and asks only for logins and approvals. Tokens go only into your own machine's `.env` (hidden prompt), never into chat.

Nothing account-specific is ever stored in this repository, so the same repo installs for any account.

## Status

Version 0.11: `python3 install.py` on Mac, Linux, Windows and Claude Code cloud (D-22, scheduler per OS via `smm.host`), indexed approval ledger with pack approvals (`smm.approve list --pack day`), daily caption batch and 16 account time slots per day (D-23), Graph API retries and rate-limit stop, comment/DM paging, auto-pause requests, atomic writes, Drive API fetch for cloud. Version 0.9: every tool in `team/tools.json`, one-command install (`install.sh`, `smm.setup_tools`), media frames/transcripts/cover candidates, photo inbox, hashtag search, news pull, renderer, Python numbers blocks for the analyst, publish spec check. Version 0.8: one approval ledger and command (`smm.approve`), media from Drive `INPUT/02_EDITED` with public links, comment and DM collection and approved-reply sending, hourly runner on the owner's MacBook with lock, sandbox, retry/loop policy and checkers on every step. Not yet run on a live account: follow `01_Main_Manager/setup/DEPLOY.md`.

## Safety

This repository is **public**. Never commit tokens, `.env` files, account data, DMs, comments or leads. `.gitignore` blocks the usual paths, and secrets live only in the owner's machine (`accounts/<a>/.env`).
