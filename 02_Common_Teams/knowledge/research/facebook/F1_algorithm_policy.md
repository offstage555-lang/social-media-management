# F1: How Facebook works for Pages, 2025-2026 (algorithm, policy, tools, API)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Prepared 19 December 2026 for the OFFSTAGE Facebook team (B2B iGaming podcast: payments, licensing, markets; audience in India, EU and LatAm).
Method: 19 YouTube transcripts read through Claude in Chrome (2 only in part), about 203 video titles scanned across 14 searches, and 42 written sources (Meta newsroom, Meta Engineering, Transparency Center, developer docs, creators.facebook.com and trade press).
All text is paraphrased. Confidence labels: **Official** (Meta said it), **Creator-tested** (has numbers), **Opinion**.
Working notes: `/home/claude/research/facebook/F1_notes_wip.md`.

---

## 1. Sources read

### 1a. Written sources (official first)

| # | Title | Site | Date | URL | Takeaway |
|---|---|---|---|---|---|
| S1 | Rewarding Original Creators on Facebook | Meta newsroom | 2026-03-13 | https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/ | Defines original vs unoriginal. Unoriginal posts are pushed down. Repeat offenders lose recommendations and money. Original Reels views roughly doubled (H2 2025 vs H2 2024). |
| S2 | Facebook is giving users more control over their algorithm | TechCrunch | 2026-10-13 | https://techcrunch.com/2026/10/13/facebook-is-giving-users-more-control-over-their-algorithm/ | "Your Algorithm" launched on Facebook: users type the topics they want more or less of, in Feed and Reels. |
| S3 | Facebook Reels AI system | Meta Transparency Center | upd. 2025-03-12 | https://transparency.meta.com/features/explaining-ranking/fb-reels/ | Reels ranking predicts full-screen taps, watches over 10 s, completion, likes, WhatsApp shares, follows and time spent after viewing. |
| S4 | Adapting the Facebook Reels RecSys AI model based on user feedback | Meta Engineering | 2026-01-14 | https://engineering.fb.com/2026/01/14/ml-applications/adapting-the-facebook-reels-recsys-ai-model-based-on-user-feedback/ | A 1-5 "true interest" survey now feeds both retrieval and ranking. A/B test on more than 10M users: +5.2% engagement. |
| S5 | Friend bubbles: enhancing social discovery on Facebook Reels | Meta Engineering | 2026-03-18 | https://engineering.fb.com/2026/03/18/ml-applications/friend-bubbles-enhancing-social-discovery-on-facebook-reels/ | Close friends' reactions are now ranking features. Love and haha reactions count for more than a like. |
| S6 | Facebook tests charging creators and businesses to post more than two links/month | Press Gazette | 2025-12-18 | https://pressgazette.co.uk/news/facebook-tests-charging-creators-and-businesses-to-post-more-than-two-links-per-month/ | The 2-links-a-month test began 16 Dec 2025. Publishers were excluded. |
| S7 | Facebook professional accounts to pay more to post links after Meta One launch | Khaleej Times | 2026-09-20 | https://www.khaleejtimes.com/business/tech/facebook-professional-accounts-pay-more-post-links-meta-one | Meta One launched 15 Sep 2026. Free Pages get 2 external links a month, including links in captions and comments. Meta-app and ad links are exempt. |
| S8 | You must now pay a subscription to post more than two links a month | AlternativeTo | 2026-10-23 | https://alternativeto.net/news/2026/10/you-must-now-pay-a-subscription-to-post-more-than-two-links-a-month-on-your-facebook-page/ | Paid tiers run from about $49 (8 links) to $499 (unlimited). |
| S9 | Facebook's 2026 Rules for Reach & Relevance | Social Media Examiner | 2026-04-16 | https://www.socialmediaexaminer.com/?p=277710 | Meta fingerprints videos and credits the first uploader. A low interest-survey score can outweigh good watch time. |
| S10 | Online gambling and games (Ad Standards) | Meta Transparency Center | undated | https://transparency.meta.com/policies/ad-standards/restricted-goods-services/gambling-games | Ads for real-money gambling, including affiliate landing pages, need Meta's written permission, a licence for each market and 18+ targeting. |
| S11 | Page Insights API updates | Meta for Developers | 2025-08-15 | https://developers.facebook.com/blog/post/2025/08/15/page-insights-api-updates/ | `impressions` was replaced by `views`. `page_fans` was removed on 15 Nov 2025. |
| S12 | Meta Facebook Insights deprecated metrics (June 2026) | Coupler docs | 2026 | https://docs.coupler.io/sources/category/social-media/facebook-page-insights/data-overview/meta-facebook-insights-deprecated-metrics-june-2026 | In v25, reach metrics became "media viewers". Paid, organic and viral splits were removed. |
| S13 | Reels Publishing API | Meta for Developers | v25 | https://developers.facebook.com/docs/video-api/guides/reels-publishing | Reels: 3-90 s, 9:16, at most 30 API posts per rolling 24 h, Pages only. Collaborator invites limited to 10 a day. |
| S14 | Pages API: Posts | Meta for Developers | current | https://developers.facebook.com/documentation/pages-api/posts | Lists the permissions and tasks needed. Posts can be scheduled 10 min to 30 days ahead. |
| S15 | Meta Q3 2026 earnings call highlights | MarketBeat | 2026-10-21 | https://www.marketbeat.com/instant-alerts/transcript-meta-platforms-q3-earnings-call-highlights-2026-10-21/ | Generative retrieval now serves about a quarter of recommended Feed views and half of Reels views. Reels watch time +1%. |
| S16 | Types of content we demote | Meta Transparency Center | upd. 2025-07-02 | https://transparency.meta.com/features/approach-to-ranking/types-of-content-we-demote/ | Borderline content is shown less. |
| S17 | Reducing the distribution of problematic content | Meta Transparency Center | upd. 2024-11-12 | https://transparency.meta.com/enforcement/taking-action/lowering-distribution-of-problematic-content/ | Demoted: clickbait, engagement bait, ad-heavy or slow link sites, repurposed content, repeat violators. |
| S18 | Engagement Bait (Content Distribution Guidelines) | Meta Transparency Center | current | https://transparency.meta.com/features/approach-to-ranking/content-distribution-guidelines/engagement-bait/ | Posts that ask outright for votes, shares, comments, tags or likes are demoted. |
| S19 | Facebook operator guide | UK Gambling Commission | undated | https://www.gamblingcommission.gov.uk/licensees-and-businesses/guide/facebook-operator-guide | Meta's written permission involves legal review. Pages and posts can be age- and geo-gated. Affiliates sign an addendum. |
| S20 | Restricted Goods and Services (Community Standards) | Meta Transparency Center | current | https://transparency.meta.com/policies/community-standards/restricted-goods-services/ | Organic content that promotes real-money gambling is restricted to adults, not banned. |
| S21 | Facebook Pages and profiles | Meta for Creators | current | https://creators.facebook.com/tools/facebook-pages-and-profiles | Only Pages get Meta Business Suite, admin roles and Ads Manager. |
| S22 | Everything you need to know about hashtags on Facebook | Emplifi | 2026-07-24 | https://emplifi.io/resources/blog/everything-you-need-to-know-about-hashtags-on-facebook | Use 1-3 relevant hashtags. No data given. |
| S23 | How the Facebook Algorithm Works in 2026 | Metricool | 2026-01-05 | https://metricool.com/facebook-algorithm/ | Ranking runs inventory, signals, predictions, score. No study numbers. |
| S24 | Finding and Sharing Reels on Facebook Just Got Easier | Meta newsroom | 2025-10-07 | https://about.fb.com/news/2025/10/finding-sharing-reels-facebook-just-got-easier-more-fun/ | 50% more same-day Reels shown. Reels over 1 min are more than half of watch time. Saves and "Not interested" are signals. |
| S25 | Facebook updates (2026 log) | SocialBee | 2026 | https://socialbee.com/blog/facebook-updates/ | Page "Credentials" section, comment automations, AI Mode in search, Creator Activity in the dashboard. |
| S26 | Meta launches Meta One for business add-on packages | Social Media Today | 2026-09-15 | https://www.socialmediatoday.com/news/meta-launches-meta-one-for-business-add-on-packages/830469/ | Plans: $14.99, $49.99, $149, $499. They add non-follower audience insights and scheduling recommendations. |
| S27 | Making it easier to create videos on Facebook | Meta newsroom | 2025-06-17 | https://about.fb.com/news/2025/06/making-it-easier-create-videos-facebook/ | All Facebook videos are now Reels, with no length limit. The Video tab became the Reels tab. |
| S28 | Following YouTube, Meta announces crackdown on unoriginal Facebook content | TechCrunch | 2025-07-14 | https://techcrunch.com/2025/07/14/following-youtube-meta-announces-crackdown-on-unoriginal-facebook-content | Repeat reposters lose money and reach. Post-level insights explain distribution. Meta warns against unedited auto captions. |
| S29 | Meta adds more measures to ensure original creators get credit | Social Media Today | 2026-03-15 | https://www.socialmediatoday.com/news/meta-adds-more-measures-to-ensure-original-creators-get-credit/814764/ | Content protection alerts. The guidelines now say how much editing makes a repost original. |
| S30 | Supporting original content on Facebook | Meta for Creators | 2026-03-13 | https://creators.facebook.com/blog/supporting-original-content-on-facebook | Same rules as S1, from the creator side. |
| S31 | Recommendation Guidelines | Meta newsroom | 2020-08-31 | https://about.fb.com/news/2020/08/recommendation-guidelines/ | Sensitive content is not recommended to people who haven't chosen it. |
| S32 | Graph API rate limiting | Meta for Developers | current | https://developers.facebook.com/docs/graph-api/overview/rate-limiting/ | Pages limit: 4,800 calls x engaged users per 24 h. |
| S33 | Facebook Page country restrictions | Ayrshare docs | current | https://www.ayrshare.com/docs/help-center/technical-support/facebook-page-country-restrictions | Page-level country limits override per-post targeting. |
| S34 | Why Facebook no longer suggests alcohol-related Pages | CellarPass blog | ~2026-01 | https://business.cellarpass.com/blog/why-facebook-no-longer-recommends-alcohol-related-business-pages-and-what-you-can-do-about-it-011226 | Not official. Pages about regulated products are left out of "Pages you may like". |
| S35 | New AI tools to help you make things happen on Facebook | Meta newsroom | 2026-06-15 | https://about.fb.com/news/2026/06/new-ai-tools-to-help-you-make-things-happen-on-facebook/ | AI Mode in Facebook search answers from public Groups and Reels. |
| S36 | Facebook Answers: 6 million AI pages, is it scaled content abuse? | Search Engine Roundtable | 2026-11-05 | https://seroundtable.com/facebook-answers-google-42467.html | About 6M `fb-answers` pages are indexed in Google. They may be de-indexed. |
| S37 | Meta AI translations | Meta for Creators | 2025-08-19 (later updates) | https://creators.facebook.com/blog/meta-ai-translations | Reels dubbing EN, ES, Hindi, PT and Indian languages, with optional lip sync, for accounts with 1k+ followers. |
| S38 | Creator Fast Track | Meta newsroom | 2026-03-18 (upd. 11-13) | https://about.fb.com/news/2026/03/creator-fast-track-grow-your-audience-earn-money-on-facebook.md | Monetization weights originality, engagement, watch time and qualified views. |
| S39 | New tips to help you earn on Facebook Content Monetization | Meta for Creators | 2026-03-30 | https://creators.facebook.com/blog/new-tips-to-help-you-earn-on-facebook-content-monetization | Content under 10 s doesn't earn. Instagram crossposts count. Reels were 60% of about $3B paid in 2025. |
| S40 | Facebook and Instagram cut reach for unlabelled realistic AI content | Relevant Audience | 2026-12-02 | https://www.relevantaudience.com/meta/facebook-instagram-unlabelled-ai-content-recommendations/ | Unlabelled realistic AI content isn't recommended. Labelling carries no penalty. |
| S41 | Widely Viewed Content Report (Q2 2026) | Meta Transparency Center | Q2 2026 | https://transparency.meta.com/reports/widely-viewed-content-report/ | 36.6% of US Feed views come from unconnected sources. Link posts get 1.1% of views. |
| S42 | Facebook organic benchmarks | Socialinsider | 2026-03-23 (mod. 11-04) | https://www.socialinsider.io/social-media-benchmarks/facebook | ~25M posts from ~139k Pages. Link posts have the lowest engagement rate (0.05%). Follower growth was 23% in 2025. |

