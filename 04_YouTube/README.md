# 04_YouTube: the YouTube team

A lean AI team, run from Claude Code by CUE, that grows one YouTube channel of 1-hour guest interviews and their
Shorts, for any brand and niche (D-27: every account fact from `accounts/<a>/config.json` + `PROFILE.md`).
**Ship one strong episode a week, learn from the retention curve, and never upload without the owner's yes.**

## How it works

1. **Guest in** (owner -> CUE): a confirmed guest and the LinkedIn URL -> `tools/guest_intake.py` writes the guest card
   (the URL is an identifier only; YC-04).
2. **Guest research** (yt-producer, YT-08): public web sources + the owner's own files; missing info flagged.
3. **Interview script + host prep** (YT-09, YT-10): cold open in the first 30 s, a retention beat every 3-5 minutes,
   25-40 questions with follow-ups, story prompts, tension and payoff, CTAs after 1:00, a chapters plan; the host's
   first 30 seconds and recording tips (frames for real-face thumbnails). Reviewed by yt-auditor (YT-07).
4. **Recording -> INPUT/01_VIDEO** -> transcript -> moment list (YT-22; the owner's own model cuts, D-21).
5. **Edits -> INPUT/02_EDITED/youtube** -> thumbnail frames + brief (YT-24; Studio's suggestion box is the owner's step)
   -> the upload pack (YT-25/26/27/30/32: A/B titles, description, chapters, tags with the host's name keywords,
   pinned comment, end screen) -> the YT Manager's pack review -> CUE -> the owner's yes (pack per day, D-23).
6. **Publish** (Python): Postiz's YouTube provider at the slot (D-20), or the YouTube Data API fallback with
   `publishAt`; captions and playlists through the API extras; quota ledger; Studio-only steps listed for the owner.
7. **Numbers** (Python, official APIs): D1/D7/D28/D90 snapshots, retention curves, CTR, traffic, devices -> the
   analyst's sealed reports -> "Feedback into scripts" -> the Monday upskill proposals.

## The team

| Agent | Jobs |
| --- | --- |
| yt-manager | runs the team, holds all 34 skills, reviews everything, weekly plan, pack review, upskill; reports to CUE |
| yt-researcher | trends, platform watch, hooks, competitors, audience questions |
| yt-producer | guest research, interview script, host prep, moment list |
| yt-writer | upload packs (titles, descriptions, chapters), Shorts and community scripts, comment drafts |
| yt-seo | keywords, video and channel SEO, playlists, end screens, thumbnail briefs |
| yt-analyst | retention, CTR, Shorts, episode reviews, competitors, audience, growth |
| yt-auditor | channel audits; plan, draft and interview reviews |

Python (0 tokens): collector, senders (Postiz / API fallback), extras, quota ledger, transcripts, frames, checkers.

## Folders

```
CLAUDE.md, platform.json   YouTube instructions; the engine's plug-in file (hooks, Postiz provider, coordination)
agents/ skills/            7 agents; 34 job specs YT-00..YT-33 (generated from team/roster.json)
team/                      jobs.json (schedule), roster.json, tools.json, generated DELIVERABLES/SCHEDULE/APPROVALS/OWNER_IO/ESCALATION
rules/                     CONSTITUTION (YC), PLAYBOOK (YP), PLATFORM_FACTS (YF)
src/yt/                    post_check, media_spec, api (quota, OAuth), uploads, postiz_settings, guest, yt_jobs
tools/                     senders, collector, guest intake, transcripts, frames, checkers, analytics, build_team_docs
examples/ workflows/ docs/ good examples (also the dry-run fixtures); the guest-episode and weekly flows; shared changes
tests/                     no network; fakes for Postiz and Google; a simulated 14-day run with a guest episode
```

Tests: `cd 04_YouTube && python3 -m pytest -q` (and `ruff check --select E9,F,B .`).
