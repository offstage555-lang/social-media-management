# R3 Agent A: reel/short teardowns (topic 1) and "why your reel failed" reviews (topic 2)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Researcher: agent A (topics 1 and 2). Date: 23 December 2026. Browser: the shared cloud browser (one window; `browser_tabs` was switched off, so I could not open 2 tabs). The player was muted on the first video and stayed muted. On every video the YouTube player showed "Video unavailable" in the cloud browser, so nothing played. Only the transcript panel worked. Shell fetches of YouTube were blocked by the permission system.

**Target missed:** I read 10 videos (target 100) plus 3 written sources. In this browser, one video costs about 25-40k characters of page snapshot (navigate, expand the description, open the transcript), so 100 transcripts would not fit in one agent's working budget. The rest of the target needs more agents or a cheaper transcript route. Visual-only teardowns (before/after edits) could not be judged, because the player did not run.

Raw notes: `/home/claude/research/round3/_A_notes.md`. IDs appended to `read_ids_round3.txt`.

---

## TOPIC 1: Teardowns (good vs bad, second by second)

### 1. Videos read (topic 1)

| # | title | channel | date | URL | full/partial | 1-line takeaway |
|---|---|---|---|---|---|---|
| 1 | How to get retention SO HIGH your shorts always go viral | Logan Smith | 2024-07-23 | https://www.youtube.com/watch?v=IPW-MF8Kp0I | full (last tip rejected: fake-account self-comments) | Hook names a payoff, tension carries the middle, payoff must meet the promise; music changes mark segments. |
| 2 | 5 Reel Retention Curve Shapes and What They Mean (2x2 Fix Guide) | Risendo | 2026-12-18 | https://www.youtube.com/watch?v=a5q4MeCxRUA | full | 5 curve shapes x skip rate = 4 diagnoses, each with its own fix (hook vs body vs topic vs audience). |
| 3 | The Secret to Telling a Great Story in Less Than 60 Seconds | Jenny Hoyos / TED | 2025-01-30 | https://www.youtube.com/watch?v=ZmNpeXTj2c4 | full | Teardown of her 45M-view burger short: question hook, named checkpoints, B-plot conflict, uncertain ending, fast answer. |
| 4 | give me 15 minutes, I'll make your hooks 89% better | heyDominik | 2026-10-04 | https://www.youtube.com/watch?v=3e9y95qsKlg | partial (0:00-9:02 of 15:16) | 4 hook layers must match; "who it's for" in 0.5 s; teardown of a 26M-view creatine reel. |
| 5 | Breaking Down a High-Retention Short | Jo Edits | 2026-03-12 | https://www.youtube.com/watch?v=xK6rkJ__oCk | full (clip audio only; edit itself not visible) | A podcast clip re-cut to open on the guest's directive line. Weak evidence. |
| 6 | Why 90% of Podcast Clips Flop (3-Second Formula) | Clip the Recording | 2026-12-06 | https://www.youtube.com/watch?v=QftgEJcRUMc | full (affiliate #ad) | Clips that start mid-thought die. Cut to the first clean word of the hook and end on the payoff sentence. |
| 7 | The Terrible Truth About Retention Editing | Cutting Concepts | 2023-03-30 | https://www.youtube.com/watch?v=nlWcTZwKsas | full | Counterpoint: viewers who are still watching are not always enjoying it. Fake stakes resolved in one cut feel hollow. |
| 8 | The Editing Mistake That Kills Retention | Editor Josh | 2026-01-12 | https://www.youtube.com/watch?v=y3hZOLpGIfE | near-full (to 9:30 of 9:56) | Will & E teardown: contrast (music to silence) beats constant tension; a B-plot gives a second reason to stay. |

