# FACEBOOK: what is different here (digest for a future Facebook team)

Read this first if you build or run the Facebook team (`05_Facebook/`, built with the owner's yes on 29 Dec 2026, D-34; its rules: `05_Facebook/rules/`). It sums up our research in plain words; the detail sits in the source files.

Account context (D-27): read the account's profile (`accounts/<a>/config.json`: niche, niche pack, audience regions, language, timezone) and apply only what fits it. The notes below were researched for the example account OFFSTAGE (examples/accounts/offstage: B2B iGaming interview podcast; audience in EU/UK, LatAm and North America. Not India: the sources discuss India payouts, Hindi dubbing and India-time slots; skip those for the example account.)

Evidence tags: **[Official]** Meta newsroom, help, developer docs or earnings calls · **[Verified]** checked in `research/cross_platform/V_verification.md` (number given) · **[Data]** third-party study · **[Creator]** creator or agency test/report · **[Opinion]**.

Source keys (under `../research/`): F1 = `facebook/F1_algorithm_policy.md` · F2 = `facebook/F2_growth_distribution.md` · F3 = `facebook/F3_craft_captions_seo.md` · FBR = `facebook/R2_fb_deeper.md` · V = `cross_platform/V_verification.md` · RP = `cross_platform/R2_repurpose_production.md`.

---

## 1. How reach works
- Recommendations are most of the reach: in US Feed views, about 37% came from unconnected (recommended) sources versus about 15% from followed Pages (Q2 2026). Followers matter less than on Instagram. [Official] (F1 F1, §3)
- Since Oct 2026 an AI retrieval model reads what a post is about and can recommend it before it has engagement. Make the topic machine-readable in caption line 1, on-screen text and the spoken opening. [Official] (F1 F1)
- Reels ranking predicts full-screen taps, watches over 10 s, completion, watch time, shares to WhatsApp, follows and later time on Reels; a 1-5 "matches your interests" survey also feeds ranking (Jan 2026). Likes count for less. [Official] (F1 F2)
- Originality is the main gate for reach and earnings: re-uploads, small edits (borders, speed, caption overlays) and reaction videos are pushed down; repeat offenders become non-recommendable. Meta fingerprints videos and credits the first uploader. [Official] (F1 F3; F2; F3 W5)
- Niche consistency helps; users can steer their feed by topic ("Your Algorithm", Oct 2026). Keep about three topic buckets (payments, licensing/regulation, market deep-dives). [Official feature + Opinion] (F1 F7)
- Shares and replies in the first hours matter; reply during the first 2 hours. [Creator + Official in part] (F1 F12)
- Facebook's audience is older and more professional than Instagram's; LatAm is strong. Plain, explanatory tone. (F1 §3)

## 2. Formats and length
- Every video is a Reel, with no length limit (since mid-2025). Reels over 1 min are a quarter of Reels from larger creators but over half of watch time. [Official] (F1 F6)
- Sources disagree on clip length: F3's checker rule says 15-45 s (target 20-35); F1 says test 30-60 s hooks, 90 s-3 min explainer cuts and full episodes. Start with F3's short default and run F1's three-length test. (F3 §3 V-2; F1 F6)
- Wide footage goes in a 4:5 canvas with a headline band. [Creator] (F3 §3 V-3)
- Text posts, photo albums and images still engage well on Pages; link posts engage least. Mix quote cards, albums and short text takes with Reels. [Data] (F1 F11)
- A 3-5 min "expertise video" boosted to people who watched 25%+ is described as a cheap B2B lead engine (paid; see section 12 policy). [Creator] (FBR N12)

## 3. Hooks
- Topic clear within 2 s; no greeting or logo intro. On-screen text hook from frame 1, at most 8 words, same message as the spoken hook. [Creator] (F3 §3 V-4, V-5)
- A broad clickbait hook that pulls the wrong viewers earns low survey scores. Keep it about one niche topic. [Official mechanism] (F1 F2)
- Hook patterns: `../hooks/HOOK_BANK.md` (FB column).

## 4. Captions and SEO
- Line 1: complete hook in 125 characters or fewer, containing the search phrase. Reel/album captions 30-60 words; text or image posts under 30 words. Story-style longer captions are fine when keyword-first. [Creator / house checker rules] (F3 §3 C-1 to C-3; F1 §3)
- At most one open, specific question; no engagement bait (see section 12). (F3 §3 C-6, C-7)
- AI Mode in Facebook search (Jun 2026) answers from public content like Groups and Reels: write some posts as clear, fact-dense answers to real questions. [Verified, V #10] The claim that "Facebook Answers" pages are indexed in Google is NOT confirmed; don't build a plan on it. [V #10] (F1 F9; FBR N17)
- Page fields: category "Podcast" (or Media/News company), "iGaming" in name or about, search-engine linking on. [Creator] (F3 §3 S-1; F1 F17)
- Alt text on every image, 1-2 sentences. (F3 §3 A-1)
- Burned-in captions on the whole video, 1 line, about 5 words max, below the face. (F3 §3 V-6; CLIP_RULES CL-44)

## 5. Hashtags
- They help a little with classification and search; no credible source shows a reach lift. Use 0-3 (hard max 4), CamelCase, at the end, never gambling tags. [Opinion] (F1 F8; F3 §3 H-1)

## 6. Mentions, tags and Collabs
- @mention Pages by name (pick from the list); at most 3, only people or brands in the content. Through the API only Pages can be mentioned, not personal profiles. [Official + Creator] (F3 §3 M-1, §5)
- Collab posts: invite the guest's or partner's Page as collaborator; after they accept, one post shows on both Pages with combined views. This is the duplicate-safe way to share an episode; never upload the same file on both Pages. [Creator UI walkthrough] (FBR N15; F3 §3 M-2)
- Reels API allows 10 collaborator invites per Page per 24 h. [Verified, V #11]

## 7. Links
- Link posts got about 1% of US Feed views and the lowest engagement rate. [Official reach data] (F1 F4)
- Free Pages: assume about 2 external links a month, and links in the Page's own comments count. The free number comes from in-app notices reported by press, not from Meta's help page. [Partly verified, V #8; comment links confirmed, V #9]
- Paid Meta One plans: Essential 16, Advanced 24, Expert 48, Max unlimited Facebook link posts/reels/comments a month. Meta says business plans are not offered to certain categories of Pages, so a gambling-industry Page may not be able to buy one. [Verified, V #8]
- Links to Meta apps (Instagram, WhatsApp, Facebook Events and Groups), ads and catalog links are exempt. [V #9]
- Other routes: the Page action button, a pinned Featured post, Story links, Meta Business Suite comment-to-DM automation, a short spoken URL. (F1 F4)

## 8. Crossposting and reposts
- Crossposting our own Instagram Reels to Facebook is safe and encouraged; IG crossposts count for monetisation. Default: post on IG with "Share to Facebook" on, plus Facebook-native versions for long cuts and text/photo posts. Adapt captions (longer, keyword-first, Facebook @mentions). [Official + Creator] (F1 F10; FBR N4)
- Conflict on reposting: FBR N5 says reposting the top 5-10% after 30-90 days works; F3 warns that Facebook demotes duplicate files. Our rule: re-cut (new opening, new caption), never upload the identical file again. (FBR N5; F3 §6)
- Never post the identical clip on a second brand-owned Page. (FBR N4)

## 9. Timing and cadence
- Studies disagree; weekday mornings in the audience's local time do well, Saturday is weakest, and timing matters less than fit. [Data + Creator] (F2 §4)
- Starting slots (4-week test, audience local time): EU/UK Tue-Thu about 08:00-10:00; LatAm Tue-Thu about 08:00-10:00 BRT; for North America, test weekday mornings Eastern. Skip the India-first slot in F2. Avoid Saturday. Then use the Page's own "audience active" data. [Opinion, derived] (F2 §4)
- Cadence for a B2B Page: about 5 feed posts a week (2 Reels, 2 text or postcard posts, 1 image/album), Stories on 3-5 days; at least 2 h between posts; raise to 1-2 a day only if views per post hold. No direct calls to action in the first 8-12 weeks. [Creator] (F2 §4; FBR N19)
- 70% educational, 20% engagement, 10% direct asks. [Opinion] (F2 §4)

## 10. What to measure
- Non-follower views and shares more than follower count. [Official reach mix] (F1 §3)
- Dashboard metrics: views, viewers, 3-second views, followers vs non-followers, net follows, watch time. In the API, `impressions` became `views`; reach becomes `*_total_media_view_unique`; paid/organic/viral splits and unique video views were removed (v25, 2026). [Official] (F1 §4)
- Weekly Page status check (recommendation and monetisation health). [Official tool] (F1 §5 item 10)
- Testing: native video upload has cover tests and caption A/B (up to 4 versions); run 2 covers and 2-3 first-line variants and log the winner type. Trial Reels exist for Professional-Mode profiles (Oct 2026), not confirmed for Pages. [Creator] (FBR N3, N11)
- Review on a 28-day cycle; judge topics by competitor outliers first. [Creator] (FBR N16)

## 11. Verified facts vs creator claims
| Claim | Status | Where |
|---|---|---|
| Free Pages get about 2 external links a month | Partly: press/in-app only, not on Meta's help page | V #8 |
| Comment links count toward the link allowance | Confirmed (current Meta One page); Dec 2025 "not affected" is outdated | V #9 |
| Meta One link allowances 16/24/48/unlimited; not for "certain categories" | Confirmed | V #8 |
| Round 1 "$49 = 8 links" | Wrong pairing (8 is Instagram's Advanced figure) | V #8, disagreement 3 |
| Reels API: 3-90 s, 9:16, 1080x1920 recommended, 24-60 fps, 30 API Reels per 24 h, Pages only | Confirmed | V #11 |
| Facebook Answers pages indexed in Google | Not found (single SEO source) | V #10 |
| Unlabelled realistic AI loses recommendations; labels cost no reach | Partly (company statement via press) | V #28 |
| Facebook Trial Reels for Pages | Not re-checked | V "Still open" 10; FBR N3 |
| "Hashtags boost reach", "Meta Verified gives reach", "first-comment link is safe" | Myths | F1 §6; F3 §6 |

## 12. API and automation limits
- Reels publishing: `/{page-id}/video_reels` (start, upload, finish), 3-90 s, 30 API Reels per rolling 24 h per Page, Pages only, public only, copyright check on upload; a Reel posted as a Page story max 60 s. Full episodes over 90 s can't go through the Reels API: upload in Meta Business Suite or test the regular video endpoint. [Verified, V #11]
- Page posts: `POST /{page-id}/feed`; schedule 10 min to **30 days** ahead for /feed: Meta's page/feed reference says 75 days but the Pages API posts guide says 30, so we use the strict 30 (FF-01; read 30 Dec 2026); Page videos (/videos) allow up to 6 months; an app can only edit posts it created. Permissions include `pages_manage_posts`, `pages_read_engagement`, `publish_video`. Rate limit: 4,800 x engaged users per 24 h. [Official] (F1 §4)
- Buffer's API can publish to Facebook Pages (5,000-character limit). [Verified, V #27]
- We do not use Buffer: every scheduled post on every platform goes through our self-hosted Postiz (owner decision D-20, 25 Dec 2026; `03_Instagram/tools/postiz_publish.py`, `INSTALL_GUIDE.md`). The Buffer line above is kept as research.
- Use only the official Graph API or Meta Business Suite (its free inbox automations replace third-party bots). No anti-detect browsers, bought accounts, mass Group posting or automated link replies; keep admin logins few and consistent, with 2FA. [Official + Creator] (F1 §5 item 8; FBR N7)
- Meta's own AI tools connect through the API and fit an AI team (FBR N8). Monetisation "invite unlock" tools are scams (FBR N9).

## 13. Things NOT to do
- No engagement bait ("comment YES", "share if you agree", "tag a friend", "watch till the end"). [Official] (F1 F5, §5 item 6)
- No third-party footage, foreign watermarks or identical re-uploads; an end card doesn't make a clip original. [Official] (F1 F3; F3 §6)
- No odds, bonus codes, "play now" calls, promo-style casino screenshots or affiliate links; present the Page as B2B media, not a gambling brand. Organic real-money gambling promotion is adults-only. [Official] (F1 §5 items 1, 9; F1 F17)
- No ads or boosts that touch gambling without Meta's written permission and licences; boost only pure B2B content, and get legal review first. [Official] (F1 §5 items 2-3, 11)
- No first-comment links as a workaround. (V #9)
- No copying LatAm payout-farming tactics (dark pages posting many AI clips a day, paid engagement). [Creator] (FBR N18)
- No unlabelled realistic AI visuals or voices (incl. dubbed guest voices beyond Meta's own label). (F1 F14; V #28)
- No buying Meta Verified/Meta One for reach. (F1 F15)

## Change log
- 24 Dec 2026: created from F1, F2, F3, FBR, V.
- 30 Dec 2026: Page post scheduling for /feed is 10 min to 30 days (strict reading: the /feed reference says 75, the Pages API guide 30; /videos 6 months); the Facebook team is built (D-34): its dated facts are `05_Facebook/rules/PLATFORM_FACTS.md` (FF-01..FF-16).