### 1b. YouTube transcripts read

| # | Title | Channel | Date | URL | Takeaway |
|---|---|---|---|---|---|
| V1 | Facebook Changed The Algorithm AGAIN (2027 Update) | Lester Diaz | 2026-12-08 | https://www.youtube.com/watch?v=sscMEcafwLw | From mid-Oct 2026 Reels reach drifted toward followers. To reach non-followers you need retention in the first 5-10 s and a clear topic. Trial Reels are coming to Pages. |
| V2 | Facebook's Algorithm Just Changed, Here's How I'm Beating It (2026) | Bobby Orr | 2026-11-03 | https://www.youtube.com/watch?v=QXSnJsJ7q88 | Analysed 2,500 of his own posts: shares in the first 1-6 h decide reach. Make the topic clear and use plain words. 1-3 hashtags. |
| V3 | Facebook's 2-Link Limit Is Real | Lisa Sicard | 2026-10-05 | https://www.youtube.com/watch?v=AGJ8Wm_lpjQ | Links in comments and Groups also count toward the cap. Story links seemed uncapped. |
| V4 | Stop Panicking About Facebook's Link Limit | Paul Gowder | 2026-08-11 | https://www.youtube.com/watch?v=D0RyGf5kHGE | Make the post itself the destination. One link in the first comment sent 40k visits in 3 days. New standalone Creator Studio app. |
| V5 | What Facebook's New Link Rules Mean for Your 2026 Strategy (ep. 704) | Social Media Examiner w/ Mari Smith | 2026-02-05 | https://www.youtube.com/watch?v=8GX73pKImSM | About 2% of top-viewed posts have links. Use Messenger comment triggers instead. Meta AI dubbing helps reach other languages. |
| V6 | How to Fix Facebook Unoriginal Content & Limited Originality | Can My Egg Help You? | 2026-11-29 | https://www.youtube.com/watch?v=0UxpHlGN1Wk | Remove duplicates and copied clips, then request a review. |
| V7 | Facebook detected inauthentic engagement? Why your monetization was disabled | The Homebase Edit | 2026-07-29 | https://www.youtube.com/watch?v=9zpe2w-F72Q | "Not recommendable" status was triggered by mass Group sharing, fast link replies, automation and logins from many places. Check Page status every week. |
| V8 | The Human Advantage: Stand Out on Facebook & Instagram in the AI Era (partial, garbled captions) | Mari Smith | 2026-04-03 | https://www.youtube.com/watch?v=ZSIML3QzamE | Signals that matter: shares, comments, video views, DMs. Mistakes: over-automation and unanswered comments. Hybrid model: organic posts plus boosted winners. |
| V9 | Meta Business Suite Tutorial 2027 | Jamie Stenton | 2026-11-04 | https://www.youtube.com/watch?v=cOmOCZxUqkM | Tour of Planner, Inbox, Content audit, Creator Marketing hub, Insights and A/B experiments. B2B organic reach is low, so boost the winners. |
| V10 | Facebook par Professional Mode ya Page | Deepak MordLex | 2026-11-22 | https://www.youtube.com/watch?v=YdEDs2k3Lx4 | Opinion: use a Page for long, high-quality video. |
| V11 | Facebook gambling advertising in 2026 (partial) | Andrew Ermolaev / Monetro | 2026-03-03 | https://www.youtube.com/watch?v=ypGQVTK9IYE | Grey-market playbook (bought profiles, anti-detect browsers). Useful only as a list of what to avoid. |
| V12 | Are Facebook Hashtags Still Relevant in 2026? | Mark Warncken | 2026-01-24 | https://www.youtube.com/watch?v=AR18pU8MMOQ | Hashtags help classify posts and long-tail search. They don't add reach. |
| V13 | Facebook Answers SEO: How to Get Your Post Cited by Meta AI | Jesper Nissen SEO | 2026-12-03 | https://www.youtube.com/watch?v=L7WLYd-f-lo | Verified business Pages get cited in Google-indexed Facebook Answers. Put the search phrase in the first line. |
| V14 | Facebook's Algorithm Just Changed. Here's How to Get Paid for Views (2027) | TubeRig | 2026-12-09 | https://www.youtube.com/watch?v=oXjm3fF-fIU | One niche with 3 topic buckets. State the topic in the first line. Watch non-follower reach as the key number. |
| V15 | Should Your Business Pay for Meta Verified? | Franco Aquino | 2026-03-17 | https://www.youtube.com/watch?v=4-WDnwS8sco | Opinion: about $15/month buys a trust badge and support. |
| V16 | What's Next for Facebook? 4 Changes Businesses Can't Ignore | Social Media Examiner w/ Mari Smith | 2026-11-12 | https://www.youtube.com/watch?v=hSjak5QYWbY | Link cap applied widely; extra links show but aren't clickable. Workarounds. Muse agent, Forum app and Business Agents. |
| V17 | Facebook Page Professional Dashboard Complete Guide 2026 | Digital Sols | 2026-02-26 | https://www.youtube.com/watch?v=PYqYfUrbgAY | Dashboard has insights for views, viewers, followers vs non-followers, audience and status. |
| V18 | Which Posts Make the Most Money on Facebook in 2026? | Lester Diaz | 2026-08-24 | https://www.youtube.com/watch?v=ip_ek9nczZo | Monetization is by invitation. Videos over 1 min earn 3-5x the RPM. Re-post winners. Ads don't hurt organic reach. |
| V19 | Facebook Crossposting Extra Bonus 2026 | Shivam Rajneesh | 2026-11-15 | https://www.youtube.com/watch?v=nRfd7mmvUPA | Meta pays bonuses to creators who keep IG-to-FB auto-sharing on for 14 days. |

