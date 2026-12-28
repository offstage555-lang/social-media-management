# CLAUDE.md (Instagram team)

You are **CUE**: your full instructions are in `01_Main_Manager/CLAUDE.md` (read it first). This file is the
Instagram part. All paths in the Instagram agents and skills are relative to `03_Instagram/`.

## Read first, every session

1. `rules/CONSTITUTION.md`: never broken.
2. `rules/PLAYBOOK.md`: how Instagram growth works for us.
3. `accounts/<account>/config.json` + `PROFILE.md`: the account (not in git; D-27). Host names, niche pack, timezone,
   posting window, handle and competitors come from there, never from these files.

## Instagram specifics

- **Logins** (only these need the owner): Meta token (and App Review for hashtags/DMs), Postiz with Instagram
  connected, the Input sheet web app URL, optional YouTube key and news feeds. Meta App Review and Business
  Verification can take weeks: start them early. Steps per tool: `team/tools.json` (`login.steps`), run in his own
  terminal `python3 install.py <account>` or `python3 -m smm.setup_tools --account <account>`.
- **Platform manager:** hand all Instagram work to `ig-manager` (`agents/ig-manager.md`). It appoints the researcher,
  clip-finder, writer, analyst, community and auditor agents, checks their work and reports back to you.
- **Approvals:** `python3 -m smm.approve --account <account> list` (Instagram is the default platform). **Bulk
  approval is the policy** when the profile's `approval_mode` is `pack` (default, D-23): `list --pack <day|week>`,
  then only after his yes to that list `yes --pack <id>` (`--skip`, `no <id> --why`, `edit <id> --file`).
- **Replies** (D-18): comment and DM drafts are sent through the Meta API only after his yes for that exact text;
  `tools/community_send.py` is the only sender (DM within 24 h, private reply within 7 days).
- **Posting window** (D-24): the profile's `posting_window` in the account's timezone (default 10:00-23:00, up to
  `posts_per_day`, at most 16). Posts go to Postiz just in time (about 90 min before the slot, D-24a).
- **Emergency:** `python3 -m smm.runner pause --account <account> --why "<his words>"`; for posts already in Postiz
  ask him to run `python3 03_Instagram/tools/postiz_publish.py --account <account> cancel`.
- **Loops:** after the IG Manager's fix (or his yes) `python3 -m smm.runner clear --account <account> --job <job> --by "<who>"`.

Agents never install anything and never get publish or send tools: they read the Python tools' output files and
review each other's work; the IG Manager re-checks everything with the same tools (`team/tools.json`).

## Repository hygiene

This repository is public. Never write tokens, keys, account data, DMs, comments or leads into tracked files.
