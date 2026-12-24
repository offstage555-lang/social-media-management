# Schedule (IST)

<!-- Generated from team/roster.json. -->

## Week at a glance

| Day | What happens | Owner |
| --- | --- | --- |
| Daily | Every hour: comments and DMs collected, approved posts queued, approved replies sent, new design briefs rendered, new screenshots copied; every 6 h frames of new reels; 07:00 hashtag search; 07:30/11:30/15:30/19:30 news feeds; 06:00/12:00/18:00/23:00 numbers; 08:00/12:00/16:00 news; 09:00 spike check (if a spike); 10:00 and 18:00 comment drafts; DMs 10/14/18/22; 13:00 72-hour reel check (if any); 20:00 news brief and daily update | Approve replies in chat (2 min), read update |
| Monday | 06:00 competitors pulled; 07:00 YouTube search (if set up); 09:00 weekly research (trends, hooks, audio, keywords, competitors, questions); 10:00 post audit (if we posted); 11:00 platform check; 12:00 competitor outliers; 14:00 research brief; 15:00 upskill proposals | Read brief (optional) |
| Tuesday | 10:00 scripts and recording brief (after the plan yes; again whenever new clips land); Clip Finder on every new transcript | Record from the brief |
| Wednesday | 10:00 draft review (auditor); 14:00 captions and SEO as one post pack file per post; 16:00 design and cover briefs; 20:00 recording deadline | Upload recordings; editor drops edited reels in INPUT/02_EDITED |
| Thursday | 09:00 trend and audio refresh; 10:00 pack review (IG Manager); from 12:00 the pack is in CUE's report | Approve each post in chat |
| Friday | 10:00 reels, retention, posts, stories; 12:00 growth report | Retention screenshots, Account Status check, read report |
| Saturday | Collection and community only | Approve replies |
| Sunday | 10:00 weekly plan with angles and calendar (IG Manager); 12:00 plan review (auditor); then the plan is in CUE's report | Approve the plan in chat (7-day pass) |
| Monthly | First Monday 10:30 keyword refresh, 12:30 audience and timing (from 100 followers); last Sunday 14:00 pillars; last day 12:00 month-end growth; every 90 days: full audit, then a new workflow | Approve profile changes and pillars |

Posts made in a week publish from Friday to the next Thursday, at their slots: every scheduled post goes through Postiz via `tools/postiz_publish.py` (slot = the post's `Publish at:` line, else `accounts/<a>/postiz.json` slots, else Postiz's own time table; `team/APPROVALS.md`, D-14, D-20). Volume: about 400-500 short videos a month per platform plus 6-7 main videos; the hourly `publish-due` job schedules at most `max_per_tick` (default 10) posts per tick, so Postiz's hourly create-post limit (`API_LIMIT`, our stack sets 300) is never hit, and finished clips come from the owner's own model through Drive `INPUT/02_EDITED/<platform>` (D-21).

## Every run, by agent

