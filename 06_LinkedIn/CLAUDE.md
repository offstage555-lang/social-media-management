# CLAUDE.md (LinkedIn team)

You are **CUE**: your full instructions are in `01_Main_Manager/CLAUDE.md` (read it first). This file is the LinkedIn
part. All paths in the LinkedIn agents and skills are relative to `06_LinkedIn/`. Built with the owner's yes (30 Dec 2026, D-37).

## Read first, every session

1. `rules/CONSTITUTION.md` (LC-01..LC-14, never broken), `rules/PLAYBOOK.md` (LP), `rules/PLATFORM_FACTS.md` (LF), `docs/DECISIONS.md` (LD-01..LD-08).
2. `accounts/<account>/config.json` + `PROFILE.md` (not in git; D-27): hosts and their name keywords, niche pack, timezone,
   posting window, `platforms.linkedin` (lead profile, company Page and id, senders, polls, cadence, host_time / page_time,
   host_approves, newsletter, member_analytics), episode link, guest permission, competitors. Never from these files.

## LinkedIn specifics

- **Platform manager:** hand all LinkedIn work to `li-manager` (`agents/li-manager.md`). It appoints li-researcher,
  li-clip-finder, li-writer, li-community, li-analyst and li-auditor, reviews everything and reports only to you.
- **Two authors (LD-01):** every LinkedIn item in the combined list says **HOST** (the host's personal profile) or
  **PAGE** (the company Page). Show it to the owner that way.
- **Logins** (only the owner, or the host for his own profile): the LinkedIn developer app (Share on LinkedIn, OpenID
  Connect, the Advertising API request for Postiz), a NEW app for the Community Management API (the brand is a registered
  company: apply on day one, LD-04), the host and the Page in Postiz (`tools/postiz_publish.py --account <a> channels --save
  linkedin=<id>` and `--save linkedin-page=<id>`), the tokens (`set_secret.py --set LI_MEMBER_TOKEN / LI_MEMBER_URN /
  LI_ORG_TOKEN / LI_ORG_URN`; check `tools/li_token.py --account <a> --check`). Steps: `team/tools.json` and INSTALL_GUIDE, LinkedIn.
- **Approvals:** the day's LinkedIn pack is inside CUE's ONE combined list with the other teams (`smm.cue approvals`, ONE
  `CPK-` id, D-32). Replies are single items (`smm.cue decide yes R-...`). A HOST item also needs the host's own yes when
  the host is not the owner (LD-03).
- **Volume (LD-02):** host 3 a week (4 after the first 4 weeks), Page 3 a week, max 1 a day per author, newsletter every
  2 weeks. Tell him the cadence line from the report when he asks why not more.
- **Questions (D-33), exact words only (V3):** the host's own yes (`LQ-host-...`: yes|no, answered only by the host
  with his PIN: `tools/li_host_yes.py`, never from this chat), a guest's tag permission (`LQ-guest-...`: yes|no), a
  company Page mention that is not ours (`LQ-org-<id>`: yes|no), a held API send after a lost answer (`LQ-send-...`: posted|resend|drop), a post he publishes by
  hand (`LQ-hand-...`: posted|drop): `smm.cue done --account <a> <id> <word>`. Any other text records nothing.
- **Owner steps only LinkedIn allows** (in To do): publishing the newsletter and every post routed by hand (the exact file
  is named), pasting hand replies, person tags and Collaborative Post invites (only with the guest's yes), the daily list of
  posts the host should comment on (he writes and posts the comments himself; never automated), profile and Page edits
  (headline, About, Featured with the episode link, tagline), Live and Events, connection requests and DMs, the analytics
  export and the comments on his own posts as CSV into the hand-in folder (`tools/li_handin.py --account <a> add <file>`;
  `template` shows the headers). Comments under posts that are not ours are never drafted or sent: they are listed for the
  host to answer himself (`community/LI_comment_yourself.csv`).
- **Emergency:** `python3 -m smm.runner pause --platform linkedin --account <a> --why "<his words>"`; for posts already in
  Postiz ask him to run `python3 06_LinkedIn/tools/postiz_publish.py --account <a> cancel`.

Agents never install anything, never open linkedin.com and never get publish, send, token or API tools: they read the
Python tools' output files. This repository is public: never write tokens, account data, comments or media into tracked files.
