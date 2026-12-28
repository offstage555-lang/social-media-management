# YOUTUBE: what is different here (digest for a future YouTube team)

Read this first if you build or run the YouTube team (`04_YouTube/`, not built yet; no work there without the owner's yes). It sums up our research in plain words; the detail sits in the source files.

Account context (D-27): read the account's profile (`accounts/<a>/config.json`: niche, niche pack, audience regions, language, timezone) and apply only what fits it. The notes below were researched for the example account OFFSTAGE (examples/accounts/offstage: B2B iGaming interview podcast; audience in EU/UK, LatAm and North America. Not India: ignore India-specific timing and market tactics in the sources (and keep India-facing content regulation-only, V #26).)

Evidence tags: **[Official]** YouTube staff, help pages or blog · **[Verified]** checked in `research/cross_platform/V_verification.md` (number given) · **[Data]** third-party study · **[Creator]** creator or agency test/report · **[Opinion]**.

Source keys (under `../research/`): A1 = `youtube/A1_algorithm.md` · A2 = `youtube/A2_growth.md` · A3 = `youtube/A3_packaging_seo.md` · A4 = `youtube/A4_podcast_b2b.md` · RYP = `youtube/R2_yt_packaging_b2b.md` · YSE = `youtube/R2_yt_shorts_editing.md` · V = `cross_platform/V_verification.md` · RP = `cross_platform/R2_repurpose_production.md`.

---

## 1. How reach works (mostly official)
- Recommendations are built per viewer when they open the app, from their history, time and device. Subscriber count is not a gate. [Official] (A1 F1; A2 F1)
- No single metric decides reach: CTR, watch time (absolute and relative), likes, dislikes, comments, "not interested" and satisfaction surveys all count, weighted by surface. Watch time counts more on TV and for podcast-type content. Turning comments or ads off is not penalised. [Official] (A1 F2)
- The "tested on subscribers first" idea is a myth: new uploads reach non-subscribers within the first hour. [Official] (A1 F4)
- Most subscriber viewing happens in Suggested on other watch pages, so build binge paths (playlists, end screens, series). [Official] (A1 F5)
- New channels get exploration traffic matched by topic; say the topic clearly in the first minute, title and description. [Official] (A1 F6)
- Discovery is moving to language matching (Ask YouTube, custom feeds, LLM-based recommendations) that reads what is said and shown. Answer-dense expert talk suits it. [Official] (A1 F17)
- No penalty for upload gaps and no channel-wide quality score; a dip after a break is audience drift. [Official] (A1 F18)
- Shorts are judged on "viewed vs swiped away" in a feed; they don't hurt long-form, and the system tells Shorts-only and long-form-only viewers apart. [Official] (A1 F11)
- Original Shorts are pushed; reach is cut for channels that mostly re-upload others' clips without real change (Oct 2026). Clipping our own show is fine. [Official, quoted by vidIQ] (YSE N1)

## 2. Length
- Long-form: no target length; make the whole episode worth the time and cut dead air. Longer, TV-friendly videos are winning; get to the point in about 15 s. [Official + Creator] (A1 F2; A2 F6)
- Medium clips 6-15 min, published from day 4, chosen from comments and the "most replayed" curve. [Creator] (A4 §4; RP A1)
- Shorts up to 3 minutes [Official]; default 35-60 s, up to 90-120 s only for a full story with a payoff. Shorts over 60 s can't use third-party music. [Official + Creator] (A1 F12; YSE N16; A3 R24-R25)
- Clip rules: `../clips/CLIP_RULES.md` CL-56, CL-57.

## 3. Packaging: titles, thumbnails, intro
- Packaging is title + thumbnail + intro together. Home autoplays on hover, so the intro must confirm the thumbnail's promise at once. [Official] (A1 F7)
- Interview titles lead with the problem or the guest's credential, not the guest's name or an episode number (unless the guest is famous). Aim for 60 characters or fewer (hard limit 100). [Creator + Official limit] (A4 F2; A3 R1-R5)
- Question titles: one 2026 data set puts titles ending in a question below average; round 1 had recommended them. Prefer statements. [Data] (RYP §4 item 1)
- Thumbnails: face(s) plus very few words on a plain background; 2026 sources tighten the text to 3 words or fewer (1-2 preferred), sharing no 3-word run with the title. 16:9, at least 1280x720. [Creator + Official specs] (A4 F3; A3 R7-R9; RYP §4 item 2)
- Cold open: 45 s or less, guest speaking by 0:10, no "welcome back", no subscribe ask and no sponsor read in the first minute; the whole intro under 75 s. [Creator] (A3 R21-R22; RP C28)
- Long-form hook patterns and cold-open types: `../hooks/HOOK_BANK.md` (HK-08 to HK-10).

## 4. Descriptions, chapters, SEO
- Description line 1: main keyword, guest name and credential. Max 5,000 characters. [Official limit + Creator] (A3 R12-R13)
- Chapters: first at 00:00, at least 3, ascending, each 10 s or more. Use keyword-clear labels, never "Intro" or "Part 2". No chapters show if the channel has an active strike or content may be unsuitable for some viewers. [Official] (A1 F14; A3 R14-R15)
- The main search phrase is spoken in the first 30 s. [Creator] (A3 R20)
- Tags play a minimal role (mainly misspellings). [Official] (A3 §8)
- Upload a corrected caption file for every video; regulator and company names must be right. [Creator] (YSE N13; A3 R29)
- Auto-dubbing exists in 27 languages; expressive speech in 8 including Spanish and Portuguese. Dubbed tracks average about 75% of the original's watch duration, but totals rise. Pilot Spanish and Portuguese for LatAm only where speakers don't overlap. [Official] (A1 F15)

## 5. Hashtags
- The top 3 description hashtags show above the title; more than 60 means all are ignored; misleading tags risk removal. Use 2-3 precise ones at the end of the description, none in the title. [Official] (A1 F14; A3 R16)
- **Host's name (D-25 via the profile, PLAYBOOK §6a).** Every long video and Short that a host from the profile hosts or appears in carries the host's name keywords (example account: "Harsh Raj Pandey", "Harsh Pandey", "Harsh") in the description (line 1-2 with the guest's name, natural) and in the video tags, plus #HarshRajPandey #HarshPandey in the description hashtags (they count in YouTube's top-3 display, so put the topic tag first). Goal: his LinkedIn and the channel rank for his name. [Owner rule]

## 6. Mentions and Collabs
- Collabs: up to 10 collaborators per video; the video shows in every collaborator's Subscriptions feed and audiences. YouTube's own study: about 25-30% first-week uplift. Invite the guest's (or their company's) channel on each episode. [Official] (A1 F16; A4 §7 item 2)
- An @mention does not push a video to the mentioned channel's fans. Put @handles only in the description. [Official] (A3 §8, R19)

