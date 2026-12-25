# Approvals

<!-- Generated from team/roster.json. -->

## What needs the owner's yes

| Item | How often | Where | If no answer |
| --- | --- | --- | --- |
| Weekly plan and calendar | Every Sunday (a yes is a 7-day pass for work inside the plan) | Chat with CUE (`smm.approve`) | Scripts wait; reminder in CUE's report from Monday 12:00; research continues |
| Each final post (script, caption, media, cover, SEO as one version) | Each post | Chat with CUE (`smm.approve`) | Expires after 48 h unanswered (relist); a yes is valid 48 h; nothing posts |
| Each comment reply, DM reply, message to a lead | Each time | Chat with CUE (`smm.approve`); the system then sends that exact text through the Meta API (D-18) | Expires after 48 h, or when Meta's window closes (DM 24 h, private reply 7 days) |
| Profile changes (name field, bio, highlights) | Each time | AI Questions tab | Nothing changes |
| New agent, workflow change over 20%, constitution change | Each time | CUE | Nothing changes |

Never asked, because never done: spending money, boosting posts, following or unfollowing, deleting posts, hiding comments (not built: the owner hides spam in the app).

At volume (D-23): `python3 -m smm.approve --account <a> list --pack <YYYY-MM-DD>` shows a day's ready posts with one pack id; the owner's one yes for exactly that list is recorded with `yes --pack <id>` as one ledger row per post (each with its own sha256; refused if anything changed since the list; `--skip <id>` leaves posts for their own answer).

Any change after approval (even one word, or a new cut of the video) needs a new approval: the publisher checks the exact file version and its media (sha256). All answers go to one ledger, `accounts/<a>/instagram/board/approvals.csv`, written only by `python3 -m smm.approve` (CUE, after the owner's words in chat; a Telegram bot later) — D-17.

After the yes the owner does nothing more (D-14): every scheduled post goes through Postiz via `tools/postiz_publish.py` (D-20), which only takes a version that `smm.publisher` finds approved, unchanged and unsent. Agents never get Postiz (API, MCP or CLI); nobody posts from the Postiz app or MCP for us.

## By agent

| ID | Agent | Item | Approval |
| --- | --- | --- | --- |
| IG-00 | Instagram Manager | Weekly plan and calendar | Owner yes on Sunday (7-day pass) |
| IG-00 | Instagram Manager | Every final post, reply, DM, lead contact | Owner yes each time |
| IG-00 | Instagram Manager | New agent, workflow change over 20%, constitution | Owner yes through CUE |
| IG-00 | Instagram Manager | Prompt, checker or job change after a lesson | Proposal only (board/upskill/); a person applies it in a PR after the owner's yes through CUE |
| IG-01 | Trend Scout | Trend report | None (research is automatic) |
| IG-02 | Trending News Scout | News scan, brief, platform note | None |
| IG-02 | Trending News Scout | A reactive post from the news | Owner yes like any post |
| IG-03 | Hook Researcher | Hook bank | None |
| IG-04 | Audio Scout | Audio watch | None |
| IG-05 | Keyword and Hashtag Researcher | Keyword bank | None |
| IG-05 | Keyword and Hashtag Researcher | Profile name field or bio change | Owner yes |
| IG-06 | Competitor Content Researcher | Competitor log | None |
| IG-07 | Own Content Quality Auditor | Audit | None |
| IG-07 | Own Content Quality Auditor | Profile change | Owner yes |
| IG-08 | Audience Question Researcher | Question file | None |
| IG-09 | Metrics Collector (Python) | Collection | None (read-only) |
| IG-10 | Own Reels Performance Analyst | Report | None |
| IG-11 | Retention Analyst | Report | None |
| IG-12 | Spike Analyst | Note | None |
| IG-13 | Own Posts and Carousel Analyst | Report | None |
| IG-14 | Own Stories Analyst | Report | None |
| IG-15 | Competitor Reels Analyst | Report | None |
| IG-16 | Competitor Posts Analyst | Report | None |
| IG-17 | Audience Analyst | Report | None |
| IG-18 | Growth Tracker | Report | None |
| IG-18 | Growth Tracker | Changing the goal | Owner |
| IG-19 | Content Strategist | Weekly plan | Owner yes in chat every Sunday (smm.approve; 7-day pass; scripts wait for it) |
| IG-19 | Content Strategist | Monthly pillars | Owner yes |
| IG-19 | Content Strategist | Changing the posting volume | Owner yes |
| IG-20 | Differentiation Strategist | Angles | With the plan |
| IG-21 | Content Planner | Calendar | With the Sunday plan |
| IG-22 | Script Writer | Script | Part of the final post approval |
| IG-22 | Script Writer | Recording brief | None (owner to-do) |
| IG-22 | Script Writer | Guest clip and Collab tag | Guest's yes via CUE (D-10) |
| IG-23 | Post and Carousel Designer | Design | With the final post |
| IG-24 | Reel Cover Designer | Cover | With the final post |
| IG-25 | Story Designer | Story | Owner yes like a post |
| IG-26 | Caption Writer | Caption | With the final post |
| IG-27 | SEO Optimizer | SEO block | With the final post |
| IG-28 | Timing Analyst | Times | None |
| IG-29 | Publisher (Python) | Each post | Owner yes for the exact file version; then the system schedules and posts (D-14) |
| IG-30 | Comment Responder | Every reply | Owner yes each time (optional auto per category via Strategy tab) |
| IG-30 | Comment Responder | Hide spam | Owner yes |
| IG-31 | DM Responder | Every DM reply | Owner yes in chat for that exact text (smm.approve); then the system sends it through the Meta API (D-18) |
| IG-32 | Lead Tagger | Message to a lead | Owner yes in chat for that exact text; sent through the Meta API like any reply (D-18) |