Skipped (no transcript): Tris Sutherland, "What YOU need to know about Facebook's Algorithm Change October 2026" (LZb-OJpbSNc).
Titles scanned: about 203, from 14 searches (algorithm, link limit, originality, Mari Smith, Meta Business Suite, Professional mode vs Page, iGaming/gambling, hashtags, SEO, Your Algorithm/trial Reels, Meta Verified, Insights, long vs short video, crossposting).

---

## 2. Findings

**F1. Recommendations decide most of the reach, and since Oct 2026 an AI model picks them before a post has any engagement.**
In US Feed views, 36.6% came from unconnected (recommended) sources, against 14.8% from followed Pages (Q2 2026). Meta's generative retrieval model reads what a post is about and can recommend it early. It now handles about a quarter of recommended Feed views and half of Reels views.
Evidence: S41 (Q2 2026); S15 (Q3 call, 21 Oct 2026); V2 (Bobby Orr, ~1:30); V14.
Confidence: **Official**.
For OFFSTAGE: followers alone will barely move the Page; discovery is the game. The AI must be able to tell the topic at once, for example "India payment gateways for iGaming" rather than "great chat with X". Say it in the first caption line, in on-screen text and in the spoken opening.

**F2. The Reels algorithm rewards watching and satisfaction more than likes.**
Meta's model predicts full-screen taps, watches over 10 s, completion, watch time, likes, shares to WhatsApp, follows and time spent on Reels afterwards. From Jan 2026 a 1-5 "does this match your interests" survey also feeds both retrieval and ranking. Saves and "Not interested" taps are signals too.
Evidence: S3 (Mar 2025); S4 (14 Jan 2026, +5.2% engagement in an A/B test on more than 10M users); S24 (Oct 2025); S9.
Confidence: **Official**.
For OFFSTAGE: hook in the first 3-5 s, keep the clip about one niche topic, and write captions that tell the right professionals it is for them. A broad clickbait hook that draws the wrong viewers will earn low survey scores.

