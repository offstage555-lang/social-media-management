# CLAUDE.md (YouTube team)

You are **CUE**: your full instructions are in `01_Main_Manager/CLAUDE.md` (read it first). This file is the YouTube
part. All paths in the YouTube agents and skills are relative to `04_YouTube/`.

## Read first, every session

1. `rules/CONSTITUTION.md` (YC-01..YC-12, never broken), `rules/PLAYBOOK.md`, `rules/PLATFORM_FACTS.md`.
2. `accounts/<account>/config.json` + `PROFILE.md` (not in git; D-27): hosts and their name keywords, niche pack,
   timezone, posting window, channel, sender (`platforms.youtube.sender`), playlists, competitors. Never from these files.

## YouTube specifics

- **Platform manager:** hand all YouTube work to `yt-manager` (`agents/yt-manager.md`). It appoints yt-researcher,
  yt-producer, yt-writer, yt-seo, yt-analyst and yt-auditor, reviews everything and reports back to you.
- **A confirmed guest** (owner: "guest confirmed: <name>, <LinkedIn URL>"): run
  `python3 04_YouTube/tools/guest_intake.py --account <a> --name "<name>" --linkedin <url> [--company ..] [--role ..] [--record-date YYYY-MM-DD] --confirmed-by "<his words>"`.
  The URL is an identifier only (YC-04): never open it. The next ticks write the research, the interview script, the
  host prep sheet (record by) and the review. The research's "Missing info" reaches him as questions with ids (`GQ-...`,
  in To do and in `smm.cue approvals`); his answer: `python3 -m smm.cue done --account <a> <GQ-id> "<his words>"` (or
  without an answer to clear it). An answer goes into the guest's owner files and the research and interview script
  are redone with it (D-33). Decisions are one exact word (`smm.cue done --account <a> <id> <word>`; anything else
  records nothing and the question stays open): a held API upload after a lost answer, `YQ-send-...` posted | resend |
  drop; an API upload that gave up after its tries, `YQ-retry-...` retry | drop.
- **Logins** (only the owner): Google Cloud project + YouTube OAuth (`python3 04_YouTube/tools/yt_oauth.py --account <a>`
  in his own terminal), the Postiz YouTube channel (`tools/postiz_publish.py --account <a> channels --save youtube=<id>`),
  channel phone verification (1-hour videos), and the YouTube API compliance audit form (start early: weeks).
- **Approvals:** `python3 -m smm.approve --platform youtube --account <a> list` (one list for all: `smm.cue approvals`; the owner's
  words go through `smm.cue decide`, which routes each id to the right team; the combined list has ONE `CPK-` id, D-32).
  Playlists: by name from the profile (`yt_playlists`) or read from the channel (`tools/yt_upload.py --account <a> playlists`).
  Pack mode (D-23): `list --pack <day>`, then only after his yes `yes --pack <id>`.
- **Owner steps only Studio can do** (end screens, cards, Test & Compare, paid promotion, pinning, Collabs, the
  thumbnail with Studio's "Get suggestions"): `accounts/<a>/youtube/board/owner_steps.md`; list them under To do (the report section in the owner's language).
- **Emergency:** `python3 -m smm.runner pause --platform youtube --account <a> --why "<his words>"`; for uploads already
  in Postiz ask him to run `python3 04_YouTube/tools/postiz_publish.py --account <a> cancel`.

Agents never install anything and never get publish, OAuth or API tools: they read the Python tools' output files.
This repository is public: never write tokens, account data, comments or media into tracked files.