## 7. Podcast features
- A YouTube podcast is a playlist: badge, youtube.com/podcasts listing, YouTube Music listening, podcast recommendations; audio by RSS or upload. Shorts are not part of the Music podcast. [Official] (A1 F13)
- "Shows" (seasons, Continue-watching slots) and Shorts Series are YPP-only at launch. Use playlists now. [Official] (A1 F13; YSE N17)
- Keep one channel; don't split off a clips channel at this stage. [Creator] (A4 F6)

## 8. Timing and cadence
- Upload time matters little to the algorithm; it mainly changes early subscriber traffic. [Official] (A2 §4)
- A daytime window across EU, UK and the Americas is roughly 13:00-15:00 UTC (EU afternoon, Brazil morning, Mexico early morning). Start long-form tests there; after 8-12 uploads use Studio's "when your viewers are on YouTube" heat map. [Opinion, derived] (A2 §4)
- Leave 1-2 days between long uploads; keep a fixed weekly slot for the team's sake. [Creator] (A2 §4)
- Shorts at about 25-40% of uploads by count; above about 55% long-form suffers (creator data). [Creator] (YSE N3)
- Review an episode at 7, 28 and 90 days; long episodes are often watched later on TV. [Official] (A1 F4)

## 9. What to measure
- Long-form: CTR and average view duration against our own similar videos (no industry benchmarks); Subscriptions-feed CTR/AVD as the clean content test (about 10% CTR there is normal); retention at 30 s; traffic sources; returning viewers; device (TV share). [Official] (A1 F3; A2 §5)
- Shorts: viewed-rate (target 70%+), average % viewed (80%+), engaged views, subscribers per 1,000 engaged views, related-video clicks. A Short below 70% viewed but above 95% viewed-duration has a hook problem only. [Creator] (YSE N2, N5)
- Report engaged views, not public views: since 24 Aug 2026 public views count from the first frame (incl. hover autoplay); before/after numbers aren't comparable. Use "unique reach" in sponsor decks. [Official] (A1 F19; YSE N19)
- Business outcome first: leads, guest requests, partnerships, logged weekly. A niche B2B channel has small view ceilings. [Creator] (A4 F7; A2 §5)