Written sources (topic 1): W1 YouTube Help, "Measure key moments for audience retention" (https://support.google.com/youtube/answer/9314415, Official). W3 vidIQ blog, "How Jenny Hoyos gets 10M views per Short" (https://vidiq.com/blog/post/how-jenny-hoyos-gets-10m-views-per-youtube-short).

### 2. GOOD vs BAD examples (topic 1)

| example | verdict | what happens second by second | why it holds / loses | the fix | source + timestamp |
|---|---|---|---|---|---|
| Jenny Hoyos, "is fast food really fast?" (cooks a burger in the drive-through line, 45M+ views) | GOOD | 0:00 the question, shown in action (ordering, cooking in the car). Next she names the steps left (tomato, lettuce, cheese). Mid: her mum as B-plot ("all this for one subscriber?", smoke, "you'll burn the car"). End: one car away, burger not done, then "we cooked faster", then a joke (it was raw). | The question loop only closes at the end. Named steps work as a progress bar. Conflict raises the stakes. Uncertainty comes right before the reveal. The answer is quick. | Open with the question already in action. Announce checkpoints. Add a second conflict. Make the outcome feel uncertain, then pay it off fast. | ZmNpeXTj2c4 0:41-3:27 |
| Jenny Hoyos "$1 chicken sandwich" vs Chick-fil-A | GOOD | 0:00-0:03: her sandwich shown next to the Chick-fil-A sign, text "$1 chicken sandwich". | The premise is clear on mute in under 3 s (price + famous brand). | Put the comparison and the number on screen at frame 1. | vidIQ blog (W3) |
| Creatine reel, "#1 creatine" (26M views, 780K likes) | GOOD | 0:00 person centred in a kitchen, pouring white powder into 4 small glasses. Text "#1 creatine" from frame 1. Voice: daily creatine gives more muscle and faster recovery. Caption opens "these four are the non-negotiables". | All 4 layers (visual, text, voice, caption) say fitness + supplements within 1 s. "#1" and "four" promise a list. | Make the 4 layers agree. Put a count in the hook. | 3e9y95qsKlg 1:25-4:31 |
| Ryan Trahan, Starbucks A vs Starbucks B drink rivalry (~100M views) | GOOD | The hook sets up the plot ("start some beef" between two Starbucks). Each scene builds toward which drink wins. The winner is shown. | Tension: the viewer needs the verdict. The promise is kept. | Keep one open question from 0:01 to the last beat. | IPW-MF8Kp0I 4:05-5:11 |
| Same rivalry, hypothetical "it's a tie" ending | BAD | Full build-up, then an anticlimax. | A broken payoff burns trust, so viewers don't come back or rewatch. | Always resolve clearly. | IPW-MF8Kp0I 5:36-6:02 |
| Gaming short with a text-only hook | GOOD | 0:00 caption teases a moment; the gameplay shows the game and the situation; no voice. | Visual + text make it clear in under 5 s. | Let frame 1 show the situation; the caption points at what's coming. | IPW-MF8Kp0I 2:18-2:53 |
| "Internet's weirdest websites" list short | GOOD | The music changes at each new website. | The audio change marks a new segment and resets attention. | Change the sound bed at each list item. | IPW-MF8Kp0I 7:44-8:20 |
| Will & E, "impossible places that actually exist" (long-form) | GOOD | Intro: list of places over triumphant music. "Or all just a big hoax" lands on a boom and the music cuts to silence. ~1:20: the B-plot (a skeptic friend who is never impressed). His doubting lines are left in. B-plot paid off at ~20 min. | Contrast resets attention better than more tension music. Two open loops. A skeptic voice builds trust. | Use silence and music drop-outs. Add a light B-plot. Keep a skeptic voice in the edit. | y3hZOLpGIfE 0:16-3:49, 8:06-8:26 |
| Vlog with made-up conflict ("winter storm, flight delayed, I'll miss Matthew") | BAD | The stakes take ~15 s to set up, then are resolved in one cut ("only delayed 20 minutes"). | Fake tension feels hollow and teaches viewers to distrust stakes. | Only raise stakes that the story pays off through someone's action. | nlWcTZwKsas 2:14-3:04 |
| Generic podcast clip cut from a random 60 s chunk | BAD | 0:00-0:04 opens mid-thought on filler ("yeah totally, and another thing I noticed last Tuesday"). Depends on earlier context. | No hook sentence and no context. Stalls under ~300 views (claim). | Pick a self-contained moment that opens on a contrarian claim, a money figure or an open question. Cut to its first clean word. End right after the payoff sentence. | QftgEJcRUMc 0:15-1:19 |
| Diary of a CEO clip re-cut (Jo Edits) | GOOD (weak evidence) | 0:00 directive line naming the audience ("anybody who is 20 years old, go all in on yourself"). 0:07-0:21 examples. 0:30-0:46 thesis restated. | A cold open on the strongest quotable line, aimed at a named audience. | Move the guest's thesis line to 0:00 and cut the run-up. | xK6rkJ__oCk 0:00-0:46 |

---

## TOPIC 2: "Why your reel failed" reviews

### 1. Videos read (topic 2)

| # | title | channel | date | URL | full/partial | 1-line takeaway |
|---|---|---|---|---|---|---|
| 9 | Here's why these videos don't go viral: feedback on a tailor shop's reels | Marinela Marku (Italy) | 2026-12-15 | https://www.youtube.com/watch?v=6FADLBVLwkI | full | Viewers leave by 0:03 because the goal is unstated and the frame hides the striking subject. |
| 10 | I Studied 1,000 Hooks, Here's How to ACTUALLY Go Viral | heyDominik | 2025-07-07 | https://www.youtube.com/watch?v=Xqy9L-88wcw | partial (0:00-8:56 of 20:06) | Live fixes: add context at the top, keep text in the safe zone, rewrite as a belief challenge, reshoot the first frame for contrast. |

(Video 4, heyDominik 3e9y95qsKlg, also has topic 2 critiques; its rows are in the table below.)

Written source (topic 2): W2 async.com blog, "Why people drop off my Reel: common causes and fixes" (https://async.com/blog/reel-retention-tips/, vendor blog, opinion).

Not counted: ULAWFZySBCM (James Rasp, "I Reviewed YOUR YouTube Shorts"). I expanded the description but did not read the transcript: per YouTube's own summary it is about Roblox niche picking, not retention.

### 2. GOOD vs BAD examples (topic 2)

| example | verdict | what happens second by second | why it loses viewers | the fix | source + timestamp |
|---|---|---|---|---|---|
| Tailor shop reel (Italy) | BAD | 0:00-0:03 tight talking head, no goal stated. By 0:07 still no topic. Slow delivery, while the outfit (the real hook) is cropped out. | No promise in 3 s. The frame hides the most striking visual and the setting. | First line states the point. Wider 0.5x framing showing the outfit and the setting. Add a context (a stage, reacting to someone). Reviewer claims +100-200% views (no data). | 6FADLBVLwkI 0:00-0:55 |
| Fitness creator, "Things I don't do being lean over 40" | BAD | 0:00 cluttered kitchen; she says "I definitely don't cut out carbs" with no setup. Caption too big and overlaps the comment UI. | No context, so strangers don't know why to care. No clean space for text. The text is covered by the UI. | Context line at the top, inside the safe zone. Rewrite as "Lean at 45 and I eat carbs every day". Smaller, medium-weight text on a background plate. Reshoot frame 1 with a contrast prop (a bowl of carbs in the lower half). | Xqy9L-88wcw 1:39-7:31 |
| Stefan (Slovakia), photo carousel | BAD | Slide 1 is a beautiful photo with no hook; the next slides are variants of the same picture. | Nothing tells the target viewer why to stop or keep swiping. | Add a hook line on slide 1 that plants a question answered later. | Xqy9L-88wcw 7:39-8:27 |
| "This insane thing happened to me" / "you'll never believe what happened" | BAD | 0:00-0:02 vague curiosity, no topic, no who-it's-for. | Curiosity without context: only existing followers stay, so reach to non-followers is switched off. The reviewer says ~70% of his clients have this problem. | Name the topic and the stakes for a stranger in line 1. | 3e9y95qsKlg 8:16-9:02 |

---

## 3. Retention rules (both topics, checkable)

| # | rule | evidence | confidence |
|---|---|---|---|
| R1 | On-screen text hook is visible at frame 0, with no animate-in delay. | heyDominik's 0.5 s rule (3e9y95qsKlg 4:40-5:59); round 2 mute test | Creator-tested (no numbers shown) |
| R2 | By 0:01 the visual, text, spoken line and first 6 words of the caption name the same topic and audience. | Creatine teardown (3e9y95qsKlg 3:09-4:31) | Creator-tested, 1 strong example |
| R3 | By 0:03 a muted viewer can say what the video is about and who it is for. | Hoyos (W3), tailor reel (6FADLBVLwkI) | Creator-tested |
| R4 | A curiosity line must come after or with context, never instead of it. No "you won't believe what happened" openers. | 3e9y95qsKlg 8:16-9:02; Xqy9L-88wcw 1:56-2:42 | Opinion with client observation |
| R5 | Podcast clips start on the first clean word of a self-contained claim, number or question. No filler, no "and", no mid-thought. | QftgEJcRUMc 0:22-1:19; xK6rkJ__oCk | Opinion (claimed +20 pt 3 s hold, unsourced) |
| R6 | Clips end right after the payoff sentence, never mid-word, with no trailing chatter. | QftgEJcRUMc 1:07; async (W2): "end when value ends" | Opinion |
| R7 | Every hook promise is paid off clearly. No tie, no anticlimax, no "answer in part 2". | Logan Smith IPW-MF8Kp0I 5:28-6:02; Risendo low-skip + steep-drop diagnosis | Opinion + curve logic |
| R8 | Name checkpoints or a count ("#1 of 4", "3 steps left") so viewers feel progress. | Hoyos ZmNpeXTj2c4 1:17-1:30; creatine "#1" | Creator-tested (45M / 26M view examples) |
| R9 | Add a second reason to stay (B-plot or skeptic) that serves the main story. | Hoyos (mum), Will & E (skeptic Mikey) | Creator-tested |
| R10 | Stakes must be real and resolved by action, not by a cut. | nlWcTZwKsas 2:14-3:04 | Opinion |
| R11 | Mark segment changes with an audio change (new bed, or a drop to silence). Don't run tension music the whole way. | IPW-MF8Kp0I 7:44-8:37; y3hZOLpGIfE 0:28-1:09 | Creator observation |
| R12 | Text sits inside the safe zone, clear of the caption, comment and side-button UI, on a plate if the background is busy. | Xqy9L-88wcw 2:56-6:07 | Creator-tested |
| R13 | Before writing on-screen text, frame 1 must have a clean area for it (not person + clutter). | Xqy9L-88wcw 5:05-5:25 | Opinion |
| R14 | When cropping 16:9 to 9:16, never cut off faces, charts or on-screen graphics. If the shot can't be reframed, use a sharp centred frame on a blurred backdrop with a ≤4-word headline above. | QftgEJcRUMc 1:29-1:56 | Opinion |
| R15 | Captions in 3-4 word bursts. Highlight only nouns and numbers. | QftgEJcRUMc 1:56 | Opinion |
| R16 | Judge a reel's curve only above a few hundred views, and only against reels of similar length. | Risendo a5q4MeCxRUA 2:11 | Opinion (sound statistics) |
| R17 | A gradual decline is normal. A sharp dip means "go and watch that exact second": a broken transition, a repeated point, or a stall. | Risendo 0:44-0:54; YouTube Help (W1) | Official + opinion |
| R18 | A spike can mean a rewatch (good) or confusion (bad). Check which before copying it. | YouTube Help (W1) | Official |

## 4. Diagnosis checklist (the strategist asks this of every draft or posted reel)

Draft (before posting):
1. Frame 0: is the text hook already on screen, inside the safe zone and readable on mute? (R1, R12)
2. At 0:01: do visual, text, voice and caption opening all say the same topic? Would a stranger in iGaming know it's for them? (R2, R3)
3. Is the first spoken word the hook, or filler / mid-thought / a name nobody knows? (R5)
4. Does the hook make a promise (question, claim, number)? Where exactly is it paid off? Is the payoff at least as strong as the promise? (R7)
5. Between 0:03 and 0:10, does the viewer get the first piece of value or a checkpoint? (W2 "value check"; R8)
6. List every second where nothing new happens (repeated point, pause, slow transition). Each one is a predicted dip. (R17)
7. Is there a second loop (B-plot, skeptic, "but...")? (R9)
8. Are any stakes fake or resolved off-screen? (R10)
9. Does the clip end on the payoff sentence? (R6)
10. Vertical crop: any face, chart or graphic cut off? (R14)

Posted (with data):
11. Skip rate high + cliff in the first seconds: the opening doesn't deliver what made people stop. Make the hook CLEARER, not louder. (a5q4MeCxRUA)
12. Skip rate low + steep drop later: the body didn't pay off. Fix the body, keep the hook. (a5q4MeCxRUA)
13. Skip rate high + flat curve among those who stayed: probably shown to the wrong audience. Check traffic source and follower vs non-follower split before changing anything. (a5q4MeCxRUA; 3e9y95qsKlg 0:56-2:05)
14. Skip rate high + steep drop: topic problem. Don't re-edit the first frame. (a5q4MeCxRUA)
15. Views stall at ~1.5-10K and mostly reach followers: the hook lacks clarity for strangers. (3e9y95qsKlg 2:37-3:02, 8:39-9:02)
16. Drop at the same timestamp across reels: that structural beat (e.g. guest intro, logo, "so...") is the problem. (W2)

## 5. Contradicts earlier rounds / open questions

**Contradicts or refines:**
- "Constant pattern interrupts / tension" vs contrast: Editor Josh (y3hZOLpGIfE) and Cutting Concepts (nlWcTZwKsas) argue that constant tension habituates viewers, and that silence or a drop-out beats piling on more stimulus. This refines round 2's "pattern interrupt every few seconds". Rotate, and use contrast.
- "High skip rate = bad hook" (common in round 2 sources) is refined by Risendo and heyDominik: high skip with a flat curve can mean wrong audience delivery, not a bad hook. Always read skip rate together with the curve shape.
- "Hook lists / copy-paste hooks" (round 2 hook bank): heyDominik (3e9y95qsKlg 0:05, chapter "why hook lists stop working", not read in full) says templates fail unless all 4 layers are aligned to the specific audience. Keep the hook bank, but treat entries as types, not wording (this matches round 2's "note the TYPE, not the words").

**Open questions:**
- heyDominik's "0.5 s swipe = wrong audience, later swipe = bad reel" is his own test claim with no published data. Instagram has not confirmed it. It needs our own A/B test with trial reels.
- "Swipe-back / scrollback is a strong ranking signal" (heyDominik, two videos): not confirmed by Meta.
- The +20 pt 3-second hold from trimming 2 s of setup (QftgEJcRUMc) comes from an affiliate video with no data. Test it on OFFSTAGE clips.
- None of the teardowns covered B2B or interview content with real retention graphs. Find B2B podcast-clip teardowns (e.g. clips of finance or industry podcasts) with real curves.
- Visual before/after teardowns (Jo Edits, atashi_studio, "Raw vs Edited") could not be judged without a working player.

## Counts
- Videos read: 10 (topic 1: 8; topic 2: 2 + topic 2 rows from video 4). Partial: 3 (Xqy9L-88wcw, 3e9y95qsKlg, y3hZOLpGIfE near-full).
- Written sources: 3 (1 Official).
- GOOD/BAD examples: 15 rows (topic 1: 11, topic 2: 4), plus 1 more in MASTER_examples.tsv (16 total).

---

# Wave 2 (A2)

Researcher: agent A2 (topics 1 and 2, continued). Date: 23 December 2026. Only new videos (checked against `all_read_ids.txt` and `read_ids_round3.txt`); none of the creators the task excluded.

**Method.** The `browser_tabs` tool was switched off, so I worked in one cloud-browser window. Each video was opened there so the owner could follow along. It was muted (the player showed the Unmute state) and never played: the player showed "Video unavailable", as in wave 1. Clicking open the transcript panel returned about 45k characters per click, which is why wave 1 ran out of budget. So the transcripts were read as text through WebFetch from youtubetotranscript.com: one fetch per video, and the reply is a summary of the transcript from a small model, not the raw text. That route has no timestamps, so source cells give the video URL plus "no timestamp". 3 of the 18 videos were not opened in the cloud browser to save budget (marked *). One transcript (Kallaway 8cQidXgtGmU) could not be fetched; I took its ID back off `read_ids_round3.txt` so another agent can try it.

**Weakness.** Summaries from a small model can drop detail or garble numbers. Every number below is quoted as the creator's own claim, not checked data.

## W2.1 Videos read (wave 2)

| # | title | channel | date (approx.) | URL | full/partial | 1-line takeaway |
|---|---|---|---|---|---|---|
| 11 | How To Make YouTube Shorts Hooks That Go Viral Every Time | moneyboymax | 2026-03-06 | https://www.youtube.com/watch?v=Y3pAmxXNOU4 | full (summary) | The same clip with a different first sentence went from about 30K (estimated) to 121M. Every hook type fails if the payoff is withheld or fake. |
| 12 | I Made 2 Videos. Only One Went Viral (Viral Video Breakdown) | Brennan Chong | ~2026-03 | https://www.youtube.com/watch?v=Ni6id4b8q8A | full | 3M vs 5K post-mortem: timely news + one-sentence story + easy steps won; a generic "you suck" motivational reel stayed with followers (55% of views from his profile). |
| 13 | How I Train Editors To Make Viral Videos (1B+ Monthly Views) | Deven Seenath | ~2026-05 | https://www.youtube.com/watch?v=1SfZnuIHoTw | full | Editor review of a 30K flop vs a 341M winner: the emotion order of clips, not the number of cuts, keeps the curve flat. |
| 14 | How to make shorts that go viral every time | Logan Smith | ~2024 | https://www.youtube.com/watch?v=gEQ0BLyVJhY | full | Hook-Progression-Climax. A 70M desert-snowball short vs a short that gave its "secret" away at 0:05. |
| 15 | 3 hacks to get perfect retention on your short form content | Natt Jongsala | ~2024 | https://www.youtube.com/watch?v=i9-qTdLdhX8 | full | Movement every 3-4 s, one focus zone, one idea per visual readable in under 1 s, SFX below the voice. |
| 16 | 8 Easy Editing Tricks I Use to Consistently Hit 60% Retention | Just Create Ryan | ~2023 | https://www.youtube.com/watch?v=UKDuxcYDBho | full (no examples) | Audience-fit B-roll, cuts on motion, music change per section, never announce the end. |
| 17 | This ONE Skill Got Me 1.1M Instagram Followers in 4 Months | Nate Gaffney | 2026-12 | https://www.youtube.com/watch?v=F7MFkqkNcYk | full | Open on an observation about the viewer, not on context. The same idea as "episode 1" of a series got 58K more follows on fewer views. |
| 18 | The Hook Writing System That Took My Instagram From 10k to 1M | Nate Gaffney | ~2026-12 | https://www.youtube.com/watch?v=XYw3iAuLzHo * | full | Generic topic -> specific qualifier rewrites; "arrive late"; 3-5 executions per idea before judging it. |
| 19 | How I Got 178k Followers From ONE Reel Optimizing Instagram's Favorite Metric | Nate Gaffney | ~2026-11 | https://www.youtube.com/watch?v=XOypIh1p8Bw * | full (no curve data) | Teardown of one 175K-follow reel. He optimised for shares (sends), because sends reach non-followers. |
| 20 | Trial Reels + Claude: How I Get Followers & Clients | Alina Merkel | 2026-12 | https://www.youtube.com/watch?v=v3_82BnUHmo | full | A/B of headline wording and background clips. The same content got 366 / 5,500 / 20,000 trial views depending on the variant. |
| 21 | Claude + Trial Reels = Cheat Code (Instagram Trial Reels Course) | (creator name not in the transcript) | ~2026 | https://www.youtube.com/watch?v=t1-XAN6AyOs * | full | ABCD test of the first 2-3 s. The winner had the longer watch time and lower skip rate. Push within 48 h; a 40K trial pushed late got 1 like. |
| 22 | How Boss Pizza Hit 3M Views on TikTok | Security Portal (UK; CEO interview) | ~2025 | https://www.youtube.com/watch?v=_vmPqCyoquc | full | A UK SME's raw phone clip ("where the money from one pizza goes") hit 3M; its polished, lit videos flopped. |
| 23 | Facebook Ads Expert Reacts to Ad Fails | Digital Whiskey (AU) | ~2022 | https://www.youtube.com/watch?v=skuLasLoXrE | full (2 ads) | Brand reviews: a logo as the main image and "about us" copy kill an ad. The fix is a before/after visual and the customer's problem. |
| 24 | How to create a Killer UGC video | Sydney Mohni | ~2025 | https://www.youtube.com/watch?v=ADvpe7eXYp8 | full | Line-level rewrites: feature -> benefit, vague -> specific outcome, use 3+ hook layers. |
| 25 | Stop Making Boring UGC Videos (5 Skit Styles) | Sydney Mohni | ~2025 | https://www.youtube.com/watch?v=jV96PipMznM | full | A talking-head testimonial loses to two-person skits. An idle listener on screen is "dead space". |
| 26 | WHY YOUR REELS AREN'T HELPING YOU GROW | Modern Millie | ~2022 | https://www.youtube.com/watch?v=Gj0lgAvqQVU | full | Follow conversion = follows / profile visits; aim for 10% or more. Off-topic viral reels don't convert. |
| 27 | How to BEAT the TikTok Algorithm in 12 minutes | Mike Yanda | ~2025-02 | https://www.youtube.com/watch?v=VgUZJo0qDRc | full (no examples) | Hook = on-screen text + first 3 s. Model about 70% on niche outliers and 30% on your own winners. |
| 28 | I Tried Whop Clipping For 24 Hours | Sven | ~2025 | https://www.youtube.com/watch?v=v0PUD-7ScPU | full (weak) | Paid clipping campaigns: clips stuck at 1-1.5K. Note: a Stake (gambling) clipping campaign exists on Whop. |

Also opened in the browser but not counted: Kallaway 8cQidXgtGmU (no transcript could be fetched).

## W2.2 GOOD vs BAD examples (wave 2)

### Topic 1: teardowns

| example | verdict | what happens second by second | why it holds / loses | the fix | source |
|---|---|---|---|---|---|
| "Shibuya crosswalk" clip, two uploads of the same footage | GOOD vs BAD | The footage is identical. Only the opening sentence differs. | One upload reached about 121M views; the speaker estimates the other at ≤30K. The first line alone decided reach. | Write and test 3-4 opening lines on the same body before posting. | Y3pAmxXNOU4, no timestamp |
| Ashton Hall-style "silent bizarre routine" pattern interrupt | GOOD (conditional) | 0:00 an odd, unexplained visual creates a second of confusion. | It breaks the scroll. It fails if the topic that follows has nothing to do with the opening (e.g. a random clip, then real estate). | Make the confusing open part of the topic, and resolve it. | Y3pAmxXNOU4 |
| Call-out hook, two versions | BAD -> GOOD | BAD: "most creators make mistakes with their hooks". GOOD: "if your last five videos got under 500 views..." | The vague version doesn't sting. The specific version names the viewer's exact situation in "you" language. | Use "you", a number and the viewer's situation, never "I". | Y3pAmxXNOU4 |
| Question hook, two versions | BAD -> GOOD | BAD: "ever wondered how people become successful?" GOOD: "why did MrBeast turn down $1B?", then straight away "it has nothing to do with X". | A known name + a number creates friction. The contrarian block shuts down the viewer's guess, so they keep watching. | Name + number + pre-empt the obvious answer. Always answer by the end. | Y3pAmxXNOU4 |
| Zack D Films anti-hook (man jumps from a plane while being shot at) | GOOD | 0:00 mid-action, no context. | Works only because the moment is gripping on its own. A toaster opening would fail. | Open cold only on a moment that holds up without context. | Y3pAmxXNOU4 |
| Brennan Chong, "Cancel ChatGPT is trending, Claude just did the funniest thing" (3M, 41 s, screen recording) | GOOD | 0:00 negative framing + "trending". Story in one sentence (the deal, the cancellations). Then "but/luckily" and the migration steps shown as quick and easy. Prompt overlay on screen about 2 s. | Posted within hours of the news. "You" framing. Easy steps drive saves. 1.1K comments. His own regrets: no text hook, no CTA, overlay too short, a needless last line, could be under 30 s. Follow rate under 0.1%. | Add a text hook at frame 0. Hold instructions on screen long enough to read. Cut the tail. Add a reason to follow. | Ni6id4b8q8A |
| Brennan Chong, "you suck" founder motivation reel (5.2K) | BAD | 0:00 a slow, pitch-shifted "you suck" in a car, then a list of 7 founder jobs and a motivational close. Text "for first-time founders" added. | No story, credibility or vulnerability. A niche narrower than his followers. 55% of views from his own profile, 3.5% from Explore, so it never reached cold audiences. | Use a personal story arc, a sharper audience, and a clear reason to follow. | Ni6id4b8q8A |
| Ranking short with a pre-roll "comment your favourite" prompt (about 30K, swipe rate about 80%) | BAD | 0:00 a comment prompt before any action. Yellow-only title text, no emoji. First clip is a flat "I got this" moment with the wrong SFX. Clips run long. A monotone AI voice repeats "I can't believe this". No music. Weak end with a dip. | Nothing happens in frame 1, so viewers swipe. Same energy throughout. A flat voice. | Cut the pre-roll ask. 2-colour text + emoji + number at frame 0. Open on the strongest conflict clip. Shorter clips, sound design, an expressive voice, a strong last beat. | 1SfZnuIHoTw |
| Rangzilla ranking short (341M) | GOOD | 0-0.5 s: two-colour text, emoji, number. 0.5-2 s: dodge -> hit (vine-boom SFX) -> fall. Emotion order: conflict, tension, pain, humour, shock, humour, satisfying close. | Instant conflict. Every clip contrasts with the one before, so there is no habituation. | Tag every clip with its emotion. Never place two clips with the same emotion side by side. | 1SfZnuIHoTw |
| Clip order happy, happy, angry, angry, sad, sad (hypothetical) | BAD | Clips are grouped by emotion. | The retention curve drops at each block change. Alternating emotions gave a flat curve. | Interleave emotions. Delete boring clips outright. | 1SfZnuIHoTw |
| Desert snowball fight short (70M+) | GOOD | 0-5 s: the premise ("first snowball fight in the desert") said fast, no pauses, captions, quick music. Middle: carrying snow in a cooler from the mountains. End: the fight. | The hook raises "how?" questions, the middle delivers on them, the payoff matches the promise. Counterfactual: ice taken from the car would feel like a cheat. | Hook -> Progression -> Climax. The payoff must be earned on screen. | gEQ0BLyVJhY |
| "A famous creator's secret" short | BAD | The secret is revealed at about 0:05. | No anticipation is left, so viewers scroll. | Hold the reveal for the last beat. | gEQ0BLyVJhY |
| Graphics at the bottom + text above the head (editing layout) | BAD | Eyes jump between the top and bottom of the frame. | The viewer must hunt for information, so attention breaks. | One focus zone: captions of 3 words or fewer near the eye line, graphics just under the captions, inside the safe zone. | i9-qTdLdhX8 |
| "Biggest YouTuber" visual: MrBeast's face vs a generic icon + YouTube logo | GOOD vs BAD | The face reads instantly. The icon montage needs decoding. | "Law of one": one visual = one idea, understood in under 1 s. | Pick the visual that explains itself fastest. | i9-qTdLdhX8 |
| Talking head with a "those are my 8 tips" wrap-up | BAD | The last lines signal that it's over. | Viewers leave at the signal, so a dip shows at the end. | End on the last value beat or a hand-off, not a recap announcement. | UKDuxcYDBho |
| Nate Gaffney top reel ("empathic people + pattern recognisers can tell when someone is shady", 180K+ follows) | GOOD | 0:00 the observation itself, no context. Ends by inviting viewers into the series. | The specific A+B combination lets the viewer instantly ask "is that me?". The series gives a reason to follow. | Open on an observation about the viewer within 3 s. Combine two traits. | F7MFkqkNcYk |
| Same idea: standalone viral reel vs "episode 1 of a series" | BAD (for follows) vs GOOD | Standalone: 3M views, about 15K follows. Series framing: about 1M fewer views, but 58K more follows. | A series tells the viewer what they get by following. | Wrap proven topics in a named series. | F7MFkqkNcYk |
| Hook "awkward people" vs "the green flag of awkward people" | BAD vs GOOD | Generic topic vs a qualified one. | The generic version makes the viewer work and is lost among millions of similar posts. | Add a qualifier or a second trait. Template: "Have you noticed there's a type of person who does X, Y and Z?" | XYw3iAuLzHo |
| Nate Gaffney 175K-follow reel ("emotionally intelligent but acts like a delinquent") | GOOD | 0:00 starts mid-conversation on a character. Names the series. Expands the character. CTA to the series. Only a short text hook at the top that matches the spoken hook. | Optimised for sends (shares), which push the reel to non-followers. | Write for "who would I send this to?". The text hook mirrors the spoken hook. | XOypIh1p8Bw |
| Alina Merkel tutorial reel, 4 trial variants (headline "complete" vs "detailed" vs "full ... setup for free"; own vs others' background clips) | GOOD (method) | Only the text headline and the background clips change. | The winner brought 2,000+ comments. Another test: the trial winner went from 5K to 21K after the feed post (her estimate without testing: 6-7K). | Test opening text and visuals as variables; keep the body fixed. | v3_82BnUHmo |
| Same content as 3 remakes: 366 vs 5,500 vs 20,000 trial views | GOOD vs BAD | Zoom, mirror, text and colour changes, background swap. | Small packaging changes in the first seconds moved reach about 50x. | Re-test proven videos with a changed first 6 s (Instagram's duplicate check reportedly looks at about the first 6 s). | v3_82BnUHmo |
| ABCD trial test, 2,000 vs 2,300 views | GOOD (winner) | Same body and caption; only the first 2-3 s differ. The winner had a longer average watch time and a lower skip rate. Its curve fell about 50% early, then went flat. | An early drop then a flat tail = healthy. Pushed to the feed: about 3x views, comments 10 -> 190. | Pick the winner on watch time + skip rate, not raw views. | t1-XAN6AyOs |
| "Tools first" vs "what the tools do first" opening | GOOD vs BAD | Same content, opening order swapped. | Tools-first got about 2x the trial views (1,600 in 24 h), then 140K on the grid. | Lead with the concrete nouns (names, tools, numbers). | t1-XAN6AyOs |
| 40K-view trial reel pushed to the feed after more than a week | BAD | A strong trial, pushed late. | It got 1 like: the momentum was gone. | Push within 48 h. If a day's new views are under 25% of the previous day's, push now or leave it. | t1-XAN6AyOs |
| Boss Pizza (UK), "where the money from one pizza goes" (pizza sliced into tax, wages, overheads) | GOOD | A raw phone video of a pizza cut into its cost shares. | A money breakdown everyone understands, shot raw. About 3M views (he expected 10-20K). His polished, lit videos flopped. | B2B lesson: show the economics of your industry visually and simply. Raw is fine. | _vmPqCyoquc |

### Topic 2: reviews of brands' and viewers' content

| example | verdict | what happens | why it loses / holds | the fix | source |
|---|---|---|---|---|---|
| Aussie AF sweary candles, carousel ad (AU brand) | BAD | Frame 1: images of different sizes jump around while scrolling. Dark images. The sayings shown at once. Copy lists ingredients. | Blends into the feed. The novelty is spent in frame 1. Features, not benefits. | A short 9:16 clip of someone lighting a candle and glancing at a few sayings. A gift-buyer headline and an offer. | skuLasLoXrE |
| Roofing company ad (AU) | BAD | The main image is the company logo. The copy lists services ("we do re-roofs, fascia..."). The objective was page likes. | A logo gives no reason to stop. "Us" copy. The wrong objective. | A before/after roof visual, a headline about the customer's problem (free quote), a lead-gen objective. | skuLasLoXrE |
| UGC lines: "this has [ingredient] in it" vs "...holds three times its weight in water" | BAD vs GOOD | Feature vs benefit in the first line. | A feature means nothing to a stranger. A benefit is a reason to stay. | Translate every spec into what it does for the viewer. | ADvpe7eXYp8 |
| Hook "my nighttime routine just got so much better" vs "the nighttime routine that helped me grow Rapunzel hair" | BAD vs GOOD | Vague vs a specific outcome. | The vague line names no audience or result. | Name the audience + the concrete outcome. Also good: "Stop doing this if you want clear skin"; "7,000 five-star reviews". | ADvpe7eXYp8 |
| Water product spec pitch (pH, electrolysis, reverse osmosis) | BAD | Opens with specs. | Viewers don't care about the process. | Lead with how it tastes and feels; electrolytes as a benefit. | ADvpe7eXYp8 |
| "Pretty" organic portfolio clips (trending sound, ASMR unboxing) | BAD (for brands) | Aesthetic shots, no problem or solution. | They look good but give no reason to act. | Problem -> product -> benefit -> proof -> CTA in 30-40 s. | ADvpe7eXYp8 |
| Straight-to-camera testimonial | BAD | One person talking to the lens. | No visual cue that something is coming; it reads as an ad. | A two-person skit (wrong way vs right way; panicked caller -> expert; interviewing a stranger). | jV96PipMznM |
| Clone / FaceTime skit with an idle listener | BAD | One character talks while the other waits. | Dead space on screen causes a drop. | The listener reacts on screen. Film each character separately. | jV96PipMznM |
| Keeper "wrong way vs right way" tax skit | GOOD | Two characters compare methods. | Contrast + conflict, and the product is the resolution. | Use a contrast skit for tool/tech explainers. | jV96PipMznM |
| Viral reel that's off-topic for the rest of the page | BAD (for growth) | A big reel brings profile visits, but the profile is about something else. | Visitors see no reason to follow. Conversion falls below 10%. | Keep the whole page on one topic. The bio says what followers get. | Gj0lgAvqQVU |
| Paid clipping-campaign clips from a podcast source (small face cam stacked on gameplay or podcast footage) | BAD | Small face-cam layer, weak source moments. | 1-1.5K views each, under the payout thresholds. | Pick strong source moments. The face must fill the frame. | v0PUD-7ScPU |

## W2.3 Retention rules (new or refined; numbering continues from R18)

| # | rule | evidence | confidence |
|---|---|---|---|
| R19 | Before posting, write 3-4 alternative first sentences and test them on the same body (trial reels on Instagram). The first line can change reach by 100x or more. | Shibuya clip (Y3pAmxXNOU4); 366 / 5,500 / 20,000 remakes (v3_82BnUHmo); ABCD test (t1-XAN6AyOs) | Creator-tested with numbers |
| R20 | Nothing comes before the action: no "comment your favourite", no logo, no "before we start" ahead of the first moment of content. | 30K vs 341M ranking shorts (1SfZnuIHoTw) | Creator-tested |
| R21 | Never place two segments with the same emotion or energy side by side. Alternate (e.g. tension -> relief -> surprise). | Emotion-order test (1SfZnuIHoTw); agrees with the wave 1 contrast rule (R11) | Creator observation |
| R22 | Withhold the answer to the hook until the last beat. Revealing it before about 30% of the runtime is a BAD flag. | "Secret at 0:05" flop (gEQ0BLyVJhY); question hook (Y3pAmxXNOU4) | Creator observation |
| R23 | One visual = one idea, readable in under 1 s. Text, captions and graphics all sit in one focus zone near the eye line. Captions of 3 words or fewer. | i9-qTdLdhX8 | Opinion |
| R24 | SFX and music always sit below the voice. Change the music at each new section; a beat drop marks the new topic. | i9-qTdLdhX8; UKDuxcYDBho | Opinion |
| R25 | Don't announce the end ("so those are my tips"). End on the last payoff or hand-off. | UKDuxcYDBho | Opinion |
| R26 | Open on an observation about the viewer (a "type of person who...") with a specific qualifier. Never open on context or "I". | F7MFkqkNcYk; XYw3iAuLzHo; "you, not I" (Y3pAmxXNOU4) | Creator-tested (1.1M follows in 4 months, self-reported) |
| R27 | Put proven topics inside a named, numbered series, and say in the reel who the series is for. | 3M/15K standalone vs series +58K follows (F7MFkqkNcYk) | Creator-tested with numbers |
| R28 | Pick A/B winners on average watch time + skip rate, not raw views. A curve that drops early then stays flat is healthy. | t1-XAN6AyOs | Creator-tested |
| R29 | Push a winning trial reel to the main feed within 48 h. If a day's new views are under 25% of the previous day's, push now or leave it. | 40K trial pushed late = 1 like (t1-XAN6AyOs); 24-48 h (v3_82BnUHmo) | Creator-tested |
| R30 | Lead with concrete nouns (tool names, numbers, money). Turn features into benefits. | Tools-first 2x (t1-XAN6AyOs); UGC rewrites (ADvpe7eXYp8) | Creator-tested (one A/B) + opinion |
| R31 | Brand content: no logo as the first visual, no "we offer..." copy. Frame 1 shows the customer's problem, a before/after, or the money. | Roofing ad (skuLasLoXrE); Boss Pizza (_vmPqCyoquc) | Opinion + 1 case |
| R32 | Every second has an actor: in two-person or interview formats, the listener must react on screen. Idle listener = dead space. | jV96PipMznM | Opinion |
| R33 | Optimise for sends (shares to DMs): "who would forward this to whom?" Sends reach non-followers. | XOypIh1p8Bw | Creator claim; matches round 2 notes on Instagram sends |
| R34 | Judge an idea only after 3-5 executions with different hooks; don't drop a topic after one flop. | XYw3iAuLzHo; F7MFkqkNcYk (2,000+ posts) | Opinion |
| R35 | Track follow conversion = follows / profile visits; aim for 10% or more. Below that, fix page focus before reels. | Gj0lgAvqQVU | Opinion (no industry standard) |

## W2.4 Diagnosis checklist additions

17. Is there ANY element before the first content moment (logo, "comment below", greeting)? Cut it. (R20)
18. Label every segment's emotion or energy. Are two the same in a row? Predict a dip at the join. (R21)
19. At what % of the runtime is the hook's answer given? Before about 30% = predicted scroll-off. (R22)
20. Freeze 3 random frames: is there exactly one idea per frame, and is all the text in one zone? (R23)
21. Is any SFX or music louder than the voice? (R24)
22. Does the last line announce the end? (R25)
23. Does line 1 describe the VIEWER (observation, "you") or the creator ("I", context)? (R26)
24. Is this part of a named series? If it works, what is episode 2? (R27)
25. For A/B variants: compare watch time + skip rate, read the curve shape, push within 48 h. (R28, R29)
26. Brand/B2B: is frame 1 a logo, or the customer's problem / the money? (R31)
27. Would a viewer send this to a colleague? Name who. (R33)

## W2.5 Contradicts earlier rounds / open questions

- **Polish vs raw.** The Boss Pizza CEO (_vmPqCyoquc) and Sydney Mohni's skit advice say raw, simple footage beats polished, lit videos. That cuts against the editing-heavy sources (Deven Seenath, Natt Jongsala). Our reading: editing removes dead space; it shouldn't add gloss. For OFFSTAGE, a clean podcast frame + a sharp first line matters more than effects. Test it.
- **Views vs follows.** Nate Gaffney (F7MFkqkNcYk) shows the most-viewed version is not the best for growth: the series framing lost 1M views but gained 58K follows. Agents must not judge GOOD/BAD on views alone. Add follows per 1K views and sends per 1K views.
- **Duplicate check about 6 s.** Alina Merkel's claim that Instagram checks the first ~6 s for duplicates comes from her client tests, not from Meta. Treat it as unverified.
- **Comment CTAs = 13x views** (t1-XAN6AyOs): correlation across 100 posts, not causation. Don't adopt it as a rule.
- **Gambling.** A Stake clipping campaign exists on Whop (v0PUD-7ScPU). iGaming brands are already buying clipped short-form. Worth a look as competitor research.
- **Open:** still no B2B interview-clip teardown with real retention curves. The nearest are Boss Pizza (SME money breakdown) and Brennan Chong (news-timing tech explainer).

## Counts (wave 2)
- Videos read: 18 (topic 1: 12; topic 2: 6). All read through transcript summaries; none had timestamps.
- GOOD/BAD example rows: 36 (topic 1: 25, topic 2: 11), all also appended to MASTER_examples.tsv.
- New rules: R19-R35 (17). Checklist items 17-27.