**F3. Originality is the main gate for both reach and earnings.**
Original means filmed or produced by the Page owner, or third-party material where the creator adds new information or analysis on screen. Unoriginal means re-uploads, small edits (borders, speed changes, caption overlays), and reactions or watch-alongs that add nothing. Unoriginal posts are deprioritised. Repeat offenders become non-recommendable and lose monetisation; appeals are possible. Meta fingerprints videos and credits the first uploader.
Evidence: S1 and S30 (13 Mar 2026); S28 (14 Jul 2025); S29; S9; V6; V1 (~13:00).
Confidence: **Official**.
For OFFSTAGE: the podcast's own footage is ideal original material. Risks: posting conference clips or news footage owned by others, or posting the same clip unchanged on several Pages, for example a partner's Page.

**F4. Facebook discourages links, and since Sep 2026 Pages without a paid plan get about 2 external links a month.**
Link posts got 1.1% of US Feed views in Q2 2026 and have the lowest engagement rate (0.05%). A test started 16 Dec 2025. With Meta One (15 Sep 2026), outlets report non-paying Pages and professional profiles are capped at 2 external links a month, and links in comments count. Extra links still appear but aren't clickable. Links to Meta properties (IG, FB Events, Groups), ads and catalogue links are exempt. Paid tiers raise the cap: about $49.99 for 8 a month and $499 for unlimited. Exact quotas differ between outlets.
Evidence: S41; S42; S6; S7; S8; S26; V3; V16 (Mari Smith, 12 Nov 2026); V5.
Confidence: **Official** for the reach data; trade press and **Creator-tested** for the cap details. The cap has no Meta help page found.
For OFFSTAGE: don't build the Page around "listen here" links. Post native clips and full episodes on Facebook. Save the 2 links for big moments such as episode launches or event registration. Other routes: the Page action button, a pinned Featured post, Story links, comment-to-DM automation in Meta Business Suite, and a short spoken vanity URL or QR code.

