# Architecture

> **Since v0.13 (D-27):** the platform-independent Python (runner, queue, registry, approval ledger, publisher, Postiz sender, setup, host, fileio, skill finder, cloud, checker framework) lives in the common engine `02_Common_Teams/engine/smm_core`; this team keeps the Instagram parts (`src/smm/community.py`, `graph.py`, `media_spec.py`, `tools/`) and plugs in through `platform.json`. `smm.<module>` names below still work (shims). Account facts come from the profile (`smm_core.profile`), niche rules from `02_Common_Teams/niche_packs/`.

Lean by design: **few AI agents, most work in plain Python, one fixed weekly loop.** The previous kit (`harsh-ai-social-media-management-agents`, 33 agents) taught us that a large org chart on a small account produces structure, not posts. This one is built around shipping the first real post.

## Principles

1. **Code does what can be counted.** Fetching data, maths, format checks, compliance, publishing: Python, 0 tokens.
2. **AI does what needs judgement.** Picking moments, writing hooks, explaining numbers, planning. One model call per job.
3. **One weekly batch, not a 15-minute loop.** An episode arrives, one pack is built, the owner approves once.
4. **Every rule that must hold is in code and has a test.** A rule only written in a prompt can be forgotten.
5. **Grow the team with the account.** A new agent is added when data shows the work exists, not before.

## Roles

| Role | Runs | Model | Reads | Writes |
| --- | --- | --- | --- | --- |
| CUE (main manager) | whenever the owner talks; daily summary; Sunday plan | Sonnet | IG Manager reports, owner inbox | owner messages, decisions |
| IG Manager (IG-00) | its jobs in `team/jobs.json` (brief, upskill proposals, weekly plan, pack review, daily update, workflow) | Sonnet | `board/`, `accounts/<a>/instagram/` | quality verdicts, lessons, workflow, milestones, proposals |
| Auditor | new account, every 90 days, weekly post audit, every draft review and the weekly plan review | Sonnet | profile, last 30 posts, drafts, the plan | `audits/`, `checks/` |
| Community | when new comments or DMs exist (crisis check hourly) | Haiku | `community/*_new.csv`, templates | reply drafts (`## item` blocks), leads, flags |
| Researcher | Monday research, 3 news rounds + brief a day, Thursday refresh | Haiku, Sonnet for the weekly scan | `rules/PLAYBOOK.md`, RSS list, collector data | `research/IG_*_<date>.md` |
| Clip Finder | When a new transcript lands | Sonnet | transcript, `research/<week>.md` | `clips/<episode>.md` (moments, scores, timestamps) |
| Writer | Tuesday scripts (after the plan yes, again on new clips), Wednesday post pack and design briefs | Sonnet | clips, research, `rules/PLAYBOOK.md`, owner taste | `scripts/IG_reel_*.md` (`tools/script_check.py`), `pack/<week>/post_<n>.md` with `Media:` (`tools/pack_check.py`) |
| Analyst | Monday competitors, daily spike / 72-hour checks when flagged, Friday report, monthly audience and growth | Haiku | collector tables (numbers locked by Python) | `analysis/`, `reports/` |
| Collector | 4 times a day (numbers), hourly (comments and DMs) | Python | Instagram Graph API (read) | `data/*.csv`, `community/*_new.csv` |
| Checker | On every file a writer produces | Python | the post file | pass, or a list of fixes |
| Publisher | Hourly, after the owner's yes | Python | the one ledger, post + media sha256, media file in `INPUT/02_EDITED`, slot | Postiz (upload + schedule via `tools/postiz_publish.py`; Postiz posts at the slot), `board/published.csv`, `board/postiz_log.csv` |
| Reply sender | Hourly, after the owner's yes | Python | the one ledger, the draft block, Meta's windows | Graph API reply / private reply / DM, `community/sent.csv` (no text) |
| Approval ledger | When the owner answers CUE (or later a bot) | Python (`smm.approve`) | items waiting | `board/approvals.csv` |
| Runner | Hourly on the owner's MacBook (launchd, D-15) | Python (`smm.runner tick`) | `team/jobs.json`, state, facts, ledger | runs due jobs, checks outputs, sandboxes AI runs, retries / blocks / freezes |

## The weekly loop

```
Mon  Researcher -> research/<week>.md
     (episode arrives) transcript -> Clip Finder -> Writer -> Checker -> owner (one approval for the pack)
     Publisher -> tools/postiz_publish.py -> self-hosted Postiz -> posted at the slot (no button for the owner)
Daily Collector -> numbers at 24 h / 72 h / 7 d
Fri  Analyst -> reports/<week>.md
Sun  CUE -> next week's plan -> owner yes/no
```

