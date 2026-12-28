# INSTAGRAM: what is different here (digest for the Instagram team)

Read this first if you work on Instagram. It sums up our research in plain words; the detail and evidence sit in the source files. The live team rules are in `03_Instagram/rules/` (PLAYBOOK, PLATFORM_FACTS, COMPLIANCE_BLOCKLIST); where this digest and those rules differ, the team rules win until the owner approves a change.

Account context (D-27): read the account's profile (`accounts/<a>/config.json`: niche, niche pack, audience regions, language, timezone) and apply only what fits it. The notes below were researched for the example account OFFSTAGE (examples/accounts/offstage: B2B iGaming interview podcast; audience in EU/UK, LatAm and North America. Not India: ignore India-specific timing, language and market tactics in the sources.)

Evidence tags: **[Official]** platform statement or help page · **[Verified]** checked against an official page in `research/cross_platform/V_verification.md` (number given) · **[Data]** third-party study of many posts · **[Creator]** creator or agency test or report · **[Opinion]**.

Source keys (under `../research/`): IG1 = `instagram/IG1_craft.md` · IG2 = `instagram/IG2_growth_distribution.md` · RIG = `instagram/R2_ig_b2b_india.md` · V = `cross_platform/V_verification.md` · RP = `cross_platform/R2_repurpose_production.md` · F1 = `facebook/F1_algorithm_policy.md`.

---

## 1. How reach works
- Recommendations favour fresh posts: Meta says over half of recommended content is under a day old, and most views arrive in the first 3 days. Post steadily; old posts stop earning. [Official, via earnings call; not re-checked, V "Still open" 10] (IG2 N1)
- Meta's AI reads each reel's topic and tone from speech, on-screen text and objects in frame, and matches it to an audience. Unclear words or consumer-gambling visuals pull the wrong audience. [Official mechanism + Creator cases] (IG2 N2; IG1 N10)
- Holding viewers past about 5-13 s predicts a breakout better than skip rate. Compare skip rate with our own median, not a fixed number. [Creator, with numbers] (IG2 N4; IG1 N2, N3)
- Shares (sends) matter: about 1% share rate is the floor, 2% good, 3%+ a winner worth a series. [Creator] (IG2 N5)
- Instagram weighs watch time less than some rivals (head of Instagram, as cited). [Creator citing Official] (IG2 N6)
- "Your Algorithm" lets users steer their feed by topic, so staying in one niche matters. [Official feature] (IG2 N21)
- Scheduled reels get the same distribution as manual ones. [Official, via Metricool] (IG2 §5)

