# Tools

The machine-readable list of every tool the team uses (purpose, which skills and agents use it, install, check, login) is `team/tools.json`; `python3 -m smm.setup_tools` installs and checks from it, and each skill's section 4 lists its tools from it. The 24 Dec 2026 audit behind it: `docs/TOOLS_AUDIT_2026-12-24.md`. This page covers the owner-facing choices (D-08).

Free plans first (decision D-05). Each user connects their own accounts; agents never take passwords. Check each tool's current plan limits during setup, because they change.

## Profile work (bio, highlights, stories, lives)

The Instagram API cannot change the bio, name field, highlights or profile picture, and cannot start a live. So these always have a manual path. Per account: `profile_mode = tool` or `manual`, changeable any time from the sheet.

| Job | Tool route (connect one) | Manual route |
| --- | --- | --- |
| Stories | Instagram API story publishing (business accounts), or the scheduler below | Owner posts from the phone with the prepared file |
| Bio, name field, link | Meta Business Suite (official, free) | System writes the exact text; owner pastes it in the app |
| Highlights | none (app only) | System lists which stories go into which highlight, with the cover image |
| Lives | none (app only) | System writes the plan: topic, guest, questions, time (IST) |

## Scheduling and publishing (pick one)

| Tool | Why | Watch |
| --- | --- | --- |
| Buffer | Simple, API, free plan; used in the old kit | Free plan posts-per-channel limit |
| Metricool | Scheduling plus analytics, free plan | Free plan limits |
| Meta Business Suite | Official, free, stories and posts | No public API for our code; manual or browser use |
| Instagram Graph API directly | Free, no middle tool | Needs publish permission on the Meta app (D-01) |

## Community

| Job | Tool | Note |
| --- | --- | --- |
| Comment and DM replies | Instagram Graph API (official) | Needs messaging and comment permissions; replies only from approved templates |
| Comment-to-DM automation | Meta Business Suite automations (free) or ManyChat (free plan) | One fixed template approved by the owner |
| Leads | Meta Business Suite labels (D-04) | Plus wherever the user asks |

## Production

| Job | Tool |
| --- | --- |
| Transcript | faster-whisper (free, local; `tools/transcribe.py`, own reels in `tools/media_frames.py`) |
| Clip cutting | Owner's editor environment folder (D-03), ffmpeg |
| Carousel and cover design | `tools/render.py` from the writer's `brief.json` (Pillow; Playwright for HTML), or Canva by the owner |
| Storage | Google Drive (owner's), GitHub for code only |
