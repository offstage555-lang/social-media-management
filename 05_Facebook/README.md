# 05_Facebook: the Facebook team

A lean AI team, run from Claude Code by CUE, that turns each long episode and its clips into Facebook reach among
non-followers, plus a small, steady flow of qualified contacts (comments, Messenger), for any brand and niche (D-27: every
account fact from `accounts/<a>/config.json` + `PROFILE.md`). **Grow on the ramp, write for search and non-followers,
never post or reply without the owner's yes.** Built with the owner's yes, 29 Dec 2026 (D-34, FD-01..FD-07).

## How it works

1. **Episode in** (INPUT/01_VIDEO): the transcript and the Instagram/YouTube clip lists are copied (`tools/transcribe.py`).
2. **Clip picks** (fb-clip-finder, FB-13/FB-09): reels 15-90 s, one 60-90 s cut, the full episode; the owner's model cuts (D-21).
3. **Covers and cards** from real frames (`tools/cover_frames.py`, FB-18/FB-19); text, card and story drafts on Tuesday (FB-15/18/20).
4. **Daily pack** (fb-writer, FB-14/16/17/20/21): one post file per cut and draft, at most the ramp's cap a day (FD-01);
   line 1 with the search phrase, the host's name keywords, 0-3 hashtags; the FB Manager's pack review.
5. **One approval** (CUE): the day's Facebook pack inside ONE combined `CPK-` id with Instagram and YouTube (D-32).
6. **Publish** (Python): Postiz's Facebook provider just in time (D-20, D-24a); the Graph API fallback only with sender `api`
   (FD-07); Collab invites only with the guest's recorded permission (FC-10).
7. **Community**: comments and Messenger collected hourly; drafts twice (Messenger three times) a day; the owner's yes; sent
   inside Meta's windows (Messenger 24 h, private reply 7 days; FD-04). Groups stay manual (no API).
8. **Numbers** (Python, Graph API Insights): reels and the length test (Thu), growth (Fri), 28-day review, Page health (Mon).

## The team

| Agent | Jobs |
| --- | --- |
| fb-manager | runs the team, holds all 32 skills, reviews everything, weekly plan, pack review, upskill; reports only to CUE |
| fb-researcher | trends, platform watch, hooks, search phrases, competitor Pages, audience questions, timing |
| fb-clip-finder | clip picks and the crosspost plan from the shared clip list |
| fb-writer | captions for reels, the full episode, text, cards, stories; SEO and alt text; covers |
| fb-community | comment and Messenger drafts, lead tags, crisis check |
| fb-analyst | reels and length test, growth, 28-day review, Page health |
| fb-auditor | Page audits; plan and draft reviews; media format and post checks |

Python (0 tokens): collector, senders (Postiz / Graph API fallback), Collab invites, comment and Messenger collect/send,
transcripts and shared clip lists, frames, checkers, the token check.

## Folders

```
CLAUDE.md, platform.json   Facebook instructions; the engine's plug-in file (hooks, Postiz provider, slot offset, community agent)
agents/ skills/            7 agents; 32 job specs FB-00..FB-31 (generated from team/roster.json)
team/                      jobs.json (schedule), roster.json, tools.json, generated DELIVERABLES/SCHEDULE/APPROVALS/OWNER_IO/ESCALATION
rules/                     CONSTITUTION (FC), PLAYBOOK (FP), PLATFORM_FACTS (FF); docs/DECISIONS.md (FD)
src/fb/                    post_check, media_spec, ramp, api, community, sender, collab, postiz_settings, fb_jobs
tools/                     senders, collector, Collab, community collect/send, transcripts, frames, checkers, analytics, build_team_docs
examples/ workflows/       good examples (also the dry-run fixtures); the weekly and episode flows
tests/                     no network; fakes for Postiz and the Graph API; a simulated 14-day run
```

Tests: `cd 05_Facebook && python3 -m pytest -q` (and `ruff check --select E9,F,B .`).