## 2. Length
- Default reel 30-60 s, target 45-60 s; 60-90 s only for a strong story; 90-180 s only as a test; never over 180 s (RR-87, CL-55). Studies disagree: one large study finds 45-60 s best for engagement, others find 90 s+ reels reach more. [Data + Creator] (IG2 N6; IG1 N5)
- Clip length rules for interviews: `../clips/CLIP_RULES.md` CL-55.
- "Features" (long horizontal video up to 90 min, aimed at podcasts) is a small test with US and some Brazil creators since 26 Oct 2026. [Verified, V #15] The claim that up to 8 reels can link to one Feature is not documented. [V #15] (IG2 N7; RIG N26)

## 3. Hooks and first frame
- Open with the topic or the guest's claim, never the brand: a test showed brand-first reels underperforming the same reel opened on the topic. [Creator, with numbers] (IG2 N3)
- Say and show the B2B frame in the first 5 s (payments, licensing, compliance, operators). Spell out acronyms. No casino props, slot screens or betting apps in frame. [Opinion based on Official mechanism] (IG1 N10; IG2 N2)
- Spoken hook and text hook: same idea, different words. [Creator] (IG1 N7)
- On-screen text stays up long enough to read. The claim that Instagram demotes "flashing text" is NOT found in any official source; keep it as our craft rule only. [V #16] (IG1 N8)
- Hook patterns: `../hooks/HOOK_BANK.md`.

## 4. Captions, keywords and SEO
- Caption line 1 states the topic and keyword as a plain statement; "read below" style lines tell the system nothing. Reel captions about 125-400 characters. [Creator; length data is a small study] (IG2 N14)
- Never ask for likes. Ask for one of: a comment (a real question), a save or a send. Asking for likes reduced likes in one study. [Data] (IG2 N14)
- The name field and username are searchable in Instagram; the bio is not, but Google and AI tools read it. Use plain buyer words, not insider jargon. [Opinion + creator case] (IG2 N15)
- Say the keyword out loud in the reel; speech is read. Google Search Console now reports on Instagram profiles. [Creator + Official feature] (RIG N8, N9)
- Burned-in subtitle style: 1-3 words per chunk, one highlighted keyword, brand font, kept out of the UI zone. [Opinion] (IG1 N16; CLIP_RULES CL-44 to CL-46)
- Text safe zone on 1080x1920: roughly x 65-1015, y 270-1248 (Meta's ads guide, applied to organic). [Verified for ads, V #17]

## 5. Hashtags
- Hashtags give context, not reach; one study found posts with hashtags got about 31% fewer views. [Data] (IG1 §3; IG2 V9 and §3)
- Our sources disagree on the cap: IG1 confirms a 0-2 rule, IG2 and RIG keep a 5-tag maximum. Use 0-3 as the working range until the team rule (PLAYBOOK) is updated. (IG1 §3; IG2 §3; RIG §3)

## 6. Mentions, tags and Collabs
- Tag everyone who appears or is named (guest, guest's company, event), and only them, with permission. One study found tagging lifted reach a lot for small accounts. Up to 20 tags per post. [Data + Official limit] (IG2 N13)
- Collabs: up to 5 collaborators on feed posts, carousels and reels (not Stories), and they can be added after publishing. So: publish on schedule, then the owner sends the Collab invite in the app the same day. [Official features, via vendors] (IG2 N13)
- Guest collab kit: ready to accept, flattering, no homework for the guest. Guest approves clips first (CLIP_RULES CL-49). [Creator] (RIG N3)

## 7. Trial Reels and testing
- Trial Reels unlock at 200 followers for a public professional account that is eligible for recommendations (1,000 is the personal-account figure). Trials go to non-followers, are ranked separately and don't affect normal reels; insights come within 24 h. [Verified, V #12]
- Each trial must be new footage: a different opening shot or spoken hook, plus new text. Instagram's head said text-only changes are read as the same video, and its Help says re-shared content may get limited reach. [Official + Verified, V #12] (IG2 N8)
- No official daily or 30-day trial cap is published; the reported caps are unconfirmed. Follow the in-app counter. [V #18]
- Use trials to test 2-3 variants of the week's best moment before the main post. [Creator] (RP A2)

## 8. Timing and cadence
- Big studies disagree on best times; all agree weekdays beat weekends and the middle of the night is dead. Post 30-60 min before the audience is usually online (attributed to Mosseri via Buffer). [Data + Creator] (IG2 N16)
- For the brand's markets, test two weekday slots in the audience's local time: an EU/UK morning-to-midday slot and a slot that is EU late afternoon / Americas morning (roughly 13:00-16:00 UTC). The India-time-based defaults in IG2 N16 were written with India in mind; drop the India part. Alternate slots for 2 weeks and keep the one with more reach and sends per reach. [Opinion, derived] (IG2 N16; see also `youtube/A2_growth.md` §4 for a UTC window)
- Cadence: a steady main grid (current team rule about 3 reels plus 1 carousel a week), extra volume through trial reels, each approved by the owner. [Creator] (IG2 N17)
- Judge a post at 24 h, 72 h and 7 days. [Creator, Official freshness] (IG2 N1)

## 9. What to measure (in order)
1. Follows per post (and follows per 1,000 views).
2. Share rate (shares ÷ views); sends per reach once Insights shows it.
3. % still watching at 10 s.
4. Skip rate against our own median.
5. Average watch time against the length benchmark.
6. Saves.
A "breakout" is 2x our median views. Insights now shows skip, share, like, save, repost and comment rates; the API added reposts, shares and saved counts (22 Apr 2026). [Creator + Official] (IG2 N4, N19)
- Also judge by who watched: a few right viewers beat many wrong ones (RIG N16; library rows 299-301).

## 10. Verified facts vs creator claims (quick table)
| Claim | Status | Where |
|---|---|---|
| Trial Reels from 200 followers (professional, public, recommendable) | Confirmed | V #12 |
| Trial Reels daily/monthly cap | Not found officially | V #18 |
| Features (90 min horizontal) testing since 26 Oct 2026 | Confirmed (announced by head of Instagram) | V #15 |
| "Up to 8 linked reels" per Feature | Not found | V #15 |
| Reel series-linking removed 28 Oct 2026 | Trade press only | V #14 |
| "Flashing text" is demoted | Not found; craft rule only | V #16 |
| Ad safe zone (14% top, 35% bottom, 6% sides) | Official for ads | V #17 |
| Clickable links in posts/reels only with paid Meta One (8/16/24 a month) | Confirmed; earlier "10 a month for Meta Verified" was wrong | V #19 |
| Unlabelled realistic AI is not recommended; labels cost no reach | Partly (company statement via press) | V #28 |
| Hashtags cut views about 31% | Data study, not official | IG1 §3 |
| Brand-first openings underperform | Creator test | IG2 N3 |

## 11. API and automation limits
- Publishing API (reels): MOV/MP4, H.264 or HEVC, 23-60 fps, max width 1920, 9:16 recommended, video bitrate max 25 Mbps VBR, AAC 48 kHz, 3 s to 15 min, max 300 MB; 400 containers per 24 h. [Verified, V #13]
- Export bitrate conflict: IG1 suggests about 30 Mbps, above the API maximum. For API-published reels use 20-24 Mbps; 30 Mbps only for owner uploads through the app or Edits. [V #13] (IG1 N15)
- Posts per 24 h by API: Meta's own doc says 100 in one place and 50 in another. Read `content_publishing_limit` live. [V #13]
- Collabs can't be set by our scheduler; the owner adds them in the app after publishing. (IG2 N13)
- Buffer's API can publish reels, posts and stories to professional accounts; personal accounts only get reminders. Free plan: 600 requests a day. [Verified, V #27]
- We do not use Buffer: every scheduled post on every platform goes through our self-hosted Postiz (owner decision D-20, 25 Dec 2026; `03_Instagram/tools/postiz_publish.py`, `INSTALL_GUIDE.md`). The Buffer line above is kept as research.
- Clickable links: none in posts/reels without a paid Meta One plan, which may not be offered to gambling-category accounts. Stay on link-in-bio and DMs. [V #19]
- Comment-to-DM automation works today but Instagram's head called it a hack; use one keyword per post, on at most 1 in 3 posts, with an honest "automated" line and a human answering. [Official view + Creator] (IG2 N9)
- Scheduled and API posts may not get the Edits "optimised upload" path; compare one API reel with one Edits upload (unverified). (IG1 N15)

## 12. Things NOT to do
- No the brand logo or intro sting in the first 3 s. (IG2 N3)
- No consumer-gambling words ("bet", "jackpot", "odds"), casino props, slot or betting-app screens; gambling content can be limited for non-followers. (IG1 N10; IG2 N2; `03_Instagram/rules/COMPLIANCE_BLOCKLIST.json`)
- No visible watermark or end card from another editing app; Instagram's head said such posts get less distribution. [Official] (IG1 N15)
- No text-only trial variants, no reposting exact duplicates as trials. (IG2 N8; V #12)
- No asking for likes; no engagement bait. (IG2 N14)
- No third-party clips (conference panels, other shows). Our own footage only. (CLIP_RULES CL-52)
- No unlabelled realistic AI visuals or voices. (V #28)
- No relying on the old reel series-linking tool. (V #14)
- No India-market tactics (Hindi dubbing tests, India-time-first slots) for the brand's main account.
- No change to `03_Instagram/` from this digest without the owner's yes.

## Change log
- 24 Dec 2026: created from IG1, IG2, RIG, V, RP.