| ID | Agent | Runs in | Run | Trigger | Time (IST) | Max |
| --- | --- | --- | --- | --- | --- | --- |
| IG-00 | Instagram Manager | ig-manager | Router tick | launchd on the owner's MacBook (D-15) | Every hour (:00) | 24 a day |
| IG-00 | Instagram Manager | ig-manager | Daily update | Schedule | 20:00 | 1 a day |
| IG-00 | Instagram Manager | ig-manager | Research brief (GD-01) | After Monday research | Monday 14:00 | 1 a week |
| IG-00 | Instagram Manager | ig-manager | Upskill (proposals only) | Schedule | Monday 15:00 | 1 a week |
| IG-00 | Instagram Manager | ig-manager | Workflow, milestones, roadmap | After the first audit, again after each 90-day audit (job workflow-build) | on event | - |
| IG-00 | Instagram Manager | ig-manager | Pack review (GD-03) | After captions (job pack) | Thursday 10:00 | 1 a week, again after a rewrite |
| IG-00 | Instagram Manager | ig-manager | Weekly plan (runs ig-19, ig-20, ig-21) | Schedule (job weekly-plan) | Sunday 10:00 | 1 a week |
| IG-01 | Trend Scout | researcher | Full scan | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-01 | Trend Scout | researcher | Refresh | Only if an early or rising trend exists (job trend-refresh) | Thursday 09:00 | 1 a week |
| IG-02 | Trending News Scout | researcher | News round | Schedule, new items only (job news-round) | 08:00, 12:00, 16:00 | 3 a day |
| IG-02 | Trending News Scout | researcher | Daily brief | Schedule (job news-brief) | 20:00 | 1 a day |
| IG-02 | Trending News Scout | researcher | Platform check | Schedule (job platform-check, writes board/platform_watch.md) | Monday 11:00 | 1 a week |
| IG-03 | Hook Researcher | researcher (bank); clip-finder and writer read it | Hook bank update | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-03 | Hook Researcher | researcher (bank); clip-finder and writer read it | On request | New series planned (manual: the IG Manager asks CUE) | any | 1 extra a week |
| IG-04 | Audio Scout | researcher | Audio watch | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-04 | Audio Scout | researcher | Recheck | Only if a planned reel uses added music (job trend-refresh) | Thursday 09:00 | 1 a week |
| IG-05 | Keyword and Hashtag Researcher | researcher; writer reads it | Weekly update | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-05 | Keyword and Hashtag Researcher | researcher; writer reads it | Full refresh | First Monday of the month (job keyword-monthly) | Monday 10:30 | 1 a month |
| IG-06 | Competitor Content Researcher | researcher | Competitor log | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-07 | Own Content Quality Auditor | auditor | Weekly post audit | Only if we posted last week (job weekly-audit) | Monday 10:00 | 1 a week |
| IG-07 | Own Content Quality Auditor | auditor | Full account audit | New account (job first-audit), then every 90 days (job audit-90) | on event | 1 per 90 days |
| IG-07 | Own Content Quality Auditor | auditor | Draft review | Writer's script is ready (job draft-review, after scripts; again after a rewrite) | Wednesday 10:00 | Every script, before the IG Manager's check |
| IG-07 | Own Content Quality Auditor | auditor | Plan review | After the IG Manager's weekly plan (job plan-review; ig-19/20/21 verdicts, RR-146) | Sunday 12:00 | 1 a week |
| IG-08 | Audience Question Researcher | researcher (with community input) | Question scan | Schedule | Monday 09:00 (job research-weekly) | 1 a week |
| IG-09 | Metrics Collector (Python) | collector (Python, no AI) | Facts and snapshots | Schedule (job collect-facts) | 06:00, 12:00, 18:00, 23:00 | 4 a day |
| IG-09 | Metrics Collector (Python) | collector (Python, no AI) | Post snapshots | Each post at 1 h, 24 h, 72 h, 7 d, 28 d, read in the next collect | as due | as due |
| IG-09 | Metrics Collector (Python) | collector (Python, no AI) | Account daily | First collect of the day | Daily 06:00 | 1 a day |
| IG-09 | Metrics Collector (Python) | collector (Python, no AI) | Competitors | Monday's first collect, before research | Monday 06:00 | 1 a week |
| IG-09 | Metrics Collector (Python) | collector (Python, no AI) | Comments and DMs | Hourly (job community-collect, tools/community_collect.py) | Every hour | 24 a day |
| IG-10 | Own Reels Performance Analyst | analyst | Quick check | Reels that reached 72 h (job reel-check) | 13:00 | 1 a day, only if a reel reached 72 h |
| IG-10 | Own Reels Performance Analyst | analyst | Weekly section | Schedule, only if new 7-day data | Friday 10:00 | 1 a week |
| IG-11 | Retention Analyst | analyst | Per reel | 72 h snapshot (job reel-check) | 13:00 | 1 a day, only if a reel reached 72 h |
| IG-11 | Retention Analyst | analyst | Weekly section | Schedule | Friday 10:00 | 1 a week |
| IG-12 | Spike Analyst | analyst | Spike check | Daily, Python flags first (job spike-check) | 09:00 | 1 a day; AI only if a spike exists |
| IG-13 | Own Posts and Carousel Analyst | analyst | Weekly section | Only if a carousel or image post has 7-day data | Friday 10:00 | 1 a week |
| IG-14 | Own Stories Analyst | analyst | Weekly section | Only if stories were posted | Friday 10:00 | 1 a week |
| IG-15 | Competitor Reels Analyst | analyst | Outlier analysis | After Monday research (job competitor-analysis) | Monday 12:00 | 1 a week |
| IG-16 | Competitor Posts Analyst | analyst | Outlier analysis | After Monday research (job competitor-analysis) | Monday 12:00 | 1 a week |
| IG-17 | Audience Analyst | analyst | Monthly audience | First Monday of the month, from 100 followers (job monthly-audience) | Monday 12:30 | 1 a month |
| IG-18 | Growth Tracker | analyst; ig-manager reads it | Weekly growth | Schedule (job growth-report) | Friday 12:00 | 1 a week |
| IG-18 | Growth Tracker | analyst; ig-manager reads it | Month end | Last day of the month (job growth-month) | 12:00 | 1 a month |
| IG-19 | Content Strategist | ig-manager | Weekly plan | Schedule (job weekly-plan; the auditor reviews it at 12:00, then the owner approves in chat) | Sunday 10:00 | 1 a week |
| IG-19 | Content Strategist | ig-manager | Monthly pillars | Last Sunday of the month (job pillars-monthly) | Sunday 14:00 | 1 a month |
| IG-19 | Content Strategist | ig-manager | First strategy | After the first audit (first run of weekly-plan) | on event | once |
| IG-20 | Differentiation Strategist | ig-manager | Angle check | Inside the weekly-plan job | Sunday 10:00 | 1 a week |
| IG-20 | Differentiation Strategist | ig-manager | New series check | Owner or IG-19 plans a series (manual: the IG Manager runs it inside the next plan) | on event | - |
| IG-21 | Content Planner | ig-manager (slot ledger in Python) | Calendar | Inside the weekly-plan job; final once the plan is approved | Sunday 10:00 | 1 a week |
| IG-21 | Content Planner | ig-manager (slot ledger in Python) | Re-plan | A step misses its deadline (manual: next weekly-plan, or the IG Manager on CUE's ask) | on event | as needed |
| IG-22 | Script Writer | writer | Clip scripts | Plan approved (job scripts); again when new clips land (event) | Tuesday 10:00 | 3 reels a week |
| IG-22 | Script Writer | writer | Carousel text | Carousel slot | Tuesday 10:00 | 1 a week |
| IG-22 | Script Writer | writer | Recording brief | Slot needs new footage | Tuesday 10:00 | 1 per video |
| IG-23 | Post and Carousel Designer | designer (until it exists: writer writes a design brief, owner or Canva makes it) | Carousel design brief | Slide text reviewed (job designs) | Wednesday 16:00 | 1-2 a week |
| IG-24 | Reel Cover Designer | designer (or writer brief) | Cover brief | Script reviewed (job designs) | Wednesday 16:00 | per reel |
| IG-25 | Story Designer | designer (or writer brief) | Story brief | Plan has stories (job designs, for the whole week) | Wednesday 16:00 | as planned |
| IG-25 | Story Designer | designer (or writer brief) | Highlight covers | New highlight (manual: inside the next designs job) | on event | - |
| IG-26 | Caption Writer | writer | Caption (post pack) | Draft review passed (job captions; one rewrite after a pack REJECT) | Wednesday 14:00 | per post |
| IG-27 | SEO Optimizer | writer | SEO (post pack) | Inside the captions job | Wednesday 14:00 | per post |
| IG-28 | Timing Analyst | analyst | Timing review | First Monday of the month, from 100 followers (job monthly-audience) | Monday 12:30 | 1 a month |
| IG-29 | Publisher (Python) | publisher (Python); ig-manager starts it | Publish | Owner approval recorded (job publish-due, hourly) | Every hour | per post |
| IG-30 | Comment Responder | community | Daily round | New comments exist (job comments) | 10:00 and 18:00 | 2 a day |
| IG-30 | Comment Responder | community | Crisis check | Collector sees crisis words (job crisis-check, P1) | Every hour | as needed |
| IG-30 | Comment Responder | community | New post round | Covered by the next 10:00/18:00 round (comments are collected hourly) | as due | 1 per post |
| IG-31 | DM Responder | community | DM round | New DMs exist (job dms) | 10:00, 14:00, 18:00, 22:00 | 4 a day |
| IG-32 | Lead Tagger | community | Lead pass | Inside the comments and dms jobs | 10:00 and 18:00 | as needed |

Times come from `team/jobs.json` (the runner's schedule; a test keeps this table equal to it). A run whose inputs did not change is skipped (0 tokens). The runner starts at most 3 AI runs a tick (one per agent) and 40 a day; Python jobs are not counted.