## Where things live

| What | Where | Why |
| --- | --- | --- |
| Code, agents, rules | this repo (public) | versioned, reviewable |
| Account profile, data, drafts, reports, ledger | `accounts/<name>/` on the owner's MacBook (optional private state repo) | never public |
| Secrets | `accounts/<name>/.env` on the MacBook (never read by agents) | never in git |
| Owner inputs | Google Sheet (Input Master) | works from the phone |
| Owner approvals | Chat with CUE → `board/approvals.csv` (D-17); a Telegram bot later | one ledger for every sender |

## Growing the team

| Trigger (from data) | Add |
| --- | --- |
| Designs needed every week and a brand kit exists | Designer (HTML to PNG renderer) |
| 200 followers | Trial Reels testing in the Writer's plan |
| 1,000 followers | Audience analysis, posting-time analysis |

## Safety in code (v0.8)

- **One ledger** (`smm.approval`): `board/approvals.csv`, one row per answer (id, kind, path relative to `accounts/<a>/instagram`, sha256, media sha256, yes/no, expiry). The publisher, `tools/postiz_publish.py` and `tools/community_send.py` all check it; nothing else decides what may be sent.
- **Sandbox**: before each AI run the runner snapshots every file outside `accounts/<a>/instagram/` (the whole repo incl. `.claude/`, `.git/hooks`, `.git/config`, `.git/info`, other accounts), the files only Python writes inside it (ledger, logs, state, `data/`, `config.json`, `community/items_seen.csv`), sensitive files in `$HOME` (shell rc files, `.gitconfig`, `.ssh`, `Library/LaunchAgents`, `~/.claude/settings*.json`) and the Drive inboxes. After the run any change is reverted and the run fails (`sandbox`); in the inboxes a change fails the run but is never undone and new files are allowed (the editor may drop files any time).
- **Owner writes during a run** (`smm.approve`, `pause`, `resume`, `clear`) are signed in `accounts/<a>/owner_journal.csv` with the key `accounts/<a>/.owner_key` (read before the run; agents are denied it); the sandbox keeps a change only when its final sha256 has a valid signed line. A `clear` during a running tick is queued (`owner_requests.csv`) and applied when the tick ends.
- **What the CLI allows** (`claude -p`, checked against `claude --help`; verify once on the Mac): `--restricted` ignores user/project/local settings files, confines the file tools to the working directory (the repo root) and lets only a person approve writes to settings, git and tool-configuration files (no person = denied); `--tools Read,Glob,Grep,Write,Edit,WebSearch,WebFetch,Bash`; `--allowedTools` limits Write/Edit to `accounts/<a>/instagram/**` and Bash to the named read-only check tools; `--disallowedTools` denies `.env` reads and the protected files. The Python sandbox above is the hard guard either way.
- **Retry policy** (`smm.runner` + `smm.registry`): one retry with the failure note in the prompt (inside the slot window), then blocked; first-run jobs stop retrying; 3 same failures in 7 days = frozen until `smm.runner clear`.
- **Lock**: `board/tick.lock` lets one tick run at a time; the tick refreshes it before every job; a lock whose process is dead or whose heartbeat is older than 2 h is taken over by an atomic rename (only one taker wins).
- **Replies**: the recipient and the received time come from what the collector saw (`community/items_seen.csv`, `*_new.csv`), never from the agent's draft; `smm.approve list/show` print the recipient. A failed Postiz call or reply send is retried at the next tick; a post send that stopped midway is first looked up in Postiz (same channel and caption) and only sent again when it is not there; a reply send that stopped midway is never resent and is reported. A post the platform refused at the slot (Postiz state ERROR) is reported and never resent automatically.

## Approval channels (D-17)

Today the owner answers CUE in chat and CUE runs `python3 -m smm.approve --account <a> yes|no|edit <id>`. A Telegram bot later
needs only the same two functions, nothing new in the ledger or the senders:

```python
from smm import approval
items = approval.pending(ig_dir, niche, now)        # id, kind, title, text, sha256, first_seen, expired, missing_media
approval.decide(ig_dir, item_id, "yes" | "no" | "edit", by="telegram:<owner chat id>", why="...", new_text=None)
```

The bot must (1) answer only messages from the owner's own chat ID, (2) show the exact text and the sha256 prefix before the
yes, (3) record one decision per message, never a batch, and (4) never run on the agents' side (it is the owner's channel).
