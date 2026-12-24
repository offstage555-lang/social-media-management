# 03_Instagram: the Instagram team

A lean AI team, run from Claude Code, that grows one Instagram account at a time. First account: OFFSTAGE (an iGaming B2B podcast).

The goal is simple: **ship good posts every week, learn from the numbers, and never post without the owner's yes.**

## How it works (one week)

1. **Research** (Monday): trends, news, competitor outliers, hooks, keywords. One AI run.
2. **Episode in**: the owner or editor drops a new episode in the inputs folder. A script makes the transcript (Whisper, free).
3. **Clip Finder**: scores every moment of the episode and picks the best 5 to 8.
4. **Writer**: writes the week's pack: 3 reels, 1 carousel, captions, keywords, alt text.
5. **Checker** (code, no AI): compliance, hook rules, hashtag count, length. A failed post never reaches the owner.
6. **Owner**: approves each post, the weekly plan and each reply in chat with CUE (`smm.approve`; a Telegram bot later).
7. **Publisher** (code, no AI): schedules only the approved version (text and media) in Buffer, which posts it at the calendar time. The owner never presses publish. Approved replies go out through the Meta API the same way (D-18).
8. **Collector** (code, no AI): pulls the numbers at 24 h, 72 h and 7 days.
9. **Analyst** (Friday) and **CUE** (Sunday): what worked, what to change, next week's plan.

About 10 AI runs a week. Everything else is plain Python.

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
| Publisher | Python | Approved posts only; schedules and posts through Buffer |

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
tools/               Ported scripts: collector, metrics, compliance and research/script checkers, Buffer
examples/            Good and bad example outputs per agent
workflows/           Daily, weekly, first 30 days, incident, post lifecycle
tests/               Tests for every rule that code enforces
```

## Install (new account)

1. Get the code: `git clone https://github.com/offstage555-lang/social-media-management.git`, then `cd social-media-management/03_Instagram`.
2. Python 3.10 or newer: `pip install -e ".[dev]"`, then `pytest` (all tests should pass).
3. Install the team into Claude Code: `python -m smm.install` (writes `.claude/` at the repo root; run again after every `git pull`).
4. Copy `accounts/_template/` to `accounts/<your-account>/` and fill `PROFILE.md`, or link your Input Master sheet (`docs/INPUT_SHEET.md`).
5. Open the repo root (`social-media-management/`) in Claude Code. CUE (the main manager) walks you through the rest: Meta app, Drive folders, publishing tool, editor folder, schedule. Tokens go only into your own machine's `.env`, never into chat.

Nothing account-specific is ever stored in this repository, so the same repo installs for any account.

## Status

Version 0.8: one approval ledger and command (`smm.approve`), media from Drive `INPUT/02_EDITED` with public links, comment and DM collection and approved-reply sending, hourly runner on the owner's MacBook with lock, sandbox, retry/loop policy and checkers on every step. Not yet run on a live account: follow `01_Main_Manager/setup/DEPLOY.md`.

## Safety

This repository is **public**. Never commit tokens, `.env` files, account data, DMs, comments or leads. `.gitignore` blocks the usual paths, and secrets live only in the owner's machine (`accounts/<a>/.env`).