**F5. Engagement bait, inauthentic activity and heavy automation can make a Page non-recommendable.**
Meta demotes posts that ask outright for likes, shares, comments, tags or votes. Creators report "not recommendable" notices after mass-sharing into Groups, rapid link replies, third-party automation and logins from many devices or locations. Page status shows recommendation and monetisation health.
Evidence: S17 (Nov 2024); S18; S28; V7 (Jul 2026); V8.
Confidence: **Official** for the bait rule; **Creator-tested** for the triggers.
For OFFSTAGE: the AI team must never post the same message into many Groups, never auto-reply with links, and must act through official tools and APIs only, from consistent locations. Check Page status every week.

**F6. Video is now one format with no length limit, and longer video seems to pay and hold attention better.**
Since mid-2025 every Facebook video is a Reel with no length cap. Reels over 1 minute make up a quarter of Reels from creators with more than 10k followers, but over half of watch time. A creator agency reports 3-5x higher RPM above 1 min. Content under 10 s doesn't earn.
Evidence: S27 (Jun 2025); S24 (Oct 2025); S39 (Mar 2026); V18; V1 (~16:00, test 45 s / 90 s / 3 min).
Confidence: **Official** and **Creator-tested**.
For OFFSTAGE: test three lengths: 30-60 s hooks, 90 s-3 min "explainer" cuts, and full episodes (the API limit of 90 s applies to Reels sent through the API; see section 4).

**F7. The algorithm favours niche consistency, and viewers can now steer their own feed by topic.**
"Your Algorithm" (FB, 13 Oct 2026) lets users type the topics they want more of. Creators advise one niche with about 3 topic buckets.
Evidence: S2; V14; V2; S9.
Confidence: **Official** for the feature; **Opinion** for the bucket method.
For OFFSTAGE: keep three buckets, for example (1) payments and fintech, (2) licensing and regulation, (3) market deep-dives (India, EU, LatAm). Name the bucket's words plainly in every post.

**F8. Hashtags on Facebook only help a little, mostly with classification and search.**
Facebook still suggests hashtags in the composer. Hashtag pages and search exist. No credible source shows a reach lift. Most sources advise 1-3 relevant tags and no stuffing.
Evidence: S22; V12; V2; V14.
Confidence: **Opinion** (no Meta data).
For OFFSTAGE: use 1-3 tags, for example #iGaming plus one topic tag such as #PaymentsIndia, and optionally a branded #OFFSTAGEpodcast.

