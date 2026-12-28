# Roadmap

The only goal of phase 1 is the first real post that the system made and the owner approved.

| Phase | What ships | Done when |
| --- | --- | --- |
| 0. Setup (done) | Structure, constitution, playbook, roles | Repo is clean and documented |
| 1. First post (weeks 1-2) | Checker, Publisher (Postiz, D-20), Writer, Clip Finder, transcript script | One episode becomes a pack; owner approves; posts go out from Postiz at their slots |
| 2. Numbers (weeks 3-4) | Collector (Graph API), Analyst, weekly report | Friday report from real numbers |
| 3. Research and plan (weeks 5-6) | Researcher, CUE weekly plan, Input Master sheet | Monday research and Sunday plan run on their own |
| 4. Hourly run | Hourly on the owner's PC (MacBook first, D-15, D-24; Windows/Linux too); no 24-hour server; cloud task optional | Runs every hour while the PC is on; catches up when it wakes (missed posts to the next free slots in the 10:00-23:00 account time window, missed weekly jobs once) |
| 5. Learn (after 20-30 posts) | Scorecard from own data, Trial Reels tests, re-make of winners | Rules update from the account's own numbers |

## Open decisions

- Postiz self-hosted (D-20): no plan limits; only Postiz's hourly API_LIMIT (we set 300) and each platform's own publishing limits.
- Comment-to-DM: ManyChat (follow-gate, paid) or Meta Business Suite (free).
- Who cuts the clips: the editor (system gives timestamps) or a script (ffmpeg, with captions).
- License for this public repository.