## 10. Testing
- Test & Compare: up to 3 title/thumbnail variants, picked by watch-time share (not CTR); a few days to 2 weeks; desktop only. Not for Shorts, made-for-kids, private or age-restricted videos. Changing the title mid-test stops it. [Official] (A1 F8)
- Small channels often get "Inconclusive": test big differences, not tweaks, and avoid testing at launch with little traffic (library row 465). [Creator] (A1 F8; A2)
- Made On YouTube 2026 added dynamic thumbnails, video A/B tests (alternative cuts, e.g. two hooks) and pre-publish AI feedback; check availability on our channel. [Official] (A1 F9; YSE N18)
- Never delete and re-upload a Short that flopped; it may be treated as spam. [Official] (A1 F11)

## 11. Verified facts vs creator claims
| Claim | Status | Where |
|---|---|---|
| YPP from 1 Feb 2027: 8,000 watch hours/365 days or 20M Shorts views/90 days; current members must accept new terms by 31 Jan 2027 | Confirmed | V #1 |
| Current YPP entry (to 31 Jan 2027): 1,000 subs + 4,000 h or 10M Shorts views/90 days | Confirmed | V #3 |
| Fan-funding thresholds unchanged (exact figures not published) | Partly | V #2 |
| Gambling policy widened Nov 2025 (digital items of real value count; social casino 18+) | Partly (official text; dates and "skins/NFTs" wording from press) | V #4 |
| Online gambling content age-restricted even for certified sites; no links to uncertified sites | Confirmed | V #5 |
| Google-certified countries list (India, Chile, Malta not listed for online gambling; Brazil only for lotteries, horse racing, DFS) | Confirmed; recheck quarterly | V #6 |
| Data API upload = 1,600 units, about 5 uploads/day | WRONG (outdated): uploads now have their own bucket, 100/day | V #7 |
| Collab uplift 25-30% | Official study | A1 F16 |
| "Tags drive discovery", "subscribers test first", "breaks are punished" | Myths per YouTube | A2 §7; A3 §8 |

## 12. API and automation limits
- Data API default 10,000 units/day; uploads (`videos.insert`) now 1 unit in a separate bucket of 100 uploads/day per project; `search.list` has its own 100 calls/day; `thumbnails.set` and `videos.update` 50 units each; most list calls 1 unit. [Verified, V #7]
- Before the first API upload, check the Google Cloud project's audit status and test with one unlisted upload (the old "unaudited uploads go private" rule is no longer on the page). [V "Still open" 4]
- Buffer's API can publish to YouTube (title 100 characters, description 5,000). [Verified, V #27]
- We do not use Buffer: every scheduled post on every platform goes through our self-hosted Postiz (owner decision D-20, 25 Dec 2026; `03_Instagram/tools/postiz_publish.py`, `INSTALL_GUIDE.md`). The Buffer line above is kept as research.
- Test & Compare and Research tab are Studio (desktop) features; there is no API for them in our notes. (A1 F8, F10)

## 13. Things NOT to do
- No links, logos-as-promotion, QR codes or spoken calls to uncertified gambling sites; no "guaranteed returns" language; no gameplay or casino lobby footage; no casino imagery as the main thumbnail visual. Run the A1 §3B policy checklist before every upload. [Official] (A1 F20, §3B; A4 §5)
- Decide age-restriction risk before upload: an 18+ video loses signed-out viewers, most recommendations and A/B testing. (A1 §3B item 5; V #5)
- Tick "includes paid promotion" for any sponsored or supplier-paid episode; never put an operator affiliate link in a description. (A4 §5 item 5)
- No AI avatar or AI persona presenting legal, finance or regulatory topics; no mass-produced near-identical Shorts. (A1 §3B item 9)
- No third-party clips (other shows, conference panels, news) even with credit. (YSE N1)
- No AI-generated b-roll or synthetic camera angles in interviews. (YSE N8, N10)
- Don't plan revenue around YPP or AdSense. (A4 F17; V #1)
- Don't judge a Short by its effect on episode views; most Shorts viewers never click through. (YSE N2)
- Always "Not made for kids". (A1 §3B item 11)

## Change log
- 24 Dec 2026: created from A1-A4, RYP, YSE, V, RP.
- 25 Dec 2026: host's name keywords and hashtags (owner rule, PLAYBOOK §6a).