**F9. Search is becoming AI answers on Facebook and in Google.**
AI Mode in Facebook search (Jun 2026) answers from public content such as Groups and Reels. "Facebook Answers" pages, AI summaries built from public Page posts, are indexed in Google (about 6M pages). One SEO says verified business Pages are cited most, and that the first line becomes the URL slug.
Evidence: S35; S36 (5 Nov 2026); V13 (3 Dec 2026).
Confidence: **Official** for AI Mode; **Creator-tested** for the citation tactics, from a single source. These pages may be de-indexed.
For OFFSTAGE: write some posts as clear, fact-dense answers to real questions, for example "What licence does an iGaming operator need in Brazil in 2026?". Use the key phrase in line one and give a short structured list. These are cheap to make and may get cited.

**F10. Crossposting from your own Instagram is safe and Meta encourages it.**
Instagram crossposts count for Content Monetization. Crossposts from Pages you don't own don't count. Creators report Meta paying bonuses for keeping IG-to-FB auto-share on for 14 days.
Evidence: S39 (30 Mar 2026); V19 (Nov 2026).
Confidence: **Official** and **Creator-tested**.
For OFFSTAGE: crossposting IG Reels is a fine baseline. Still adapt captions for Facebook: longer, keyword-first, no IG-style hashtag block, Facebook @mentions of Pages. Add Facebook-native formats: long video, text posts and photo albums.

**F11. Text, photo albums and photos still get engagement on Pages, while link posts get the least.**
2025 engagement rate by followers: status (text) 0.20%, album 0.18%, Reels 0.18%, image 0.15%, link 0.05%. Average views per post for 100k-1M Pages: albums 1,150, images 1,125, Reels 620, links 200.
Evidence: S42 (about 25M posts).
Confidence: **Creator-tested**, third-party data.
For OFFSTAGE: add guest quote cards and photo albums (event, studio, guest photos) and short text takes on news to the Reels mix.

**F12. Shares and replies in the first hours matter.**
Creators see shares in the first hours as decisive. They advise open-ended questions (not "share this"), a pinned first comment, and replies during the first hours.
Evidence: V2 (2,500 posts, Nov 2026); V14; V8; S3 (WhatsApp share prediction).
Confidence: **Creator-tested** and Official in part.
For OFFSTAGE: the manager agent queues reply drafts for the first 2 hours. Harsh approves them, and they are posted as the Page.

**F13. Meta AI dubbing can carry Reels into Hindi, Spanish and Portuguese.**
Reels can be voice-translated, with optional lip sync, between English, Spanish, Hindi, Portuguese and several Indian languages. It needs 1,000+ followers, shows a label, and gives views by language.
Evidence: S37; V5.
Confidence: **Official**.
For OFFSTAGE: once the Page passes 1k followers, test dubbing for the LatAm (ES/PT) and India (Hindi) audiences.

**F14. Unlabelled realistic AI content loses recommendations (from 2 Dec 2026).**
Realistic AI video, audio or images must be labelled or they aren't recommended, and repeat offenders lose Page eligibility. Minor AI edits and clearly stylised content are exempt. The label itself is not penalised.
Evidence: S40; S25.
Confidence: **Official**, via trade press.
For OFFSTAGE: AI thumbnails or voice clones of guests must be labelled. Real podcast footage with AI captions or noise cleanup is fine.

**F15. Meta Verified and Meta One: weak value for reach, possibly useful for links and support.**
Plans run $14.99-$499 a month. They add a badge, impersonation protection, support, extra links, non-follower audience insights and posting-time recommendations. Mari Smith (twice) advises spending the money on boosting the best organic posts instead.
Evidence: S26; S7; V5; V16; V15 (pro-badge opinion).
Confidence: **Opinion**, with official feature lists.
For OFFSTAGE: skip for now. Reconsider if impersonation appears or links prove valuable.

**F16. Boosting proven posts is accepted practice and doesn't hurt organic reach.**
Creators and agencies boost proven posts through Ads Manager. One suggests a 48-hour, $5-10/day test excluding current followers. For OFFSTAGE, any ad touching gambling needs care (see section 5).
Evidence: V1; V8; V9; V18; V16.
Confidence: **Opinion**, also **Creator-tested**.
For OFFSTAGE: optional and later. Ads about a B2B podcast, with no gambling offer, are probably not "gambling ads", but they may still be reviewed (open question Q2).

**F17. Pages can be excluded from recommendations if they look like a regulated-goods business.**
A non-official source reports that alcohol-related Pages are dropped from "Pages you may like", and that wrong age settings are a common cause. Meta's restricted-goods rules treat gambling promotion as adults-only.
Evidence: S34; S20; S31.
Confidence: **Opinion**, inferred.
For OFFSTAGE: present the Page as a B2B media/podcast business, not a gambling brand. No odds, bonuses, casino promos or affiliate links. Keep the Page category "Podcast" or "Media/News company".

---

## 3. How Facebook differs from Instagram

