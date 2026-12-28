# Owner: what you give, what you get

<!-- Generated from team/roster.json. -->

## Aapko kya dena hai

**Ek baar (setup par):** Account Brief, 3-10 competitors, Content Sources, 90 din ka goal, brand voice aur mana shabd, brand kit, reply/DM templates aur FAQ par haan, leads kahan bhejni hain, Meta token aur Postiz API key (apne terminal mein, `01_Main_Manager/setup/set_secret.py`), Drive folders.

**Har hafte:** episode video (Drive `INPUT/01_VIDEO`), har recording brief se recording (brief ki apni date tak, Tuesday 12:00 ke draft review ke baad), aapke clip model ke edited reels (Drive `INPUT/02_EDITED/instagram`), Sunday plan par chat mein haan (12:30 se), roz ke posts par chat mein haan (ek-ek ya poore din ka pack), Friday best/worst reel ke retention graph ke screenshot + Account Status check.

**Roz:** chat mein CUE ko reply aur DM drafts par haan (2-5 minute; haan ke baad system wahi text bhejta hai), 20:00 ka update padhna.

**Token:** Meta token har hafte apne aap refresh hota hai; aapka kadam sirf tab jab refresh fail ho (CUE 7 din pehle bataega; Page/System User token kabhi expire nahi hota).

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

## Aapko kya milega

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
| IG-00 | Instagram Manager | Roz 20:00 account time ka 5-line update (CUE ke through), Monday research brief, Sunday plan, roz ka pack (16:30 se), Friday report. Jo bhi aapki haan ka wait kar raha hai, CUE ki report ke 'Karna hai' mein. |
| IG-01 | Trend Scout | Weekly plan mein picks. |
| IG-02 | Trending News Scout | Badi khabar par ek post idea (Idea Proposals tab). Monday ko platform badlav ka note weekly plan mein. |
| IG-03 | Hook Researcher | Kuch alag se nahi. Iska asar aapke recording brief ke hook mein dikhta hai. |
| IG-04 | Audio Scout | Pack mein har reel ke saath audio ka note: 'podcast ki apni audio' ya Sound Collection ka naam. |
| IG-05 | Keyword and Hashtag Researcher | Mahine mein ek baar profile ke 'name' field aur bio ke liye keyword suggestion (aap haan bologe). |
| IG-06 | Competitor Content Researcher | Monday brief mein 'is hafte competitors ne kya kiya' aur ek gap. |
| IG-07 | Own Content Quality Auditor | Naye account par audit summary: 5 sabse zaroori sudhaar (CUE ke through). Har 90 din dobara. |
| IG-08 | Audience Question Researcher | Monday brief mein top sawaal, har ek ke saath ek post idea. |
| IG-09 | Metrics Collector (Python) | Kuch alag se nahi; saare reports inhi numbers se bante hain. Sheet par 'data gaps' dikhte hain agar koi number nahi aaya. |
| IG-10 | Own Reels Performance Analyst | Friday report mein 'reels' section: top/bottom reel aur agle hafte ka ek test. |
| IG-11 | Retention Analyst | Friday report mein 'retention' section aur writer ke liye 1-2 naye script rules. |
| IG-12 | Spike Analyst | Spike hone par ek chhota note (daily update mein). |
| IG-13 | Own Posts and Carousel Analyst | Friday report mein 'posts' section. |
| IG-14 | Own Stories Analyst | Friday report mein 'stories' section (sirf jab stories daali hon). |
| IG-15 | Competitor Reels Analyst | Monday brief mein 2-3 'unka chala, hum aise banayenge' ideas. |
| IG-16 | Competitor Posts Analyst | Monday brief mein ek carousel idea. |
| IG-17 | Audience Analyst | Mahine mein ek baar: audience sahi hai ya galat, report mein. |
| IG-18 | Growth Tracker | Friday report ka pehla hissa: on track / at risk / missed, aur sabse bada lever. |
| IG-19 | Content Strategist | **Sunday 12:30 account time** (after the plan review) weekly plan (CUE ke through, 1 page): goal, 3 reels + 1 carousel ke topics, experiment, aapke to-dos. |
| IG-20 | Differentiation Strategist | Plan mein har topic ke saath ek line: 'hum alag kyun'. |
| IG-21 | Content Planner | Calendar (sheet + Drive), aur Owner To-do mein recording aur approval ki dates. |
| IG-22 | Script Writer | Recording brief Tuesday 10:00 (one per reel that needs new footage; record only after the draft review, Tuesday 12:00). |
| IG-23 | Post and Carousel Designer | Roz ke pack mein carousel ki slides (PNG, render job se), post ke 'Media: designs/<folder>/slide_01.png, ...' line ke saath. |
| IG-24 | Reel Cover Designer | Pack mein har reel ke 2 cover, aap ek chuno. |
| IG-25 | Story Designer | Planned stories ke frames; highlights ke covers ek baar. |
| IG-26 | Caption Writer | Pack mein har post ka caption, bilkul waisa jaisa post hoga. |
| IG-27 | SEO Optimizer | Pack mein SEO line. |
| IG-28 | Timing Analyst | Calendar mein times; mahine mein ek baar badlav ho to report mein. |
| IG-29 | Publisher (Python) | Approve karne ke baad post Postiz mein schedule hota hai aur Postiz slot par post karta hai; live hua ya fail, CUE ki report mein dikhta hai. |
| IG-30 | Comment Responder | Drafts 10:00 aur 18:00. |
| IG-31 | DM Responder | Din mein 4 baar CUE ki report mein DM drafts (aapki haan ke liye). Lead/scam ki alert. |
| IG-32 | Lead Tagger | Score 3 lead: turant alert (CUE). Baaki: daily update mein ginti. |
