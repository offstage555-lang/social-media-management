# Owner: what you give, what you get

<!-- Generated from team/roster.json. -->

## What you give

**Once (at setup):** the Account Brief, 3-10 competitors, Content Sources, the 90-day goal, brand voice and banned words, the brand kit, a yes on the reply/DM templates and FAQ, where leads go, the Meta token and the Postiz API key (in your own terminal, `01_Main_Manager/setup/set_secret.py`), the Drive folders.

**Every week:** the episode video (Drive `INPUT/01_VIDEO`), a recording from each recording brief (by the brief's own date, after the Tuesday 12:00 draft review), the edited reels from your clip model (Drive `INPUT/02_EDITED/instagram`), a yes in chat on the Sunday plan (from 12:30), a yes in chat on the daily posts (one by one or the whole day's pack), on Friday the retention-graph screenshots of the best and worst reel + the Account Status check.

**Daily:** a yes in chat with CUE on the reply and DM drafts (2-5 minutes; after your yes the system sends exactly that text), reading the 20:00 update.

**Token:** the Meta token refreshes itself every week; you act only when a refresh fails (CUE tells you 7 days ahead; a Page/System User token never expires).

| ID | Agent | What | Where | When |
| --- | --- | --- | --- | --- |
| IG-00 | Instagram Manager | Answers to AI Questions | Sheet AI Questions tab or chat to CUE | When asked |
| IG-00 | Instagram Manager | Approvals | Chat with CUE (smm.approve; Telegram bot later) | See APPROVALS.md |
| IG-01 | Trend Scout | 3-10 competitors, content sources | Sheet Competitors / Content Sources tabs | Once, at setup |
| IG-02 | Trending News Scout | Industry sites and newsletters to follow | Sheet Content Sources tab | Once; add any time |
| IG-02 | Trending News Scout | Event dates (conferences, regulation deadlines) | Account Brief | When known |
| IG-03 | Hook Researcher | A hook or reel he liked | Chat to CUE or All Inputs tab | Any time |
| IG-04 | Audio Scout | Confirm in the app that a chosen sound is available | Instagram app, before approving the post | Per post with added music |
| IG-05 | Keyword and Hashtag Researcher | Yes or no on a profile keyword change | Sheet AI Questions tab | Monthly |
| IG-06 | Competitor Content Researcher | Competitor accounts | Sheet Competitors tab | Once; change any time |
| IG-07 | Own Content Quality Auditor | Yes on profile fixes | Sheet AI Questions tab | After each full audit |
| IG-08 | Audience Question Researcher | Questions from calls or DMs (without names) | Chat to CUE or All Inputs tab | Any time |
| IG-09 | Metrics Collector (Python) | Meta token (hidden input, own terminal) | python3 01_Main_Manager/setup/set_secret.py --account <a> | Setup; again only if the weekly refresh fails (CUE says so 7 days before) |
| IG-09 | Metrics Collector (Python) | Weekly Account Status check and retention-graph screenshots of best and worst reel (no API) | Instagram app -> Drive INPUT/03_PHOTO | Friday |
| IG-11 | Retention Analyst | Retention graph screenshots (best and worst reel) | Drive INPUT/03_PHOTO, named retention_<reel code>_drop<seconds>.png when you know the second | Friday |
| IG-12 | Spike Analyst | Outside shares he did | Chat to CUE | When asked |
| IG-18 | Growth Tracker | 90-day goal | Sheet Account Brief (Target for the next 3 months) | Once |
| IG-19 | Content Strategist | Yes or changes to the plan | Chat with CUE (`smm.approve`, D-17) | Sunday by 20:00 |
| IG-19 | Content Strategist | Episode schedule and guests | Account Brief / chat | When known |
| IG-21 | Content Planner | Recording availability | Chat / Account Brief | When it changes |
| IG-22 | Script Writer | Episode video | Drive INPUT/01_VIDEO | When recorded |
| IG-22 | Script Writer | Recording from the brief | Drive INPUT/01_VIDEO | By Wednesday 20:00 |
| IG-23 | Post and Carousel Designer | Brand kit: logo, fonts, colours | Sheet Brand Kit tab + Drive | Once |
| IG-24 | Reel Cover Designer | Pick A or B | Pack approval | With each day's pack |
| IG-25 | Story Designer | Profile mode (tool or manual) | Sheet Strategy tab | Once; change any time |
| IG-26 | Caption Writer | Voice words, banned words | Account Brief | Once |
| IG-29 | Publisher (Python) | Approval of each post | Chat with CUE (smm.approve; Telegram bot later) | Every day (his yes per post or per day's pack) |
| IG-29 | Publisher (Python) | Postiz API key (hidden input) and Instagram connected in Postiz | smm.setup_tools (set_secret.py) | Setup |
| IG-30 | Comment Responder | Templates and FAQ (yes/edit) | AI Questions tab / chat | Setup |
| IG-30 | Comment Responder | Approve, edit or reject each draft | Chat with CUE (smm.approve; Telegram bot later) | Within 24 h |
| IG-31 | DM Responder | DM templates yes | AI Questions tab / chat | Setup |
| IG-31 | DM Responder | Approve DM drafts | Chat with CUE (smm.approve; Telegram bot later) | Before the 24 h window closes |
| IG-32 | Lead Tagger | Lead definition, where leads go | Account Brief | Once |
| IG-32 | Lead Tagger | Approve any message to a lead | Chat with CUE (smm.approve; Telegram bot later) | Each time |

## What you get

| When (account time) | What |
| --- | --- |
| Daily 20:00 | 5-line update |
| Daily 10:00, 18:00 | Comment drafts to approve in chat (DMs 4 times) |
| Monday 14:00 | Research brief (optional read) |
| Tuesday 10:00 | Recording briefs, one per reel that needs footage (record after the 12:00 draft review) |
| Daily 16:30 | The day's posts to approve in chat (one by one or the whole pack) |
| Friday 12:00 | Growth report with milestones |
| Sunday 12:30 | Next week's plan to approve in chat (after the plan review) |
| Any time | P1 alert (same hour), P2 alert (same day) |

| ID | Agent | What you get |
| --- | --- | --- |
| IG-00 | Instagram Manager | A 5-line update every day at 20:00 account time (through CUE), the Monday research brief, the Sunday plan, the daily pack (from 16:30), the Friday report. Everything waiting for your yes is in To do of CUE's report. |
| IG-01 | Trend Scout | Picks in the weekly plan. |
| IG-02 | Trending News Scout | A post idea for big news (Idea Proposals tab). On Monday a note on platform changes in the weekly plan. |
| IG-03 | Hook Researcher | Nothing extra. It shows in the hook of your recording brief. |
| IG-04 | Audio Scout | A note on the audio with every reel in the pack: 'the podcast's own audio' or the Sound Collection name. |
| IG-05 | Keyword and Hashtag Researcher | Once a month a keyword suggestion for the profile's name field and bio (you say yes). |
| IG-06 | Competitor Content Researcher | In the Monday brief: what competitors did this week, and one gap. |
| IG-07 | Own Content Quality Auditor | On a new account an audit summary: the 5 most important fixes (through CUE). Again every 90 days. |
| IG-08 | Audience Question Researcher | The top questions in the Monday brief, each with a post idea. |
| IG-09 | Metrics Collector (Python) | Nothing extra; every report is built from these numbers. The sheet shows 'data gaps' when a number did not come in. |
| IG-10 | Own Reels Performance Analyst | The reels section of the Friday report: the top and bottom reel and one test for next week. |
| IG-11 | Retention Analyst | The retention section of the Friday report, and 1-2 new script rules for the writer. |
| IG-12 | Spike Analyst | A short note when there is a spike (in the daily update). |
| IG-13 | Own Posts and Carousel Analyst | The posts section of the Friday report. |
| IG-14 | Own Stories Analyst | The stories section of the Friday report (only when stories were posted). |
| IG-15 | Competitor Reels Analyst | 2-3 'it worked for them, here is our version' ideas in the Monday brief. |
| IG-16 | Competitor Posts Analyst | One carousel idea in the Monday brief. |
| IG-17 | Audience Analyst | Once a month in the report: is the audience the right one. |
| IG-18 | Growth Tracker | The first part of the Friday report: on track / at risk / missed, and the biggest lever. |
| IG-19 | Content Strategist | **Sunday 12:30 account time** (after the plan review) the weekly plan (through CUE, 1 page): goal, topics for 3 reels + 1 carousel, the experiment, your to-dos. |
| IG-20 | Differentiation Strategist | One line per topic in the plan: 'why we are different'. |
| IG-21 | Content Planner | The calendar (sheet + Drive), and the recording and approval dates in the Owner To-do. |
| IG-22 | Script Writer | Recording brief Tuesday 10:00 (one per reel that needs new footage; record only after the draft review, Tuesday 12:00). |
| IG-23 | Post and Carousel Designer | The carousel slides in the daily pack (PNG, from the render job), with the post's line 'Media: designs/<folder>/slide_01.png, ...'. |
| IG-24 | Reel Cover Designer | 2 covers per reel in the pack; you pick one. |
| IG-25 | Story Designer | Frames for the planned stories; highlight covers once. |
| IG-26 | Caption Writer | Every post's caption in the pack, exactly as it will be posted. |
| IG-27 | SEO Optimizer | The SEO line in the pack. |
| IG-28 | Timing Analyst | Times in the calendar; a monthly change in the report. |
| IG-29 | Publisher (Python) | After your yes the post is scheduled in Postiz and Postiz posts it at the slot; live or failed shows in CUE's report. |
| IG-30 | Comment Responder | Drafts at 10:00 and 18:00. |
| IG-31 | DM Responder | DM drafts in CUE's report 4 times a day (for your yes). Lead and scam alerts. |
| IG-32 | Lead Tagger | A score-3 lead: an alert at once (CUE). The rest: a count in the daily update. |