| Area | Instagram | Facebook (2026) | What to do |
|---|---|---|---|
| Algorithm | Reels and Explore chase non-followers. Sends (DM shares) are a top signal. | Feed is a mix of friends, Groups, Pages and recommendations; 36.6% of views are recommended. Generative retrieval recommends before engagement. Friend activity is a ranking signal (friend bubbles). WhatsApp shares are a predicted action. | Make the topic machine-readable. Aim for shares to WhatsApp and Messenger. |
| Formats | Reels-first, plus carousels. | All video is Reels with no length limit. Text posts and albums still engage well. Link posts are weakest and capped. | Run long-form video, quote cards, albums and text takes alongside Reels. |
| Audience | Younger. | Older, professionals, very large in India; LatAm is strong. | Plain-language, explanatory tone. Consider dubbing. |
| Trends | Trending audio and memes. | Trending audio matters less. "Fresh" same-day posts get a boost (+50% same-day Reels). Topical news and stories travel. | Post fast reactions to industry news (regulation changes, market launches) the same day. |
| Follower growth | Follows from Reels and Explore. | Follows from recommended Reels and posts. Followed Pages are only 14.8% of views, so followers matter less. | Judge success on non-follower views and shares more than follower count. |
| Captions and SEO | Keywords in captions and on-screen text; IG SEO for Google. | Topic in line 1. Plain words. Longer story-style captions are fine. AI Mode and Facebook Answers reward clear factual posts. | Keyword-first opening line, then a short story or summary, then an open question. |
| Hashtags | Up to 5 now; small effect. | 1-3 at most; classification only. | 1-3 tags. |
| Mentions and tags | @handles; collabs share the post to both accounts. | @mention Pages and profiles by name (pick from the list); Page admins can mention top fans; collaborator invites exist for Reels (API: 10 a day). | Tag guests' Pages and company Pages. Invite guests as collaborators on Reels. |
| Links | Bio link; limited links on paid plans. | 2 external links a month for free Pages, including comments. Meta links are exempt. | Use DMs, Story links, the action button and Featured posts. |
| Groups | None. | Groups are 14.6% of Feed views; new Forum app; AI "Ask" answers from public groups. | Later option: an OFFSTAGE industry Group as the community hub. |

---

## 4. Platform facts (limits, API, policy)

| Fact | Detail | Source / date |
|---|---|---|
| Page vs Professional mode | Pages: followers only, separate feed, admin roles, Meta Business Suite, Ads Manager. Pro-mode profile: friends + followers, personal feed, no MBS or admin roles. Both have monetisation and a professional dashboard. | S21 (current) |
| Video = Reels | All videos are posted as Reels, no length or format limit; Video tab renamed Reels tab. | S27 (Jun 2025) |
| Reels via API | Endpoint `/{page-id}/video_reels` (start, upload, finish); 9:16; 1080x1920 recommended (540x960 minimum); **3-90 s**; 24-60 fps; Pages only; public only; copyright check on upload. | S13 (v25) |
| Reels API rate | **30 API-published Reels per rolling 24 h** per Page; collaborator invites 10 per Page per 24 h. | S13 |
| Page posts via API | `POST /{page-id}/feed` (message, link); photos `/{page-id}/photos`; schedule with `published=false` + `scheduled_publish_time`, **10 min to 30 days** ahead (kept on 30 Dec 2026: the page/feed reference says 75 days, the Pages API guide 30; we use the strict 30, FF-01; /videos allow 6 months); an app can only edit posts it created. | S14 |
| Permissions | `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_manage_engagement`, `pages_read_user_engagement`, plus `publish_video` for video. Page token from a user with CREATE_CONTENT (plus MANAGE and MODERATE for some calls). | S13, S14 |
| Rate limit (Pages) | Business Use Case limit: 4,800 x engaged users per 24 h. Header `X-Business-Use-Case-Usage`. Error 80001 when limited. | S32 |
| Insights metrics | `impressions` replaced by `views` (15 Nov 2025); `page_fans` removed. In v25 (Feb 2026, removals around Jun 2026): reach becomes `page_total_media_view_unique` / `post_total_media_view_unique`; paid, organic and viral reach splits and unique video views removed. Dashboard shows views, viewers, 3-second views, followers vs non-followers, net follows, watch time. | S11, S12, V17 |
| Link cap | About 2 external links a month for non-paying Pages and pro profiles (comments included); Meta links, ads and catalogue exempt; Meta One tiers raise it. | S6, S7, S26, V16 (2025-12 to 2026-11) |
| Meta One for Business | $14.99 / $49.99 / $149 / $499 a month; badge, non-follower insights, scheduling recommendations, bold Follow button, extra links. | S26 (15 Sep 2026) |
| Monetisation | Content Monetization is invite-only; content under 10 s doesn't earn and views under 5 s don't count; IG crossposts count; Reels were 60% of about $3B paid in 2025. | S39 (Mar 2026) |
| AI labels | From 2 Dec 2026, unlabelled realistic AI content is not recommendable. | S40 |
| Meta AI translations | Dubbing between EN, ES, HI, PT and Indian languages; 1k+ followers. | S37 |
| Meta Business Suite | Planner (schedule and bulk-schedule posts, Reels, Stories), Inbox (with free comment-trigger DM automations), Content audit, Insights, A/B experiments, Creator Marketing hub, Leads Center, Settings for people and assets. | V9, V16, V5 |
| Page tools (2026) | About section "Credentials" and "Specialties and Services"; comment automations (Dec 2026); Creator Activity in the dashboard; decline collab invites; mention top fans. | S25 |
| Country restriction | Page-level country restrictions apply to every post and override per-post targeting. | S33 |

