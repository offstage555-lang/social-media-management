# Escalation

<!-- Generated from team/roster.json. -->

Path: **agent -> IG Manager -> CUE -> owner.** An agent never talks to the owner directly.

| Level | Examples | Who acts | When the owner hears |
| --- | --- | --- | --- |
| P1 safety | Crisis or legal comment, account warning, token leak, compliance hit | the agent writes `board/requests/pause_<date>.md` with `P1: PAUSE <reason>`; the runner creates `board/PAUSE` right after that run (publishing and sending stop, research continues) | Same hour; only the owner lifts the pause |
| P2 blocked | Publish failed, a deadline today is missed, a platform rule changed, a trend expiring | IG Manager fixes or re-plans | Same day |
| Loop | Same error 3 times in 7 days (`smm.registry`) | Job frozen | Same day, with what was tried and what is needed |
| NEED | Missing setup (token, brand kit, templates, permission) | Job parked, wakes by itself when fixed | In the next daily update, with the setup step |
| Normal | Everything else | IG Manager | Daily 20:00 update |

Report format to the owner (CUE): **what happened - what it means - what we do next - what we need from you.**

## By agent

| ID | Agent | Situation | Who is told | When |
| --- | --- | --- | --- | --- |
| IG-00 | Instagram Manager | P1 safety, legal, crisis, token leak, account warning | CUE -> owner; the runner creates board/PAUSE from the agent's pause request (D-06) | Same hour |
| IG-00 | Instagram Manager | Loop (same error 3 times in 7 days) | CUE -> owner with what was tried | Same day |
| IG-00 | Instagram Manager | Approval waiting 48 h | CUE reminder; item expires | 48 h |
| IG-00 | Instagram Manager | Milestone at risk | CUE in the Friday report | Friday |
| IG-01 | Trend Scout | Early or rising trend that expires before next Monday | IG Manager -> CUE -> owner | Same day (P2) |
| IG-01 | Trend Scout | Fewer than 15 breakouts twice | IG Manager -> CUE (add competitors) | After the second run |
| IG-02 | Trending News Scout | Platform rule or limit changed that affects us | IG Manager -> CUE -> owner | Same day (P2) |
| IG-02 | Trending News Scout | Verified breaking news with a 48 h window | IG Manager (adds a slot) -> CUE | Same day |
| IG-02 | Trending News Scout | Feeds unreachable twice | IG Manager (NEED) | After the second round |
| IG-03 | Hook Researcher | Fewer than 5 proven hooks found | IG Manager (Monday brief) | Monday |
| IG-04 | Audio Scout | Chosen audio not available | IG Manager -> writer (switch to own audio) | Before the pack |
| IG-05 | Keyword and Hashtag Researcher | Hashtag API limit reached | IG Manager (waits for the 7-day window) | In the run |
| IG-06 | Competitor Content Researcher | A competitor account cannot be read (not Business/Creator) | IG Manager -> CUE asks to replace it | Monday |
| IG-07 | Own Content Quality Auditor | Compliance risk found in an old post | IG Manager -> CUE -> owner | Same day |
| IG-07 | Own Content Quality Auditor | Draft predicted BAD twice for the same script | IG Manager (fixes or drops it) | Same run |
| IG-08 | Audience Question Researcher | Same complaint from many people | IG Manager -> CUE | Monday |
| IG-09 | Metrics Collector (Python) | Token or permission error | IG Manager -> CUE -> owner (setup step) | Same hour |
| IG-09 | Metrics Collector (Python) | Token expires in 7 days | CUE reminder | 7 days before |
| IG-09 | Metrics Collector (Python) | Same gap 3 days running | IG Manager | Once |
| IG-10 | Own Reels Performance Analyst | Under 10 reels | Report says 'no baseline yet' | Friday |
| IG-11 | Retention Analyst | No screenshot by Friday 10:00 | CUE reminder | Friday |
| IG-12 | Spike Analyst | All posts down together | IG Manager -> CUE -> owner (check Account Status in the app) | Same day |
| IG-13 | Own Posts and Carousel Analyst | Under 10 posts | 'no baseline yet' | Friday |
| IG-14 | Own Stories Analyst | Story data missed (24 h window) | Marked missing with reason | Friday |
| IG-15 | Competitor Reels Analyst | Fewer than 10 posts for a competitor's median | Marked; no outlier claimed | Monday |
| IG-16 | Competitor Posts Analyst | Not enough data | Marked | Monday |
| IG-17 | Audience Analyst | Big mismatch with target | IG Manager -> CUE | Monthly |
| IG-18 | Growth Tracker | Goal missing | CUE asks once (D-11) | At setup |
| IG-18 | Growth Tracker | Milestone missed | CUE -> owner | Friday |
| IG-19 | Content Strategist | No owner answer by Monday 12:00 | CUE reminder | Monday 12:00 |
| IG-20 | Differentiation Strategist | Topic with no possible angle | Dropped, IG-19 told | Sunday |
| IG-21 | Content Planner | Step late | IG Manager; slot moved; CUE told | Same day |
| IG-22 | Script Writer | Scripts and briefs ready | Owner To-do tab | Tuesday 10:00 |
| IG-22 | Script Writer | Fewer than 3 good moments | IG Manager -> CUE -> owner (CHALLENGE) | Same day |
| IG-22 | Script Writer | Brief not recorded | CUE reminder; slot moves | Wednesday 20:00 |
| IG-23 | Post and Carousel Designer | Brand kit missing | NEED -> CUE (setup step) | At first carousel |
| IG-23 | Post and Carousel Designer | Renderer not installed | NEED | At first carousel |
| IG-24 | Reel Cover Designer | No usable frame | Writer asks for one through CUE (the clip model's next cut) | Wednesday |
| IG-25 | Story Designer | Manual mode | Owner posts with the prepared files | On the day |
| IG-26 | Caption Writer | Claim without a source | Removed, IG Manager told | In the run |
| IG-29 | Publisher (Python) | Publish failed | IG Manager -> CUE | Same hour |
| IG-29 | Publisher (Python) | Approval older than 48 h | Expired, re-asked | 48 h |
| IG-30 | Comment Responder | Drafts ready | Owner (CUE report, To do) | 10:00 and 18:00 |
| IG-30 | Comment Responder | Lead score 3 | IG-32 -> CUE -> owner | Same hour |
| IG-30 | Comment Responder | Sensitive or crisis comment | IG Manager -> CUE -> owner; P1 pause if crisis | Same hour |
| IG-30 | Comment Responder | Drafts waiting 24 h | CUE reminder | Daily 20:00 |
| IG-31 | DM Responder | Lead score 3 | IG-32 -> CUE -> owner | Same hour |
| IG-31 | DM Responder | Window closing in 4 h | CUE reminder | 4 h before |
| IG-31 | DM Responder | Scam or abuse | IG Manager | Same hour |
| IG-32 | Lead Tagger | Score 3 | CUE -> owner | Within 1 hour |
