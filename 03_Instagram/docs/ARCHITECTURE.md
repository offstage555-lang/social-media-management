# Architecture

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
| IG Manager (IG-00) | every cloud run (hourly) | Sonnet | everything in `board/` and `accounts/<a>/` | queue, status, quality verdicts, lessons, workflow, milestones |
| Auditor | once per new account, then every 90 days | Sonnet | profile, last 30 posts | `audit/` |
| Community | daily, when new comments or DMs exist | Haiku | comments, DMs, templates | drafts, leads, flags |
| Researcher | Monday; daily news only if a new item exists | Haiku, Sonnet for the weekly scan | `rules/PLAYBOOK.md`, RSS list, collector data | `research/<week>.md` |
| Clip Finder | When a new transcript lands | Sonnet | transcript, `research/<week>.md` | `clips/<episode>.md` (moments, scores, timestamps) |
| Writer | After Clip Finder, or for a planned carousel | Sonnet | clips, research, `rules/PLAYBOOK.md`, owner taste | `scripts/IG_reel_*.md` (ig-22, `tools/script_check.py`), then `pack/<week>/post_*.md` (`smm.checker`) |
| Analyst | Friday, only if new numbers exist | Haiku | collector tables (numbers locked by Python) | `reports/<week>.md` |
| Collector | Daily; snapshots at 24 h, 72 h, 7 d | Python | Instagram Graph API (read only) | `data/*.csv` |
| Checker | On every file a writer produces | Python | the post file | pass, or a list of fixes |
| Publisher | After the owner's yes | Python | approved post, sha256 match | Buffer queue (posts at the slot), `board/published.csv` |
| Router | Hourly (cloud) or every 15 min (local) | Python | queue, facts | runs the next due job |

## The weekly loop

```
Mon  Researcher -> research/<week>.md
     (episode arrives) transcript -> Clip Finder -> Writer -> Checker -> owner (one approval for the pack)
     Publisher -> Buffer queue -> posted at the calendar slot (no button for the owner)
Daily Collector -> numbers at 24 h / 72 h / 7 d
Fri  Analyst -> reports/<week>.md
Sun  CUE -> next week's plan -> owner yes/no
```

## Where things live

| What | Where | Why |
| --- | --- | --- |
| Code, agents, rules | this repo (public) | versioned, reviewable |
| Account profile, data, drafts, reports | `accounts/<name>/` locally, or a private state repo for the cloud task | never public |
| Secrets | `accounts/<name>/.env` locally, or the cloud task's secret store | never in git |
| Owner inputs and approvals | Google Sheet (Input Master) | works from the phone |

## Growing the team

| Trigger (from data) | Add |
| --- | --- |
| Designs needed every week and a brand kit exists | Designer (HTML to PNG renderer) |
| 200 followers | Trial Reels testing in the Writer's plan |
| 1,000 followers | Audience analysis, posting-time analysis |