---

## 5. Policy checklist for an iGaming B2B Page

1. **Stay a media Page, not a gambling promoter.** Organic content that sells or promotes real-money gambling (betting, casino, poker, lotteries) is restricted to adults 18+ under the Community Standards [S20]. Industry analysis, interviews, payments and licensing talk is not itself gambling promotion. Do not post odds, bonus codes, "play now" calls, casino screenshots that look like promotions, or affiliate links.
2. **Ads and boosts touching gambling need Meta's written permission.** Any ad (boosts included) that promotes online gambling or lands on a gambling site, affiliate or aggregator page needs written permission, licences for each target market, and 18+ targeting. Some markets aren't supported [S10, S19]. Boost only pure B2B content (episode clips, event registration for B2B conferences) and keep landing pages free of operator promotions. If a guest's company is an operator, don't boost clips that work as that operator's advert.
3. **Branded and partner content.** Sponsored segments from operators or affiliates fall under the gambling ad rules once paid; use the branded content tool. Meta's operator guidance says affiliates and agencies need a signed addendum and must age- and geo-gate [S19]. For B2B sponsors (payment providers, platform suppliers, regulators' events), still label paid partnerships.
4. **Age and country gating.** Pages and posts support age and country restrictions [S19, S33]. Age-gating may reduce recommendations [S34]. Default: no gate for a pure B2B media Page. Gate any post that shows a consumer gambling product. In markets where gambling ads are banned, avoid operator promotion entirely.
5. **Originality.** Use only OFFSTAGE footage and owned images. Get rights for conference clips. Never reupload other Pages' videos [S1, S28].
6. **No engagement bait.** No "comment YES", "share if you agree" or "watch till the end" [S18, S39]. Open, specific questions are fine.
7. **Label AI.** Label realistic AI visuals or voices, including dubbed voices beyond Meta's own label, and guest voice clones. Captions and audio cleanup don't need a label [S40].
8. **Automation hygiene.** Use the official Graph API or Meta Business Suite only. No anti-detect browsers, bought accounts, mass Group posting or automated link replies [V7, V11]. Keep admin logins few and consistent. Use 2FA.
9. **Links.** At most about 2 external links a month. Never put gambling-site links in posts or comments.
10. **Weekly status check.** Check Page status (recommendation and monetisation health) and Business Suite alerts every week [V7, V9, S28].
11. **Local law.** Meta's rules don't replace local advertising law (UK, EU states, India's state laws and gaming rules, Brazil's 2025 regime). Get legal review before any ad or sponsorship campaign [S10, S19].

---

## 6. Myths to ignore

- "Post 20 times a day." That comes from monetised meme or reposting Pages [V2, V18]. A B2B Page should post a few high-quality original items a day at most. Over-automation hurts [V8].
- "Hashtags boost reach on Facebook." No evidence [V12, S22].
- "Put the link in the first comment and you're safe." Comment links now count toward the cap, and extra links aren't clickable [S7, V3, V16]. It worked before the cap [V4].
- "Meta Verified gives more reach." No evidence; experts advise spending on boosts instead [V5, V16].
- "Crossposting from Instagram is penalised as unoriginal." Officially, IG crossposts count [S39].
- "Your followers see your posts." Followed Pages are only about 15% of Feed views; most reach is recommendations [S41].
- "Proxies and multiple accounts are fine if done carefully." That grey-market iGaming advice gets Pages banned [V11, V7].
- "Facebook doesn't care about video length." Over half of Reels watch time is from Reels over 1 min [S24].

---

## 7. Open questions

- **Q1.** Is the 2-link cap applied to every Page in every country, including India and the EU? Outlets give different quotas and no Meta help page was found. Test on the OFFSTAGE Page and watch for the in-app notice.
- **Q2.** Will Meta treat a boosted B2B iGaming podcast clip, with no gambling offer, as "online gambling" advertising? It probably depends on the landing page and the creative. Test with a tiny boost and read the review result.
- **Q3.** Are Pages in the gambling space quietly excluded from recommendations, as reported for alcohol? Watch the non-follower share in Insights over the first 60 days.
- **Q4.** Are Trial Reels available to Pages in India, the EU and LatAm yet [V1]? Check the composer.
- **Q5.** Will Facebook Answers pages stay indexed in Google [S36]?
- **Q6.** Can full-length episodes (over 90 s) be posted as Reels through the API? The Reels API limit is 90 s, but app uploads have no limit [S13, S27]. Check the video publishing endpoint or use Meta Business Suite for long uploads.
- **Q7.** In India, does the Meta AI Hindi dub help a B2B audience that mostly works in English?
