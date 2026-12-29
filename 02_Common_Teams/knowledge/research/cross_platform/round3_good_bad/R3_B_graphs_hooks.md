# R3 agent B: Reading retention graphs (topic 3) and the first 3 seconds (topic 4)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Researcher: round 3 agent B (agent# 3 = graphs, agent# 4 = hooks). Date: 23 December 2026.
Raw notes with more detail: `round3/_R3_B_notes.md`. 27 examples appended to `round3/MASTER_examples.tsv`.

## Counts and honest shortfall

- **Videos read: 9 distinct videos** (target was 100: 50 per topic). Topic 3: 5 (V1-V5). Topic 4: 5 (V5-V9). V5 (Riverside) serves both topics. Full or near-full: 7. Partial: 2 (V1, V4; the substantive part was read).
- **Written sources: 4** (1 official YouTube Help page, 1 report on Instagram's official retention/skip-rate launch, 2 creator/vendor write-ups including one real re-edit case).
- **Why so few:**
  - The cloud browser's tab tool was switched off, so I used one agent window for both topics instead of 2 tabs.
  - The player shows "Video unavailable", so nothing played or made sound (videos were effectively muted). Transcripts still loaded.
  - Each transcript comes back through page snapshots: roughly 25-40k tokens per video (description expand + transcript open + reading).
  - YouTube is blocked for workspace scripts and WebFetch, so there was no cheaper transcript route.
  - At that cost, 100 videos would not fit in one agent's working memory. I chose depth (timestamped examples) over count.
- Overlap: agent 1 also logged examples from Logan Smith (IPW-MF8Kp0I). I read it too (my notes, T3-2) but did **not** add duplicate TSV rows.

---

## 1. Videos read

| # | Topic | Title | Channel | Date | URL | Read | 1-line takeaway |
|---|---|---|---|---|---|---|---|
| 1 | T3 | How I Analyze Retention Graphs to Hit 1B Views/Month | Deven Seenath | 13 Sep 2025 | https://www.youtube.com/watch?v=jmAJRq-5pws | partial (0:00-7:00 of 13:27) | Real good vs bad Shorts graphs: 86% stayed + flat line = 6.4M/day; 57% stayed + dips = 2k views. |
| 2 | T3 | How to get retention SO HIGH your shorts always go viral | Logan Smith | 23 Jul 2024 (old) | https://www.youtube.com/watch?v=IPW-MF8Kp0I | near-full | Hook → tension → payoff. A broken payoff ("it's a tie") loses returning viewers. Its fake-comment tactic is deceptive: do not use. |
| 3 | T3 | Give Me 10 Minutes and I'll Make your Videos Addicting to Watch | vidIQ | 20 Jul 2026 | https://www.youtube.com/watch?v=DiZnbihU4NM | near-full | 3 drop zones, each with its own edit: 0-30 s (loop), early setup (move context later), middle drift (a new loop every 60-90 s plus slow motion). |
| 4 | T3 | 7 Things Killing Your Subscriber Count (Fix These Now) | Adam Ivy | 26 Oct 2026 | https://www.youtube.com/watch?v=LoXKA6lsj1s | partial (0:00-9:38) | ≥40% lost by 0:30 means a broken promise, not pacing. Deliver the click's promise in 8-11 s. One emotion. |
| 5 | T3+T4 | Create a Hook for Your Video Podcast \| Maximize Audience Retention | Riverside | 7 Jul 2023 (old) | https://www.youtube.com/watch?v=qcPOWmqWzyw | full | Podcast intro: hook, lede up top, guest's best 5-10 s, value, then start. Jay Clouse example. |
| 6 | T4 | Give me 15 mins, and I'll make your hooks impossible to skip | Kallaway | 3 Jul 2025 | https://www.youtube.com/watch?v=2byPP_9F0-Q | full | 4 hook failures: delay, confusion, irrelevance, disinterest. Fixes: topic in 1-2 s, 6th-grade words, "you", A-vs-B contrast. |
| 7 | T4 | How to Get More Views on TikTok (The 3-Second Rule) | My Social Following | 22 Sep 2026 | https://www.youtube.com/watch?v=M71Edb41QkI | full (low authority) | No logo, fade or "hey guys". Clickbait spikes the 3-s hold, then viewers drop at ~5 s. Stats are unsourced. |
| 8 | T4 | Why Your First 3 Seconds Are Losing Clients (Fix This) | Chris Goor (Brand Video Pro) | 22 Oct 2025 | https://www.youtube.com/watch?v=8xGjm-fIPPg | full | Expert/coach reels: first frame must look different from the talking-head feed. A trial-reel hook rewrite went to ~40k views. Own flops dissected. |
| 9 | T4 | Why Alex Hormozi's Video Failed (171K vs 1.4M Views) | Scroll Preview | 30 Nov 2026 | https://www.youtube.com/watch?v=hm2gnHJHRWI | full (37 s) | Business-call clip with 2 people + overlays = overload (171K). "Picture of me at rock bottom" plus proof = 1.4M. |

(V-numbers in the tables below refer to rows 1-9.)

**Written sources (extra)**
- W1 YouTube Help, "Measure key moments for audience retention" (official): https://support.google.com/youtube/answer/9314415
- W2 Social Media Today, 24 Aug 2025, Instagram adds a per-Reel retention chart and skip rate (official launch, reported): https://www.socialmediatoday.com/news/instagram-adds-retention-insights-reels/758464/
- W3 Creatorflow blog, Instagram retention graph shapes and fixes (vendor; cites Metricool and Socialinsider studies): https://creatorflow.so/blog/instagram-reels-retention-graph/
- W4 George Blackman, Retention Review #7 (real before/after re-edit): https://georgeblackman.substack.com/p/retention-review-7-he-fixed-retention

---

## 2. GOOD vs BAD examples

### Topic 3: retention graphs (where the drop is, why, and the re-edit)

| Example | Verdict | What happens, second by second | Why it holds or loses viewers | The fix | Source + time |
|---|---|---|---|---|---|
| Deven Seenath's own 31-s Short (6.4M views in a day) | GOOD | Graph starts at 178%, flattens near 114%, ends near 84%. AVD 31 s on a 31-s video. Stayed-to-watch 86.1%. | Few swipe, and the line stays flat, so the Short gets rewatched. | Keep it short, flat and loopable. | V1 0:21-1:42 |
| Deven's own 63-s Short (2,000 views) | BAD | Stayed-to-watch 57%. AVD 36 s (57%). Starts at ~117% with repeated dips; the biggest is 33%→19%. | A low swipe ratio signals "not interested" even though watch time looks fine. Each dip loses part of every future audience. | Cut the dip sections, shorten, fix the opening. | V1 1:50-3:42 |
| Ryan Trahan "$5 TikTok mic" opening | GOOD | 0-5 s: asks whether a $5 mic sounds good. Within seconds he plugs it in. Then he asks "what do we think?" | A loop opened and closed fast builds trust in the payoff. | Close one small loop inside the first 30 s and keep the big one open. | V3 2:02-2:27 |
| "Louder, faster, more" cold open | BAD | Force-fed stimulation in the first seconds. | Spike then crash: once the energy stops there is "nowhere to go but down". | Use a question loop, a slow push-in of a few percent, and one beat of near-silence. | V3 1:28-3:29 |
| Setup-first video ("before I show you, some background") | BAD | Context and caveats come before the thing the viewer clicked for. | Zone-2 drop: trust is not yet earned, so setup reads as delay. Over-trimming the substance also hurts. | Start mid-action ("3 weeks earlier" structure) or promise the reveal up front. Put context after the first payoff. | V3 3:38-4:56 |
| "Why Adobe is finished" explainer | GOOD | Promises the verdict at the start, then pays smaller loops (policy change, lawsuit). | People sit through setup when they trust a payoff is coming. | A big promise at 0:00 plus a new loop every 60-90 s, opened before the last one closes. | V3 5:04-6:30 |
| Static screenshot left on screen | BAD | A still image unchanged for seconds. | Visual dead air, which causes the slow mid-video drift. | Slow scale of 15-20% or a slow pan. Rotate A-roll, B-roll and motion graphics. Add SFX to each on-screen move. Change music when the topic changes. | V3 7:19-8:50 |
| Any long video that has lost ≥40% by 0:30 | BAD | A cliff in the first 30 s. | Usually a broken promise: the title or thumbnail promise isn't shown early. | In the first 8-11 s, show you are delivering exactly what was promised. | V4 3:54-4:33 |
| "Hey guys, welcome back, my name's…, hit like and subscribe, without further ado" | BAD | About 15 s of greeting, name, an ask and a preview. | Forgettable; it asks before it gives. | Rewrite: "Your subscriber count is barely moving and here's the first place you're dropping the ball." | V4 5:17-6:41 |
| Adam Ivy's 4M-view parody | BAD (for the channel) | An off-topic viral video. | Viewers came for the joke and never stayed: views without an audience. | Only publish what the same viewer would want 10 times in a row. | V4 1:36-3:06 |
| Darren Allatt, "I Bought HDZero Goggles…" | BAD → FIXED (real re-edit) | 27 s of self-intro and channel rundown; the review starts at 0:38. APV 49.3% with an early drop. | Too much setup before the promised content. | Cut in the YouTube editor so the review starts at 0:11. Retention after that point is "mostly flat". No before/after numbers published. | W4 |
| Podcast episode opening with chit-chat | BAD | Minutes of small talk before the topic. | Steep drop after 20-30 s. | Decide the hook before recording. Lede up top. Guest's best 5-10 s quote. State the value. No like/subscribe. | V5 0:00-3:47 |
| Jay Clouse, Guy Raz episode intro | GOOD | Question (luck, work or talent?) → guest: "talent is wildly overrated" → 1-line credential → 3-4 "you'll learn" bullets → "let's talk to Guy". | Plants an idea, proves authority, states value, then starts. | Template for OFFSTAGE episode intros. | V5 4:17-5:20 |

### Topic 4: first 3 seconds

| Example | Verdict | What happens | Why | Fix | Source + time |
|---|---|---|---|---|---|
| "Guys, this is one of the craziest things I've ever seen, you won't believe it" | BAD | A vague teaser with no topic. | Delay: the viewer can't decide to opt in. People who stay do so for the face or text, not the words. | Topic in 1-2 s: "Here are three simple ways to improve your gut health". | V6 2:16-3:59 |
| "These guys built a $30M empire and the online money they made is most difficult to earn if you don't…" | BAD | A tangled sentence. | Comprehension loss. | "…their secret for earning money online was their insane journaling practice." | V6 4:48-5:52 |
| "I've struggled with skin problems my whole life" | BAD | I/me framing. | The viewer asks "am I like you?", so the hook feels irrelevant. | "If you've struggled with skin problems your whole life…" | V6 9:11-10:01 |
| "3 common trends in skincare" vs "If you struggle with acne, try these 3 things" | BAD vs GOOD | Nice-to-have vs a named pain. | A need-to-have payoff holds. | Agitate one known pain. | V6 10:27-10:50 |
| "This one trick will clear up your acne in 45 minutes without side effects" | GOOD | B (new) against the implied A (months, Accutane). | Contrast re-opens the pain, which drives curiosity. | Line 1 = clarity; lines 2-3 = contrast (stated or implied). | V6 12:12-14:33 |
| Morning feed of six "man talking to camera" reels | BAD | The same shot size repeated. | They blur into beige; nothing signals "different". | Design the first frame: colour, prop, location, sometimes no lens address. | V8 4:02-5:30 |
| Coach's hook "The freedom you want starts with consistency today" | BAD → FIXED | Abstract; gives away the answer. | Unclear what it's about or why to stay. | Trial-reel A/B: "Calm walks without complicated training" got ~40k views and lead comments. Outcome words big, qualifier small. | V8 6:10-8:24 |
| Chris Goor's own reel "nature vs content creation" (375 views) | BAD | An arty opening line, no promise. | Fails "why would I care?" in 3 s. | Open with a promise or a tip. | V8 13:44-15:03 |
| Chris Goor's own reel "Branded content in terms of business…" (278 views) | BAD | Dull spoken opening; the fun UFO visual comes later. | The surprise came too late. | Put the surprise visual in the first 3 s. | V8 15:10-15:49 |
| Chris Goor's own reel "Try this. Start your scene on a wide." (83k views) | GOOD | "Try this" plus one tip, in a distinct look. | Signals a usable tip in 1 s. | "Try this: [action]" opener for tips. | V8 15:57-16:22 |
| Hormozi business-call clip "I sell leadership development to superintendents…" (171K) | BAD | 2 people, a complex overlay and moving captions in frame 1; opens on the caller's setup. | Visual overload, so the viewer scrolls. | One subject and one text element; start at the stakes. | V9 0:03-0:19 |
| Hormozi "This is a picture of me at rock bottom. It was Christmas Eve…" (1.4M) | GOOD | A proof photo, starting at his lowest point. | Subject, stakes and a question in line 1. | Start the story at its extreme moment, with proof. | V9 0:19-0:30 |
| Fade-in from black, logo sting, "Hey guys" | BAD | 1-2 s of brand or greeting. | Dead air while the thumb is still moving. | "Lead with conflict, not context"; mid-action start. | V7 5:03-5:30 |
| Scandal-style clickbait on a solution video | BAD | The hook promises drama that the body never delivers. | The 3-s hold spikes, then viewers leave at about 5 s and conversions fall. | The hook promises exactly what the body delivers. | V7 5:30-5:56 |
| Gaming Short with a text-only hook; "grandma thinks Christmas is expensive, $5 gift"; Starbucks A vs B (Ryan Trahan) | GOOD | The text plus visuals show the situation instantly; the conflict and payoff are set in one line; anticipation runs to the verdict. | Clear idea + promised payoff + tension. | (Already in the TSV from agent 1.) | V2 2:18-5:11 |

---

## 3. Retention rules (checkable)

| # | Rule | Evidence | Confidence |
|---|---|---|---|
| R1 | **Read Shorts on two numbers together:** stayed-to-watch (target ≈85%) AND AVD/length (target ≥80% for clips under 40 s). A high AVD with a low stayed-to-watch still fails. | V1 (6.4M/day at 86% vs 2k views at 57%) | Creator-tested with numbers |
| R2 | **Instagram:** check the skip rate (share of views that skip in the first 3 s) and the per-Reel retention chart. "The flatter the line, the more engaged." No official benchmark; "under 30% skip" is unsourced. | W2, W3 | Official (via press) / vendor |
| R3 | **YouTube long-form:** check the 0:30 point. If ≥40% is lost, rewrite the opening to prove the title's promise in 8-11 s; don't just speed it up. | V4, W1 (Intro = % at 30 s; fix = align title/thumbnail with the opening) | Official + Opinion |
| R4 | **No logo, fade-in, greeting, name, "like and subscribe" or "today we're going to" before 0:01 (short-form) or 0:10 (long-form).** | V4, V5, V7; R2 N23 | Opinion (consistent across 4 sources) |
| R5 | **Topic named in the first 1-2 s (sentence 1).** The script's first line contains the topic noun; delete every line before it. | V6, V3 | Opinion (large creator) |
| R6 | **The hook passes a clarity test:** at most ~20 words, simple words (around a 6th-grade reading level), active voice, and only one possible reading. | V6 | Opinion |
| R7 | **Hook uses "you/your" or names the viewer's pain**, never "I've struggled…" as the first words. | V6, V8 | Opinion |
| R8 | **Hook = clarity line + contrast line** (A belief vs B alternative), 2-3 lines in total. | V6 | Opinion |
| R9 | **The first frame has one subject and one short text element.** No split screen with 2 people plus a complex overlay plus moving captions on frame 0. | V9, V8 (rule of thirds: top third = promise text, centre = subject) | Opinion with public view counts |
| R10 | **The first frame must differ visibly from a talking-head feed** (colour, prop, location, angle or action); "mid-action" beats a static face mid-sentence. | V8, V3, V7 | Creator-tested (V8 own reels) |
| R11 | **The most surprising visual goes in 0-3 s**, not later in the clip. | V8 (UFO reel, 278 views) | Creator-tested (single case) |
| R12 | **The hook promises only what the body delivers.** Measure the drop at 5-10 s too, not only the 3-s hold; a cliff at 5 s means the hook overpromised. | V7, V2, V4 | Opinion |
| R13 | **Pay off the hook's promise clearly** (no "it's a tie"); a weak payoff costs returning viewers. | V2 | Opinion |
| R14 | **Close one small loop within 30 s; open a new loop every 60-90 s, before the current one closes.** | V3, V5; R2 N14 | Opinion (large channel) |
| R15 | **Context after the first payoff.** Setup, caveats and bio before trust is earned cause the zone-2 drop; start mid-action or promise the reveal. | V3, W4 (cut a 27-s self-intro, after which the review starts at 0:11 and the curve is flat) | Creator-tested (W4, qualitative) |
| R16 | **No static frame for more than a few seconds:** slow scale of 15-20% on stills, slow pans, rotating A-roll, B-roll and graphics, an SFX on each move. Movement is slow, not frantic. | V3 | Opinion |
| R17 | **Every dip of more than ~10 points (Shorts) or more than 5 points (long-form) is opened at that exact second** and tagged as: pause, slow shot, topic change, repetition or confusion. Then cut or tighten. A spike can mean value OR confusion that caused a rewatch; check which. | V1, W1, W3 | Official (W1) + Creator-tested |
| R18 | **"Shelf" (the line levels off):** viewers found what they wanted there; move that segment earlier in the next cut. | W3, W1 ("top moments late → introduce earlier") | Official + vendor |
| R19 | **Podcast episode intro order:** question → guest punch line (5-10 s) → 1-line credential → 2-4 "you'll learn" bullets → start. No small talk. | V5 (Jay Clouse) | Opinion (vendor) |
| R20 | **One emotion per opening** (concern, gut punch, excitement, curiosity). Openers that try to be informative, friendly and credible all at once feel flat. | V4 | Opinion |
| R21 | **Test hook rewrites with Instagram Trial Reels (or YouTube A/B), changing only the hook text and the first frame.** | V8 (~40k views after the rewrite) | Creator-tested (1 case) |
| R22 | **Never fake engagement** (alt-account comments such as "that ending was crazy"); it is deceptive and risks the account. | V2 suggests it; we reject it | Policy / ethics |

---

## 4. Diagnosis checklist (for the strategist and QA agents)

**Before publishing (predict the drop)**
1. Frame 0: is there exactly one subject and one text element? Is it visually different from a talking-head feed? Is any key text under the platform UI (IG bottom and right zones)?
2. Sentence 1: does it name the topic within 1-2 s? Delete any line that comes before the topic.
3. Read the hook alone: can it be read two ways? Are there words a non-iGaming person wouldn't know (acronyms, brand names)? → Drop expected at 1-3 s.
4. Does the hook say "you/your" or name a pain the viewer already has? If it's an "I/me" story, does the stakes moment come first?
5. Is there a contrast (A vs B) or an open question? If not → "disinterest" drop at 2-4 s.
6. Does the hook promise exactly what the body delivers, and is the promised moment shown within 8-11 s (long-form) or by mid-clip (short)? If not → cliff at 5-10 s or before 0:30.
7. Is there a logo, fade, greeting, name, "like and subscribe" or "today we're going to" before 0:01 (short) or 0:10 (long)? → Remove it.
8. Is there setup or context before the first payoff? → Move it after.
9. Is the most surprising visual or line inside the first 3 s?
10. Middle: is any static shot or still longer than ~3 s? Is any stretch over 60-90 s without a new question? Are two same-emotion beats back to back? → Predict a drift or dip there.
11. Ending: is the promised payoff delivered clearly, with no anticlimax?

**After publishing (read the graph)**
12. Shorts: stayed-to-watch % and AVD/length; IG: skip rate and retention chart. Classify the shape: cliff at start (fix the first line and frame only), steady slide (cut setup and repeats, shorten), mid dip (go to that second), shelf (move that part earlier), spike (value or confusion?).
13. Long-form: % at 0:30 (≥40% lost = broken promise); then each dip of more than 5 points → write down the timestamp, what closed just before, what was missing, and the fix (same as R2 N29).
14. Re-cut and repost, or use YouTube's editor to trim the opening (W4). Re-check after 48 h.

---

## 5. Contradicts earlier rounds

| Earlier item | What round 3 found | Resolution |
|---|---|---|
| R2 N1 / vidIQ (round 2): "interrupt first, then add meaning", heavy hook stimulation | vidIQ V3 (2026): winning the first 30 s "with force" causes a spike then a crash. Use a question, a slow push-in and a held quiet beat; "never stop stimulating" is half wrong. V9: visual overload in frame 1 lost to a single, simple subject. | Keep the interrupt, but make it one element (one subject, one question), not stacked effects. The "commit to raw or produced" rule (R2 N3) still holds. |
| R2 N2 / Patrik Key: text "visible on the first frame", word-by-word motion | V9: moving captions plus a complex overlay plus 2 people in frame 0 = overload. | Frame 0: one static text line (the promise) and one subject. Animated captions start after ~1 s. |
| Round 1/2: "retention is the main signal" | V1: the swipe/stayed ratio matters as much as AVD; a longer AVD with a low stayed-to-watch still flopped. Confirms R2 N27 (engagement and trend). | Report both numbers on every Short. |
| R2 N12 benchmark "~70% at 30 s" | V4: ≥40% lost at 0:30 = broken promise (so 60% is the alarm line). | Use 70% as the target, 60% as the alarm. |

## 6. Open questions

1. No source gave a measured before/after number for a re-edited opening (W4 is qualitative; the Skool post had none). We need our own A/B: YouTube's 3-cut test or IG Trial Reels, changing only the first 3 s.
2. There is no official Instagram skip-rate benchmark; "<30%" is unsourced. We need our own baseline from the first 20 OFFSTAGE reels.
3. The B2B podcast-clip examples are thin: only the Hormozi business-call clip (V9) and Jay Clouse (V5). Round 4 should target podcast-clip teardowns (Q6 Media and Clip the Recording style) and LinkedIn video retention.
4. The 65% / 75% / 50% 3-second thresholds (V7) are unsourced. Don't use them in docs.
5. Topic 3 still lacks Instagram-specific graph teardowns by credible creators (the two IG retention videos found were already read by other agents: 6u4MGM_KZ5I, a5q4MeCxRUA).
6. Remaining unread candidates, for the next agent: Daniel Bitton "Shorts script… expert critique" vgq14_IqdYM; Tyler Tometich hooks cg8sb64lE8k; "I Made 3,238 Reels" 60eaURKkdBk; "the ONLY way to BEAT the Instagram algorithm in 2026" 91CPPZmiPpk; Clip the Recording "Why 90% of Podcast Clips Flop" QftgEJcRUMc; Riverside "Video Podcast Intro That Keeps Viewers Hooked" OiJP7K-l_g8; Chris Goor "This Scripting Mistake Makes Your Shorts Easy To Scroll Past" ix7t6dHb5_Q; Jay Clouse × Jenny Hoyos As7abwNhG7Y.
