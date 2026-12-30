# LinkedIn team changelog

## 0.1.2 (30 Dec 2026, independent check round 2, part C)
- The host PIN verifier moved to the local secrets store (`accounts/<a>/.env`, `LI_HOST_PIN_VERIFIER`, salted scrypt
  N=2^15), out of the cloud state repo; 8+ characters; 5 wrong tries lock it for an hour. Sets, changes, resets and wrong
  tries are logged in `board/li_host_pin_events.csv`; a reset shows in CUE's report and at the host's next answer.
- The duplicate hashtag check is gone; `cue.capacity` no longer activates a profile; the host's answer matches the full
  sha256, not an 8-character prefix.
- Part A LOW: a locked PIN and a missing PIN show in CUE's To do ("the host sets their own PIN; if the owner sets it,
  the owner holds the host's yes"); `set-pin` is interactive only; the first set is logged like a reset.

## 0.1.1 (30 Dec 2026, independent check round 1)
- Part C: an expired host yes is asked again and every gated post shows in To do; comment scopes (`_feed` names) checked at
  startup and setup; host-name tags never capped; real job run times documented.
- Part A: replies by API only under OUR posts (`community.our_posts`: our send logs, Postiz release URLs, the Page collector,
  the owner's stats hand-in; the sender checks again at send); hand-in comments under other people's posts go to
  `community/LI_comment_yourself.csv` (never drafted or sent). Every company Page mention that is not ours needs its own
  recorded yes (`LQ-org-<id>`), read from the text, not the `Guest:` line. The hand-in folder is protected (agent files
  removed; the owner's `li_handin.py add`). The host's own yes only through `tools/li_host_yes.py` with his PIN; CUE's chat
  cannot answer `LQ-host`. Engine: a protected folder that does not exist yet is still watched.
- Part B (D-38): the newsletter is a protected job on its draft days (`platform.json` protected_jobs) and packaging is
  held as the pack's input, so neither is starved on a full day; CUE tells the owner when the day's timed work does not fit.
  The newsletter draft lost `skip_if_unchanged` (it has no input file, so every edition after the first was skipped);
  NEWSLETTER_WEEK now runs it once per edition.

## 0.1.0 (30 Dec 2026, D-37)
- Built with the owner's yes from the plan (LinkedIn team build plan): 7 agents, 32 skills LI-00..LI-31 (generated from
  `team/src/roster_src.py` + `roster_rest.py` by `tools/build_team_docs.py`), 34 jobs, rules LC-01..LC-14, LP-01..LP-16,
  LF-01..LF-16, decisions LD-01..LD-08.
- Hooks: `li.post_check` (Author HOST|PAGE, kinds text/document/image/multi_image/video/poll/newsletter, length bands, line 1,
  the first 140 characters, a first-hand specific, the host's own line, AI-phrase ban, emojis, Unicode bold, 0-2 topic tags +
  name tags, mentions syntax, no link in HOST posts, poll limits, host-name rule; route, send_gate, cadence slots),
  `li.postiz_settings` (channel per author, carousel_name, first comment, extras off), `li.media_spec` (MP4 3 s-30 min
  500 MB, 4:5, images 36 MP, PDF 100 MB 300 pages), `li.community` (Page comments by API, HOST comments by hand-in, replies
  as the post's author), `li.api` (versioned REST client), `li.cadence`, `li.sender` (REST fallback, fail closed),
  `li.hand` (by-hand posts), `li.permissions` (the host's yes, guest tags).
- Tools: `li_publish_api.py`, `li_hand.py`, `li_token.py`, `li_collect.py`, `li_handin.py`, `analytics.py` and the checkers.
- Engine (generic, D-37): post_check hooks `route` / `send_gate` / `group_times` / `extra_media_types`, Postiz channel per
  post (`channel_key`) and a thread item (`thread`), several Postiz providers per team, `designs/<f>/carousel.pdf`.
