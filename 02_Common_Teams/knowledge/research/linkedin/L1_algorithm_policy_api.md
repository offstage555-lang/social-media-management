# L1: How LinkedIn works in 2025-2026 (algorithm, policy, API)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Research agent L1 for OFFSTAGE, a B2B iGaming industry podcast. Compiled 19 Dec 2026.
Method: 22 YouTube videos read from transcripts in Chrome (most of them in full), about 150 video titles scanned across 12 searches, and 25+ written sources (LinkedIn newsroom, Help Center, Legal, Microsoft Learn API docs, arXiv, data studies). Everything is paraphrased. The raw notes for each source are in the appendix at the end.

Confidence labels: **Official** (LinkedIn or its docs/staff) · **Data study** (large-sample third-party analysis) · **Creator-tested** (practitioner seeing it in their own or client accounts) · **Opinion**.

---

## 1. Sources read

| # | Title | Channel / site | Date | URL | Takeaway |
|---|---|---|---|---|---|
| V1 | How The LinkedIn Algorithm Actually Works | Tommy Clark (Compound) | 28 Sep 2026 | youtube.com/watch?v=s6KMjhznXqs | Feed moved from network to interest; per-post reach is spiky; some posts take off hours later; "barbell": either very polished or very raw |
| V2 | LinkedIn proved the experts wrong. Here's what works in 2026 | Lara Acosta | 6 Jun 2026 | youtube.com/watch?v=e3E83C-Xxn0 | Interpretation of the LLM ranking paper: small accounts gain; profile is read as text; old posts get a second wave |
| V3 | How the Latest LinkedIn Algorithm Changes Affect Recruiters (Richard van der Blom) | Resilient Recruiter | 22 Jul 2026 | youtube.com/watch?v=w6V_JYsRp34 | Algorithm Insights Report 2026 (1.3M posts): topic fingerprint, 4 pillars, link rules, newsletters, AI penalty, video tab |
| V4 | Why LinkedIn Marketers Are Getting This Wrong About 360Brew | Michelle J Raymond | 5 Feb 2026 | youtube.com/watch?v=Nj8yZyzXi1E | Company Pages follow the same logic; Page plus employees ("Power of Two"); new post analytics |
| V5 | How to Dominate the New LinkedIn Algorithm in 19 Minutes | Chris Donnelly | 18 Feb 2026 | youtube.com/watch?v=CM_HDRF4y0s | 80% of posts on about 3 topics; saves and dwell time; carousels convert to followers; named frameworks |
| V6 | LinkedIn Is Fighting Back Against Engagement Pods | Scott Aaron (plays a LinkedIn VP clip) | 2 Feb 2026 | youtube.com/watch?v=qVDRVzDJrWE | Official: pods break policy; their reach is cut; automation extensions are targeted |
| V7 | LinkedIn's Algorithm Now Reads Your Comments | ContentIn | 28 Mar 2026 | youtube.com/watch?v=xhZ6vbRmgLY | Comment quality is read; threads count most; a few relevant comments beat 50 shallow ones |
| V8 | The LinkedIn Algorithm Explained (2026 Update) | Harry Long | 31 Jul 2026 | youtube.com/watch?v=XbDKE82gRf0 | Don'ts: links, bait, pods, more than 1 post a day, 10+ hashtags. Myths: schedulers and edits are harmless |
| V9 | LinkedIn Newsletters Are BOOMING! | Daniel Disney | 22 Oct 2026 | youtube.com/watch?v=4V2nYyKYORQ | Newsletters pushed again; the first edition notifies your whole network; title and header image act as the hook |
| V10 | LinkedIn 2026: What Works on Profiles & Business Pages | Metricool | 1 May 2026 | youtube.com/watch?v=hy380-co01Y | Data: carousels up to 17x the interactions of a single image; polls about 3x reach; Page posts get reshared far more; questions add 77% more comments |
| V11 | Will LinkedIn Penalise AI-Written Posts? | Alex Alleyne | 5 Dec 2026 | youtube.com/watch?v=02yfsJi2oK4 | LinkedIn targets "AI slop", not AI use as such; 94% precision claim (checked against W1) |
| V12 | LinkedIn's 2026 Algorithm Explained (Why Your Reach Dropped) | Elmer Lopez | 27 Aug 2026 | youtube.com/watch?v=t1LpccZeRmY | "Human test": a point of view, evidence, a human voice. AI tells. Headline as targeting |
| V13 | The NEW LinkedIn Algorithm Rules (8 Fixes for 2026) | Diandra Escobar (Distinctiva) | 10 Apr 2026 | youtube.com/watch?v=PxjDCR29aKc | Best-sourced explainer: only 5 author fields travel with a post; the first ~60 tokens are used for matching; percentile engagement; Shield medians |
| V14 | LinkedIn Hashtags Don't Work Anymore | Outside The Golden Cage | 26 Feb 2026 | youtube.com/watch?v=845CjtHmOGw | Keywords instead of hashtags; "see more" clicks and dwell time; link placement depends on the post's goal |
| V15 | Should You Tag People on LinkedIn? | Ashley Leeds | 19 Sep 2025 | youtube.com/watch?v=0U1RMuiEvQI | Tag only people who are part of the post; mass tagging is spam |
| V16 | HUGE Update To LinkedIn Live and Live Events | Scott Aaron | 30 Mar 2026 | youtube.com/watch?v=6F4WSfPfEvQ | From 22 Jun 2026 every Live must be a pre-scheduled Event; streaming tools; invite limits |
| V17 | LinkedIn CMO on growing your profile... (Jessica Jensen) | Uncensored CMO | 4 Mar 2026 | youtube.com/watch?v=9XHB_HnBZmA | Official voice: posts up 41% in 3 yrs, so less reach each; AI posts are noticeable; short video with captions; reply to comments |
| V18 | World's #1 LinkedIn Expert on What Actually Works in 2026 (Jasmin Alić) | Scale SEE | 23 Oct 2026 | youtube.com/watch?v=CYYKnrTL6Ns | "Posting and ghosting" kills reach; comments and DMs matter; zero AI in writing |
| V19 | Learn 97% of B2B LinkedIn Content Strategy in Under 16 minutes | Tommy Clark | 2 Nov 2026 | youtube.com/watch?v=FHNXdlb6pMw | 2-3 voices; the "golden question"; content interviews give first-hand material; weekly review of outliers |
| V20 | The NEW LinkedIn Strategy you need to Blow Up in 2026 | Lara Acosta | 26 Aug 2026 | youtube.com/watch?v=JDZYNJQOee0 | About 4 posts a week; educate / storytell / sell; 3-5% of members post |
| V21 | The Ultimate Guide to LinkedIn Video for 2026 | Mark Firth | 12 Jun 2026 | youtube.com/watch?v=OsIOAwGhWL4 | Low-production video; one long video cut into 5-6 assets; twice a week for 90 days |
| V22 | LinkedIn Company Page vs Profile | Michelle J Raymond | 26 Aug 2025 | youtube.com/watch?v=o6ogoHiRM48 | Profile is the front door, Page is the living room (LinkedIn B2B Institute's Ty Heath); 4:1 profile-to-Page posting |
| W1 | Keeping conversations real on LinkedIn | LinkedIn News (Laura Lorenzetti) | 20 May / 4 Jun 2026 | news.linkedin.com/2026/keeping-conversations-real-on-linkedin | Official AI-slop crackdown: generic content identified correctly 94% of the time; spreads less outside your network; automated comments targeted |
| W2 | How LinkedIn Is Improving the Feed | LinkedIn News | 12 Mar 2026 | news.linkedin.com/2026/ImprovingTheFeed | Generative Recommenders + LLMs; profile and engagement signals; pods, bait and mismatched videos reduced |
| W3 | Engineering the next generation of LinkedIn's Feed (via ZenML summary + Search Engine Land) | LinkedIn Engineering / SEL | Mar 2026 / 16 Mar 2026 | linkedin.com/blog/engineering/feed/engineering-the-next-generation-of-linkedins-feed ; searchengineland.com/linkedin-updates-feed-algorithm-llm-ranking-retrieval-471708 | One LLM retrieval replaces 5 systems; the ranking model reads sequences of long dwell, like, comment, share and skip |
| W4 | Large Scale Retrieval for the LinkedIn Feed using Causal Language Models | arXiv 2510.14223 | 16 Oct 2025 | arxiv.org/abs/2510.14223 | LLaMA 3 dual encoder; text-only inputs; big gains for newer members with weak networks |
| W5 | Professional Community Policies | LinkedIn Legal | read 19 Dec 2026 | linkedin.com/legal/professional-community-policies | Restricted goods; no lotteries or giveaways; no pre-agreed engagement; disclosure of paid endorsements |
| W6 | Advertising Policies | LinkedIn Legal | rev. 18 Nov 2025 | members.linkedin.com/legal/ads-policy | Gambling ads of any kind prohibited |
| W7 | False or misleading content | LinkedIn Help a1340752 | ~2024 | linkedin.com/help/linkedin/answer/a1340752 | Misleading but not harmful content is kept from spreading beyond your network |
| W8 | Prohibited software and extensions | LinkedIn Help a1341387 | updated ~Dec 2026 | linkedin.com/help/linkedin/answer/a1341387 | No bots, extensions or **AI agents** that automate activity on the website; use official APIs |
| W9 | Create and host LinkedIn Live: Access criteria | LinkedIn Help a568503 | ~2025 | linkedin.com/help/billing/answer/a568503 | More than 150 followers/connections, good standing, account at least 30 days old, third-party streaming tool |
| W10 | Invitation limit reached | LinkedIn Help a550555 | ~2025 | linkedin.com/help/billing/answer/a550555 | Undisclosed limits; about 1-week block; free accounts get 5 personalised notes a month |
| W11 | Posts vs articles | LinkedIn Help 86780 | ~2022 | linkedin.com/help/linkedin/answer/86780 | Post 3,000 characters; article 125,000 characters |
| W12 | B2B marketers + creators and video | LinkedIn News | 18 Mar 2026 | news.linkedin.com/2026/how-linkedin-is-helping-b2b-marketers-reach-audiences-at-scale-w | BrandLink, Top Voices 360, CTV; 81% of B2B CMOs say video speeds sales |
| W13 | LinkedIn amps up vertical video tools | TechCrunch | 4 Feb 2025 | techcrunch.com/2025/02/04/linkedin-amps-up-vertical-video-tools-as-uploads-jump-36 | Video uploads up 36%; vertical video feed; watch-time analytics |
| W14 | Community Management API overview | Microsoft Learn | read Dec 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview | Development and Standard tiers; r_member_social closed |
| W15 | Community Management App Review | Microsoft Learn | read Dec 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management-app-review | Registered legal entity, business email, Page super admin, screencast |
| W16 | Posts API | Microsoft Learn | upd. 13 May 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api | Content types, mention syntax, scopes |
| W17 | Videos API | Microsoft Learn | upd. 2 Mar 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/videos-api | Upload flow, 3 s to 30 min MP4, captions, thumbnail |
| W18 | Organization Share Statistics | Microsoft Learn (li-lms-2026-11) | read 19 Dec 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management/organizations/share-statistics | Organic only, rolling 12 months, daily granularity |
| W19 | Member Post Statistics | Microsoft Learn (li-lms-2026-11) | read 19 Dec 2026 | learn.microsoft.com/en-us/linkedin/marketing/community-management/members/post-statistics | memberCreatorPostAnalytics: saves, sends, followers gained, profile views |
| W20 | Share on LinkedIn | Microsoft Learn | upd. 5 Feb 2025 | learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin | Self-serve w_member_social; 150 calls per member per day |
| W21 | Rate Limiting | Microsoft Learn | read Nov 2026 | learn.microsoft.com/en-us/linkedin/shared/api-guide/concepts/rate-limits | Daily limits per app and per member, reset at UTC midnight, numbers not published |
| D1 | LinkedIn post statistics | AuthoredUp | upd. 26 Aug 2026 | authoredup.com/blog/linkedin-post-statistics | 372k posts: 2,000-2,500 characters best; documents 1.39x reach; video 0.86x; no hashtags does 5-10% better |
| D2 | LinkedIn Organic Benchmarks 2026 | Socialinsider | 16 Mar / 6 Nov 2026 | socialinsider.io/blog/linkedin-engagement | 2.45M Page posts: documents 7.0% engagement rate, link posts 3.25%; Page follower growth slowed |
| D3 | LinkedIn algorithm 2026: reach, topic authority | Melanie Goodman (Substack) | 7 May 2026 | melaniegoodmanlinkedinconsultant.substack.com/p/linkedin-algorithm-2026-reach-topic-authority | van der Blom: a link in the body costs 18.8% of median reach; comments with links suppressed up to 80% |
| D4 | How to tag someone on LinkedIn | ContentIn | 4 Nov 2026 | contentin.io/blog/how-to-tag-someone-on-linkedin | No evidence of a penalty when tagged people ignore a post; tags can share the post with the tagged person's network |
| D5 | LinkedIn in iGaming: friend or foe | SiGMA News | 2 Jun 2025 | sigma.world/news/linkedin-in-igaming-friend-or-foe | iGaming accounts restricted for affiliate-style spam, bonus DMs and promo hashtags |
| D6 | Member Post Analytics API launch | ContentGrip | 22 Jul 2025 | contentgrip.com/linkedin-new-post-analytics-api | Third-party tools can now read member post analytics |
| D7 | CM API access guide (vendor) | singhamandeep.com | 28 Jun / 23 Oct 2026 | singhamandeep.com/linkedin-community-management-api-access | Not for individuals; 1-4 week review; Standard tier needed within 12 months |

---

## 2. Findings

**F1. The feed is now an interest graph, not a network graph.** In March 2026 LinkedIn replaced its separate candidate systems (network activity, trending, collaborative filtering, topic) with one LLM-embedding retrieval model, plus a transformer that ranks posts from each member's sequence of past actions.
Evidence: W2, W3 (12-16 Mar 2026), W4 (Oct 2025), V3, V13.
Confidence: **Official**.
For OFFSTAGE: posts reach people because of the *topic* match, not follower count. A small new account can reach iGaming payments or licensing people it has never met, provided the topic is unmistakable.

**F2. What the model scores.** Passive signals (click, skip, long dwell) and active ones (like, comment, share). Posts that were seen but not engaged with count against a post ("hard negatives"). Engagement counts are read as percentiles, and new posts are embedded within minutes.
Evidence: W3 (ZenML summary of the LinkedIn engineering blog, Mar 2026), V13.
Confidence: **Official**.
For OFFSTAGE: write for dwell time (posts people actually read) and for saves and shares. An impression someone scrolls past is a negative signal.

**F3. The opening must state topic and audience.** In the tested retrieval setup only about the first 60 tokens (roughly 45-50 words) of a post are used to match it to readers. Creators also report that the first 1-3 lines decide the "see more" click.
Evidence: V13 (citing the retrieval paper, Apr 2026), V8, V12, V14.
Confidence: **Creator-tested**, partly Official (the 60-token detail comes from the paper's tested setup as reported by V13; not confirmed in the abstract).
For OFFSTAGE: open with the iGaming specifics, e.g. "PIX payouts in Brazil after licensing" or "Indian payment rails", not a generic life lesson.

**F4. The headline is the biggest profile lever for distribution.** LinkedIn says it uses self-declared industry, skills, experience and geography (W2). A practitioner correction says only about 5 author fields travel with a post (name, headline, company, industry, title). The full profile is used to understand the *viewer*. RvdB reports +20-30% reach in 3 weeks after rewriting his profile around his audience's keywords.
Evidence: W2, V13, V3, V2, V12.
Confidence: **Official** (that profile data is used); **Creator-tested** (5-field detail, size of the effect).
For OFFSTAGE: the host's headline should name the audience and the topic, e.g. "Host of OFFSTAGE: interviews on iGaming payments, licensing and LatAm/India/EU markets". "Podcaster | Founder | Speaker" is the wrong pattern.

**F5. Own one topic lane.** About 80% of posts, and about 80% of the host's own comments, should sit in one main topic plus adjacent subtopics. Off-topic personal posts mostly reach connections. On-topic authority posts reach about 50% outside the network. Using lane keywords inside an adjacent post ties it back to the lane.
Evidence: V3 (RvdB 2026 report), V5, V8, V13, V1.
Confidence: **Data study** (RvdB) plus **Creator-tested**.
For OFFSTAGE: lane = "the business of iGaming: payments, licensing, markets". Avoid general startup or motivation posts.

**F6. Reach fell for everyone; engagement quality rose.** Posts on LinkedIn are up 41% in 3 years, so each post gets less reach (LinkedIn CMO, Mar 2026). RvdB reports about 60% less personal reach than 2 years ago, but more engagement, for about 96% of creators. Others cite reach about -50% and follower growth about -60% year on year. Metricool finds visible likes down but total engagement (clicks, swipes) up about 14%.
Evidence: V17, V3, V8, V10, V4.
Confidence: **Official** + **Data study**.
For OFFSTAGE: do not benchmark against 2023-24 numbers. Measure saves, followers gained, profile views and the share of engagers who are the ideal customer (ICP).

**F7. Small and new accounts got a structural boost.** LinkedIn's retrieval paper reports the largest gains for newer members with weak networks (W4). Creators read this as an advantage for small accounts. Shield's February 2026 median impressions per post: about 479 at 1-5K followers, about 2,143 at 25-50K, about 12,520 at 100K+.
Evidence: W4, V2, V12, V13.
Confidence: **Official** (paper) + **Data study** (Shield).
For OFFSTAGE: a new OFFSTAGE profile or Page is not doomed. Expect a few hundred impressions per post at first; outlier posts are what lift the account.

**F8. Bait, pods and automation are officially demoted.**
- LinkedIn is making pods ineffective, curbing comment automation and unauthorised tools, and reducing "comment to agree" prompts, repetitive low-substance posts and videos that don't match their text (W2).
- Policy forbids pre-agreed liking or resharing (W5).
- A LinkedIn VP said pod content is flagged and its reach limited (V6).
- Data: "DM me" calls to action cut engagement about 75% (D1, citing RvdB).
Evidence: W2, W5, V6, V8, D1.
Confidence: **Official**.
For OFFSTAGE: no "comment PAYMENTS for the report" posts, no engagement groups, and no auto-commenting.

**F9. AI slop is detected and kept in-network.** LinkedIn's systems spot generic, polished, no-point-of-view content (94% correct in initial testing) and automated comments that just restate the post. That content is less likely to spread beyond your network. AI used to help refine your own voice is allowed. Creator estimates of the reach penalty for mostly-AI posts: 30-40% (RvdB), "40% fewer views" (V11). Common tells: em dashes, "it's not X, it's Y", tidy short punchy lines.
Evidence: W1 (May/Jun 2026), V3, V11, V12, V17, V18.
Confidence: **Official** (mechanism, 94%); **Creator-tested** (size of the penalty).
For OFFSTAGE: agents may draft only from real episode material: guest quotes, numbers, named markets. A human must add a point of view and edit every post. Ban stock AI phrasing and em dashes in house style. Never auto-generate comments.

**F10. Comments are distribution, and quality is read.** Thoughtful comments on other people's posts can reach tens of thousands of people (LinkedIn CMO). A comment can appear in your own connections' feeds. Threads where people reply to each other lift reach about 29% (RvdB via D1). One-word or generic comments add nothing. Replying fast in the first hour still helps. Abandoning your posts ("posting and ghosting") hurts.
Evidence: V17, V7, V18, V8, D1.
Confidence: **Official** (CMO) + **Data study** + **Creator-tested**.
For OFFSTAGE: the host or a human team member comments daily on posts by iGaming payments and compliance leaders. Agents can only suggest *targets and angles*, never post comments.

**F11. Saves are the strongest signal.** Data: one save is worth about 5x a like (AuthoredUp/ContentIn). Posts that get saved: frameworks, checklists, data, playbooks. Saves now appear in analytics and in the API (POST_SAVE, POST_SEND).
Evidence: V5, V7, V8, V13, W19.
Confidence: **Data study** + Official (metric exists).
For OFFSTAGE: turn each episode into a savable asset, e.g. "LatAm licensing checklist from our guest" or "5 payment-rail costs in India".

**F12. External links cost reach, and the comment-link trick is dead.**
- A link in the post body cuts median reach about 18.8% (RvdB 2026, 1.3M posts).
- LinkedIn hides comments that contain links under "most relevant", and suppresses them up to 80%.
- RvdB's rule: when the goal is conversion, put the link in the post and accept lower reach.
- Links inside newsletter articles are not penalised.
- One creator (V2) claims link penalties ended. This is contradicted by the data.
Evidence: V3, D3, V8, V14, D1.
Confidence: **Data study**.
For OFFSTAGE: most posts carry no link. A weekly "episode out" post may carry the link in the body. Put episode links inside the newsletter.

**F13. Formats (data, 2025-26).**
- Documents/carousels: AuthoredUp 1.39x reach and 1.30x engagement; Socialinsider 7.0% engagement rate for Pages, the top format; RvdB about 1.4x.
- Multi-image and portrait images do well.
- Polls get high reach (about 1.78x) but low engagement.
- Text-only has recovered.
- Native video on personal profiles currently underperforms (0.86x reach); long videos (3+ min) do better than 30-60 s.
- Link posts are worst for Pages (3.25%).
Evidence: D1, D2, V3, V10.
Confidence: **Data study**.
For OFFSTAGE: the core mix is mobile-designed document carousels of episode insights, plus portrait guest photos with a quote, plus text posts. Video is a supporting format (F14).

**F14. Video: a strategic bet, not a reach hack right now.** LinkedIn boosted video in 2024-mid 2025 while testing the vertical video feed, then normalised it. The video tab is coming out of beta; rollout order per RvdB is US first, then English-speaking markets, then the rest. Expect another boost. LinkedIn's CMO pushes short video with captions and visual hooks. Video uploads were up 36% (Feb 2025). Creators say video copy matters, the first 3 s need a visual hook, and video builds trust.
Evidence: V3, V17, W13, V2, V21, D1.
Confidence: **Official** (direction) + **Data study** (current underperformance).
For OFFSTAGE: post 1-2 native vertical clips a week from episodes, captioned, with the hook stated in the first second. Don't make video the only format. Track watch time.

**F15. Newsletters are a high-value channel for B2B.**
- Every edition triggers an in-app notification and an email from LinkedIn to each subscriber.
- The first edition notifies your whole network.
- Links inside are not penalised; articles are good for Google SEO and AI-search citations.
- RvdB: newsletter articles reach about 25% of subscribers, versus about 6% of followers for normal posts.
- Analytics now show emails sent, open rate and link clicks.
- Profiles and Pages can both run newsletters, several each.
Evidence: V3, V9.
Confidence: **Creator-tested** (mechanics observable; percentages are RvdB's).
For OFFSTAGE: launch a weekly "OFFSTAGE Brief" newsletter (episode recap, market notes, links). Plan the first edition carefully, because it goes to everyone.

**F16. Company Page vs personal profiles.** The same post reaches far more from a person's profile than from a Page; one anecdote puts it at about 15x. Pages still matter: they are the legitimacy check for buyers, their posts get reshared far more (Metricool, over 1,000% more), they can comment as the Page, and employees engaging with Page posts teaches the model who should see them. Page follower growth slowed sharply in 2025 (Socialinsider).
Evidence: V10, V17, V22, V4, D2.
Confidence: **Data study** + Official (B2B Institute analogy via V22).
For OFFSTAGE: run the host (and co-host or guests) as the main voices, and the OFFSTAGE Page as the "greatest hits" plus newsletter plus episodes hub. Posting ratio about 4 profile posts to 1 Page post. The Page reposts the best founder posts.

**F17. Posting cadence.** 2-5 posts a week, spread out. Posting daily or more than once a day can cannibalise reach (claimed up to -45%). Consistency beats bursts. Some posts take off 12-24 hours later or weeks later, so don't delete early flops. Most reach arrives in the first 1-2 days.
Evidence: V8, V1, V20, V10, D3.
Confidence: **Creator-tested** / Data study (frequency figure unsourced).
For OFFSTAGE: about 3-4 posts a week from the host profile, 1-2 from the Page, plus a weekly newsletter.

**F18. Post length and structure.** The best median engagement is at about 2,000-2,500 characters (AuthoredUp, 372k posts). The limit is 3,000. Short lines and skimmable blocks help. Closed questions get 2.7x more comments; open questions grow reach more over time; questions add about 77% more comments (Metricool).
Evidence: D1, V10, W11.
Confidence: **Data study**.
For OFFSTAGE: write 1,200-2,500 character posts with a specific closing question, e.g. "Which PSP failed you in Brazil?", not "Thoughts?".

**F19. Hashtags barely matter.** Posts without hashtags do 5-10% better. Use 0-3; 10+ is reported to cost 30-50% of visibility. Keywords in the copy do the job hashtags used to do.
Evidence: D1, D3, V8, V14.
Confidence: **Data study**.
For OFFSTAGE: use 0-2 neutral tags (#iGaming #Payments), never promotional ones (see the policy section).

**F20. Mentions/tags: only people who are really part of the post.** A tag notifies the person and may show the post to their network. There is no evidence for the claimed penalty when tagged people ignore it. Mass tagging looks spammy. Org mentions need the exact Page name.
Evidence: D4, V15, W16.
Confidence: **Data study** (UT Arlington, 991 posts, via D4) + Opinion.
For OFFSTAGE: tag the episode guest and their company in the episode post (they are likely to reply). Tag no more than 1-3 others.

**F21. LinkedIn Live is now Events-first.** You need more than 150 followers/connections, good standing, and an account or Page at least 30 days old. You must stream through a third-party tool. From 22 Jun 2026 every Live must be scheduled as an Event, even minutes ahead. Events send notifications before, during and after, and organisers can invite (about 1,000 a week, per a creator).
Evidence: W9, V16.
Confidence: **Official** (criteria) + Creator report of LinkedIn's notice.
For OFFSTAGE: a monthly LinkedIn Live roundtable (StreamYard or Riverside, simulcast to YouTube), set up as a LinkedIn Event a week ahead.

**F22. Planned content systems beat one-off posts.** RvdB's 4 pillars from top-post data: Authority 40-50%, Affinity, Proof 10-15%, Demand about 1 in 15-20 posts. His "LinkedIn loop": poll, then authority post, then bridge (webinar or resource), then offer. Others use the TOFU/MOFU/BOFU funnel. Interviewing the expert gives first-hand material, which is the moat against AI.
Evidence: V3, V5, V19, V20.
Confidence: **Data study** (RvdB) + Creator-tested.
For OFFSTAGE: the podcast *is* the content-interview engine. Each episode feeds a loop: a poll on the topic, a guest insight carousel, the episode post, then a newsletter or Live invite.

**F23. Analytics now measure what matters, and the API exposes it.** Member post analytics via memberCreatorPostAnalytics: impressions, members reached, reactions, comments, reshares, saves, sends, link clicks, followers gained, profile views. Page share statistics: organic only, rolling 12 months. Video analytics: watch time, views, viewers.
Evidence: W18, W19, W14, V4.
Confidence: **Official**.
For OFFSTAGE: the reporting agent can pull these to rank posts by saves, follows and ICP engagement, not by likes.

**F24. Automating the website with AI agents is prohibited. Only official APIs are allowed.** LinkedIn bans bots, extensions and AI agents that automate activity or scrape on its website. Approved routes are official APIs and authorised agentic tools via OAuth. Breaking this risks account restriction.
Evidence: W8 (updated about early Dec 2026), W2, V6.
Confidence: **Official**.
For OFFSTAGE: **this is the main design constraint for the LinkedIn agent team.** Agents research, draft, schedule (via API or an approved partner tool) and analyse. They never click, comment, like, connect or DM through a browser on LinkedIn.

**F25. Organic reach is decided per post and can come late.** LinkedIn's CMO confirms randomness: the same post at different times can perform differently. Creators see delayed spikes and second waves weeks later.
Evidence: V17, V1, V2.
Confidence: **Official** + Creator-tested.
For OFFSTAGE: judge formats and topics over 4-8 week windows. Never delete or repost a weak post within 48 hours.

---

## 3. How LinkedIn differs from Instagram, YouTube and Facebook

| Dimension | LinkedIn (2026) | Instagram / Facebook / YouTube (contrast) |
|---|---|---|
| **Algorithm core** | LLM text understanding of post + author headline + viewer profile; dwell, saves, meaningful comments and shares; strong in-network / out-of-network split; demotes bait, pods and AI slop | IG/FB Reels and YouTube are driven mostly by watch-time retention on video; Instagram leans on sends and shares; YouTube on click-through rate plus watch time. Text matters little |
| **What "content" is** | Text-first; documents, images, polls and newsletters all rank; video is growing but is currently below average on reach | Video-first (Reels/Shorts/long-form); carousels on IG |
| **Topic identity** | Account is classified by topic ("topic fingerprint"). Off-topic posts get a smaller bubble; ~80% in one professional lane | Also niche-sensitive, but entertainment and broad hooks travel freely |
| **Trends** | Industry news, regulatory changes, data releases, conference cycles (SiGMA, ICE, SBC), contrarian professional takes. Meme audio does not exist | Trending audio, formats, memes, challenges |
| **Follower growth** | Comes from out-of-network reach on topical authority posts, thoughtful comments on others' posts, newsletters, Events/Lives, targeted connection requests. Connections are mutual; personal profiles beat Pages | Reels/Shorts discovery, collabs, shares; brand accounts can grow well |
| **Post style / SEO** | First 45-50 words must carry topic and audience; 1,200-2,500 characters; skimmable; first-hand numbers, names, proof; a specific question at the end. Keywords in headline and post replace hashtags; articles and newsletters are indexed by Google and AI search | Hook in the first 1-3 s of video; short captions; YouTube SEO via title, description, chapters; IG keywords in caption and alt text |
| **Hashtags** | 0-3, near-zero value; 10+ hurts; no hashtag-follow discovery any more | IG 3-5 relevant; YouTube up to 3 shown above the title; FB minimal |
| **Mentions** | Tag only real participants (guest, their company); exact Page names; tags notify and may extend to their network; never mass tag | IG Collab posts co-publish to both audiences; tagging is more casual |
| **Links** | Body link costs about 19% of reach; link-in-comment is hidden; newsletters carry links freely | IG: no clickable links in captions (bio/stories); YouTube description links are fine; FB link posts also limited |
| **Engagement tactics** | Pods and "comment X" bait demoted officially; reply within the first hour; comment on others daily | Comment-keyword DM automation is normal and allowed on IG (ManyChat); **do not port it to LinkedIn** |
| **Automation** | Website automation (incl. AI agents) prohibited; API posting needs approved access | Meta Graph API and YouTube Data API are more open for business posting |
| **Ads for our niche** | Gambling ads prohibited "of any kind" | Meta and Google allow licensed gambling ads in approved countries with certification |

---

## 4. Platform facts (limits, API, policy)

**Content limits** (Official)
- Post: 3,000 characters (Help 86780). Article/newsletter: 125,000 characters.
- Collapsed preview shows about the first 2-3 lines (creators; about 210 characters).
- Video via API: MP4, 3 s to 30 min, 75 KB-500 MB (the doc also mentions 5 GB, which is inconsistent). One English SRT caption file. Custom thumbnail optional (Videos API, upd. 2 Mar 2026).
- Organic post types via API: text, image, multi-image, video, document, article, poll, celebration. Carousel ads are sponsored-only (Posts API, 13 May 2026).
- Live: more than 150 followers/connections, good standing, account at least 30 days old, not mainland China. Third-party encoder required. Must be a scheduled Event from 22 Jun 2026 (W9, V16).
- Invitations: weekly limits exist but are not disclosed. Breaching them gives about a 1-week block. Free accounts get 5 personalised invite notes a month (W10).

**API access** (Official, Microsoft Learn, read Dec 2026)
- **Share on LinkedIn** (self-serve product): `w_member_social` to post as the authenticated member via `/v2/ugcPosts`. 150 calls per member per day, 100k per app per day. No analytics. This is the simplest legal route to post as the host's own profile.
- **Community Management API** (Pages and analytics):
  - Only registered legal organisations with a commercial use case.
  - Needs a verified business email, legal name and address, website, privacy policy, and verification by a Page super admin.
  - Must be its own app.
  - Development tier: 500 calls per app per day and 100 per member. You must move up to Standard tier within 12 months (vendor D7). Standard tier needs a narrated screencast of each use case.
  - Rejection means creating a new app and reapplying. Review takes about 1-4 weeks (vendor estimate).
  - Not available to individuals.
- **Scopes:**
  - `w_organization_social` / `r_organization_social`: post and read as a Page. Roles allowed: ADMINISTRATOR, CONTENT_ADMIN, DIRECT_SPONSORED_CONTENT_POSTER.
  - `rw_organization_admin`: Page statistics (ADMINISTRATOR).
  - `w_member_social`: post as a member.
  - `r_member_social`: **closed, no new approvals**.
  - `r_member_postAnalytics`: the member's own post analytics.
- **Posts API:** `POST /rest/posts`, headers `Linkedin-Version: YYYYMM` and `X-Restli-Protocol-Version: 2.0.0`. Mentions are written as `@[Exact Org Name](urn:li:organization:ID)` (case-sensitive). Hashtags are plain `#tag`. Create only with `lifecycleState: PUBLISHED`; there is no API scheduling, so schedule in your own system or an approved partner tool.
- **Videos API:** `initializeUpload`, then PUT 4 MB parts, then `finalizeUpload` with the ETags in order. Upload URLs last about 30 days.
- **Analytics:**
  - Organization Share Statistics: organic only, rolling 12 months, DAY granularity. Fields: impressions, unique impressions, clicks, likes, comments, shares, engagement.
  - Member Post Statistics (`memberCreatorPostAnalytics`): IMPRESSION, MEMBERS_REACHED, RESHARE, REACTION, COMMENT, POST_SAVE, POST_SEND, LINK_CLICKS, PREMIUM_CTA_CLICKS, FOLLOWER_GAINED_FROM_CONTENT, PROFILE_VIEW_FROM_CONTENT. DAILY or TOTAL; DAILY is not available for reach, link clicks, followers or profile views.
  - Community Management also covers video analytics (watch time, views, viewers) and follower statistics.
- **Versioning:** monthly versions; 202601 sunsets on 15 Jan 2027, so pin a current version (e.g. 202611) and plan upgrades.
- **Rate limits:** daily, per app and per member, reset at 00:00 UTC. Not published and differ by endpoint; see Developer Portal > Analytics. HTTP 429 when exceeded; email alert at 75% of the app quota.

**Policy** (Official)
- Professional Community Policies: no facilitating purchase of restricted goods or services. **No lotteries, contests, sweepstakes or giveaways.** No artificial engagement or pre-agreed likes and reshares. Paid endorsements need clear disclosure. Synthetic media must be disclosed. Enforcement steps: limit visibility, label, remove, restrict the account; appeals are possible.
- False or misleading but not harmful content is kept from spreading beyond your network (W7).
- Prohibited software: bots, extensions and AI agents that automate or scrape the website are banned (W8).
- Ads: **gambling ads of any kind prohibited**, political ads prohibited, crypto restricted (Ads policy rev. 18 Nov 2025).

---

## 5. Policy checklist for iGaming B2B content on LinkedIn

1. **Frame everything as industry or business content:** payments, licensing, compliance, markets, tech, people. Never as consumer gambling. No odds, tips, "bet now", bonus codes, free spins, casino or sportsbook calls to action. (Restricted goods policy; SiGMA 2025.)
2. **No giveaways, contests, sweepstakes or lotteries** run on LinkedIn, even "win a conference ticket" style (Community Policies forbid them outright).
3. **No winnings screenshots, "easy money" or income-claim imagery.** These read as misleading or harmful (SiGMA 2025; misleading-content policy).
4. **Responsible gambling:** if consumer behaviour comes up, frame it through compliance and RG (e.g. #ResponsibleGaming). Never glamorise gambling or target minors or vulnerable people.
5. **Hashtags:** 0-2 neutral (#iGaming, #Payments, #Compliance). Never promotional ones (#FreeSpins, #CasinoBonus).
6. **No paid LinkedIn ads promoting gambling.** The ads policy bans gambling "of any kind". Whether B2B podcast promotion or Thought Leader Ads for iGaming-industry posts would pass review is **unknown** (see Open questions). Assume rejection and plan organic-only.
7. **Sponsored guests and partners:** if a PSP, platform or operator pays for a segment or post, disclose it clearly (e.g. "Sponsored by X" / "#ad"), per the endorsement rule.
8. **Licensing accuracy:** don't state a market is legal or licensed unless that is verified. Misleading claims get limited.
9. **No engagement pods** (including WhatsApp/Telegram "industry support groups" that agree to like or comment), no automation extensions, and no AI agents operating the LinkedIn website.
10. **Outreach hygiene:** no bulk connection requests, and no pitch-style DMs with bonus or commission wording. Affiliate-style outreach is a known iGaming restriction trigger (SiGMA). Stay well under the invite limits.
11. **AI disclosure and slop:** human-edited, first-hand content only. Disclose synthetic media (e.g. AI voice or face clips of a guest).
12. **Guest consent:** get the guest's OK before clips and quotes go out, and before tagging them or their company.
13. **Market sensitivity:** India's legal position on real-money gaming changed in 2025 and EU/LatAm rules differ by country. Keep posts factual and regulatory, with no promotion of any operator to consumers in a restricted market. (Legal context is not from LinkedIn; flagged for the compliance agent.)
14. **Appeals:** if a post or account is limited, use the official appeal flow. Keep a log of posts, dates and the rule cited.

---

## 6. Myths to ignore

- **"Post at 8 a.m. and get your pod to comment in the first 30 minutes."** The old systems are gone; LinkedIn officially demotes pods (W2, V6). Early real replies still help, but reach often arrives late (V1).
- **"Hashtags drive discovery."** Data: 0 hashtags does slightly better; 10+ hurts (D1, D3).
- **"Put the link in the first comment."** Link comments are hidden under "most relevant" sorting (V3, D3).
- **"Links no longer matter."** Data still shows about -19% reach (D3). Contradicts V2.
- **"Your whole profile is a prompt for every post."** On the content side, mostly the headline, title, company and industry travel with a post (V13). The full profile shapes your *own* feed.
- **"Commenting 50 times a day grows you."** Shallow comments add nothing. A few substantive ones in your lane win (V7, V18).
- **"Video is the algorithm's favourite."** Currently below average for reach (D1, V10). Strategic, not magic.
- **"Scheduling tools, editing a post or deleting flops get you shadow-banned."** No evidence (V8). Use approved tools only.
- **"LinkedIn penalises any AI use."** Officially the target is generic slop, not tools (W1). But heavy AI drafting does read as slop, so keep humans in the loop.
- **"A tagged person who ignores your post gets you penalised."** No evidence (D4). Tag sparingly anyway.
- **"Gender changes reach."** Denied by LinkedIn's CMO: demographics are not ranking factors (V17).
- **"There is a secret 'Topic Authority score' / 'four parallel evaluation systems'."** Unsourced (D3).
- **Exact multipliers** ("saves = 5x", "first sentence gets 3-5x attention", "daily posting = -45%"). Treat as rough vendor estimates, not laws.

## 6b. Open questions

1. **Ads:** would LinkedIn approve Thought Leader Ads or Page boosts for a *B2B iGaming podcast* (no consumer gambling)? The policy text bans gambling "of any kind". This needs a test campaign or a LinkedIn rep's answer.
2. **API eligibility:** is OFFSTAGE (or Harsh's company) a registered legal entity with a business-domain email and a verified Page? Without that, the Community Management API is closed. Fallbacks: Share on LinkedIn (`w_member_social`) for the host profile plus an approved scheduling partner (e.g. Buffer, Hootsuite, Metricool) for the Page.
3. Is `r_member_postAnalytics` self-serve or approval-only, and is it granted to small apps? (The docs don't say.)
4. Has the vertical video tab reached India, the EU and LatAm yet (rollout order US, then English markets, then others)? Check in-app before betting on video.
5. The 60-token retrieval truncation is from a tested setup in the paper. Is it still used in production?
6. How does LinkedIn's systems' handling of restricted goods treat B2B gambling discussion in practice (e.g., posts mentioning casino brands or odds as data)? No official statement was found; monitor post-level limitation notices.
7. Do newsletter first-edition notifications differ for Page newsletters vs personal newsletters?
8. Does the 22 Jun 2026 Live-as-Event rule affect simulcasting a pre-recorded episode premiere?

---

## Appendix: raw notes per source (saved during research)

## Raw notes (to be folded into sections)

V1 Tommy Clark (Compound agency), "How The LinkedIn Algorithm Actually Works", 28 Sep 2026, youtube.com/watch?v=s6KMjhznXqs
- Shift from network (follower/connection) distribution to interest/topic distribution; per-post reach "spiky", high variance; big accounts complain.
- Delayed distribution: posts can pick up 2-24 h later; don't delete early "flops". First-30-min pod/Slack seeding less decisive.
- Barbell: high-production (video, deep research) or very scrappy personal/raw posts win; generic "middle" text posts (AI-like) underperform.
- Pick one niche; LinkedIn reportedly classifies accounts by topic. 3 strong posts/week > 5 average.
- Hook = first 1-3 lines with 2-3 levers (numbers, narrative, newsjacking). Visual "creative is second hook".
- Paid boost ($30/day) for niche ICP posts (Thought Leader Ads style). Cites Metricool study: organic reach ~-10% (unverified).

V2 Lara Acosta, "LinkedIn proved the experts wrong. Here's what works in 2026", 6 Jun 2026, youtube.com/watch?v=e3E83C-Xxn0
- Refers to LinkedIn's 2025 research paper (360Brew-style LLM ranker): old system = many separate scorers; new = one model reading text (profile + post).
- Claims: small accounts benefit most (gap largest for members with few interactions); content matched to interest, not just network.
- Profile treated like a prompt: headline, experience, skills read as text -> specific headline ("I help X do Y") changes who sees posts.
- Connected vs unconnected content (cites LinkedIn senior director of product, Oct 2024): posts reach strangers via network engagement (likes/comments/reposts from your network).
- Relevance over recency: second wave of distribution; weeks-old posts resurface.
- Says links no longer tank reach per LinkedIn (creator claim; data studies disagree — check). Text-only still goes viral. Video works if first 3 s visual hook + strong copy.
- One topic lane + adjacent subtopics; off-topic posts dilute. (Sponsor: her own AI writing tool — bias.)

V3 Richard van der Blom on Resilient Recruiter (Mark Whitby), "How the Latest LinkedIn Algorithm Changes Affect Recruiters", 22 Jul 2026, youtube.com/watch?v=w6V_JYsRp34 (full transcript read, 51k chars)
- Algorithm Insights Report 7th edition released 29 Apr 2026, 300+ pages, 1.3M posts analysed over 6 months; bi-annual now (October update).
- "Brain surgery": relationship graph -> interest graph. Head of product (May 2025): want members relevant, not viral. Less reach, more engagement for ~96% of creators. RvdB personal reach ~60% below 2 yrs earlier; stabilised last 6 months.
- "Topic fingerprinting" (internal term per RvdB): profile is the foundation. He removed foreign-language secondary profiles, deleted irrelevant history, rewrote headline/about/experience around audience + keywords -> +20-30% reach in 3 weeks (anecdote).
- LinkedIn reads ~90 days / ~1,000 actions (clicks, comments, media) to understand you. 1-2 main topics + subtopics; 80% of content AND engagement in lane. Off-topic expertise comments dilute; relationship comments ("congrats") are fine.
- Using topic keywords in post copy ties an adjacent post back to main topic.
- Copying viral off-topic infographics/quotes gets suppressed now.
- 4 pillars (from data, 95% of top posts): Authority/teach 40-50%; Affinity/personal; Proof 10-15% (case studies, collabs); Demand/convert ~1 in 15-20 posts.
- Off-topic personal stories now shown mainly to connections/loyal followers (smaller bubble); on-topic authority posts get ~50% of reach outside network (2nd/3rd degree).
- Links: external link in post suppresses reach (true) but for conversion posts put the link IN the post; LinkedIn now hides comments containing links under "most relevant" sorting -> link-in-first-comment trick is a 2024 tactic.
- Formats: ~60% of posts are text+image. Text-only improved vs last year but risky. Documents ~1.4x above average, underused; must be mobile-designed carousels, not raw PDFs. Polls still get high visibility.
- Video boosted 2024-mid 2025 while testing mobile video feed, normalised by Apr 2026; video tab coming out of beta (rolled US first, then English markets, then rest) -> expect video boost again.
- Newsletters: boosted, links inside articles not punished, good for SEO and AI-search (GEO) citations; RvdB newsletter articles reach ~25% of subscribers vs ~6% of followers for posts; newsletter analytics now show emails sent, open rate, link clicks.
- "LinkedIn loop": poll -> authority post -> bridge post (webinar/resource) -> closing/offer post; voters see next post.
- AI: LinkedIn has AI-writing detection; mostly-AI posts penalised ~30-40% reach (his estimate); tells: em dashes, "here's why", "it's not X, it's Y". Use AI for brainstorming hooks/formatting only. Video DMs for cold outreach have poor response.

V4 Michelle J Raymond (B2B Company Page specialist), "Why LinkedIn Marketers Are Getting This Wrong About 360Brew", 5 Feb 2026, youtube.com/watch?v=Nj8yZyzXi1E (full)
- 360Brew = LLM (~150B params) sitting alongside LinkedIn's many (~14-15) ranking systems; evolution, not replacement; aggregates profile, connections, content, comments together.
- Reach drops ~30-50% from mid-2025 hit everyone incl. big creators; move from reach to relevance.
- New post analytics rolling out: reposts, saves, link clicks in post, followers gained per post — for profiles AND Company Pages.
- Company Pages: same logic; Page should comment as the Page on others' posts (Page advocacy, e.g. beehiiv); employees engaging with Page posts teaches who should see it. "Power of Two" = Page + employee profiles. Employee advocacy better as own voice than bare reposts.
- Frequency/format: no magic number; consistency + on-topic > volume. Can't game; saves/reposts/comments from right people > likes. AI itself not the issue; generic content is.

V5 Chris Donnelly (1.2M followers), "How to Dominate the New LinkedIn Algorithm in 19 Minutes", 18 Feb 2026, youtube.com/watch?v=CM_HDRF4y0s (full)
- 360Brew described as single LLM ranker reading content semantically; content must match author's profile/experience.
- 80% of content in ~3 core topics. Hook = first 1-2 lines gets heavy weighting (his "3-5x processing attention" claim, unverified).
- Saves prioritised; dwell time is the key signal (time spent, not likes). Longer, deeper posts favoured. Low-effort "great post" comments/AI comment automation worthless.
- Formats: infographics/carousels convert best into followers (people dwell + save); video viewed then moved on. Education/framework content > personal stories for scalable follower growth. Name your frameworks (own IP).
- Pre-validate ideas: study outlier posts (5-10x creator's normal) from similar-ICP creators, not giant accounts.
- Funnel: awareness -> education/consideration -> conversion (case study, testimonial; low reach but converts). De-platform to email newsletter / lead magnet.

V6 Scott Aaron, "LinkedIn Is Fighting Back Against Engagement Pods", 2 Feb 2026, youtube.com/watch?v=qVDRVzDJrWE (full; plays an official clip)
- Official (LinkedIn VP Product Gyanda Sachdeva, video ~Jan 2026, replayed): engagement pods violate policy; LinkedIn widening pod detection, flagging artificially boosted content internally and limiting its reach; cracking down on third-party browser extensions/plug-ins that automate engagement (e.g., mass commenting). Penalties: reduced reach or account restrictions.

V7 ContentIn (tool vendor, 250k posts), "LinkedIn's Algorithm Now Reads Your Comments", 28 Mar 2026, youtube.com/watch?v=xhZ6vbRmgLY (full)
- 360Brew reads comment meaning: one-word and generic AI comments ~ worthless/possibly harmful; substantive comments and threads (people replying to each other) are strong.
- Their claimed signal weights: saves ~5x like baseline, substantive comments ~2x (vendor claim, unverified).
- Comment-to-get-freebie posts deliberately cut (claim).
- Thoughtful comments get distributed to your own connections' feeds (cites 620k-post analysis). 5 strategic comments/day in ICP conversations > 50 shallow ones. Where you comment trains your topic cluster.
- CTA shapes comment quality: ask specific question, not "thoughts?".

V8 Harry Long, "The LinkedIn Algorithm Explained (2026 Update)", 31 Jul 2026, youtube.com/watch?v=XbDKE82gRf0 (full; secondary summary of RvdB + LinkedIn eng papers)
- Cites RvdB 2026: reach ~-50%, engagement ~-25%, follower growth ~-60% YoY (baseline drop, not you).
- LinkedIn optimises for time spent / attention, not likes. Only ~1/3 of feed now from connections; ~2/3 interest-matched (claim).
- Don'ts: external link in post ~-19% reach (his figure; alternatives: link in comment — conflicts with RvdB), engagement bait ("comment X and I'll DM") detected/demoted, pods, >1 post/day cannibalises (daily can cut ~45%), 10+ hashtags hurt (use 2-3 max), thin posts.
- Dos: first 2-3 lines before "see more" decide; reply to comments in first hour; write for dwell (short lines, visuals); aim for saves (frameworks/checklists) and real comments; visual formats; 2-5 posts/week consistent; one niche.
- Myths per him: schedulers don't hurt; editing a post doesn't shadowban; deleting weak posts has no penalty.

V9 Daniel Disney, "LinkedIn Newsletters Are BOOMING! Your Complete Guide", 22 Oct 2026, youtube.com/watch?v=4V2nYyKYORQ (full)
- Oct 2026: algorithm pushing newsletters again. Each edition = article + subscriber in-app notification + email from LinkedIn.
- First edition notifies your whole network (connections/followers) inviting them to subscribe -> plan first edition carefully; later editions go to subscribers + feed.
- Individuals and Company Pages can each run multiple newsletters.
- Edition title + header image = the hook in feed; video/meme or bold stat headers beat bland thumbnails. End with explicit ask (react/comment/share) + "about the author" conversion section. AI fine for brainstorming titles.

V10 Metricool, "LinkedIn 2026: What Works on Profiles & Business Pages", 1 May 2026, youtube.com/watch?v=hy380-co01Y (full; data study 670k posts? from 63k accounts, 2 yrs)
- Visible likes/comments down but total engagement (incl. carousel swipes, doc opens, page clicks) up ~14%.
- Most Company Pages didn't grow last year; Page posts reshared >1,000% more than personal posts (trusted to repost); personal profiles get far more comments/interaction -> use both ("surface area"), employees posting in own voice.
- Format mix: images ~49% of posts, video ~25%. Carousels up to ~17x interactions of single image; polls ~3x reach; both underused. Video on profiles: lowest impressions and interactions (Metricool data) — use with a clear job (e.g., trailer to YouTube).
- Posts with a question +77% comments; clear CTA +80%. Most reach in first ~2 days; profiles: much on day 1. Activity peaks 9-12 local.

V11 Alex Alleyne, "Will LinkedIn Penalise AI-Written Posts? What LinkedIn Actually Says", 5 Dec 2026, youtube.com/watch?v=02yfsJi2oK4 (full, short)
- Per LinkedIn Help Center: focus is value, not how content was made; target is "AI slop" (polished but low-effort, no POV). LinkedIn says views of slop-classified content down ~40%; Tim Jurka (LinkedIn eng) wrote classifiers check posts distributed beyond network with ~94% precision. -> VERIFY via web.

## Official written sources read (notes)
W1 LinkedIn News, "Keeping conversations real on LinkedIn" (Laura Lorenzetti, VP/Exec Editor; orig 20 May 2026, newsroom 4 Jun 2026) news.linkedin.com/2026/keeping-conversations-real-on-linkedin
- AI fine to refine language but posts/comments must carry your voice/perspective. "AI slop" = low-effort, polished-looking, no unique perspective. Systems (built with editorial team) target scaled automated comments and replies that just restate the post. AI-seeming no-POV content less likely to spread beyond immediate network. ~94% correct identification in initial testing. 100M+ verified members; filter comments by verified.
W2 LinkedIn News, "How LinkedIn Is Improving the Feed..." 12 Mar 2026 news.linkedin.com/2026/ImprovingTheFeed
- Generative Recommenders + LLMs; uses self-declared industry, skills, experience, geography + engagement over time; in-network and out-of-network. Making pods ineffective; curbing comment automation and unauthorised third-party tools. Reducing repetitive low-substance posts, "comment to agree" bait, videos that don't match the text. Interest Picker test at sign-up.
W3 LinkedIn Engineering, "Engineering the next generation of LinkedIn's Feed" (Mar 2026), via ZenML summary + Search Engine Land 16 Mar 2026
- One LLM dual-encoder retrieval replaces 5 sources (network activity, trending, collaborative filtering, topic-based...). Member embedding = profile (skills, work history, education) + ordered history of engaged posts; post embedding = format, author, engagement counts, text. Hard negatives = posts seen but not engaged. Ranking = causal transformer over sequence of actions: long dwell, click, skip, like, comment, share. Cold start works from profile alone. Embeddings refresh within minutes; trending within minutes.
W4 LinkedIn Professional Community Policies (read 19 Dec 2026) linkedin.com/legal/professional-community-policies
- Restricted goods/services: no content facilitating purchase of dangerous/illegal/restricted goods; cannot use LinkedIn to hold lotteries, contests, sweepstakes, giveaways. Spam: no artificially increasing engagement; don't pre-agree to like/reshare (= pods). Paid endorsements need clear disclosure + ad-policy compliance. Synthetic media of a person must be disclosed. Enforcement: limit visibility, label, remove; repeated -> account restriction; appeals.
W5 LinkedIn Advertising Policies (last revised 18 Nov 2025) members.linkedin.com/legal/ads-policy
- Gambling ads prohibited "of any kind" (incl. sweepstakes). Political ads prohibited. Crypto restricted.
W6 LinkedIn Help "False or misleading content" (a1340752): demonstrably false + harmful removed; false-but-not-harmful content "not eligible for distribution beyond the author's network". Synthetic media needs disclosure.
W7 SiGMA News "LinkedIn in iGaming: friend or foe" 2 Jun 2025: iGaming accounts face extra scrutiny; affiliates/media buyers/mass-connectors get restricted; bonus-style DMs downgraded; promo hashtags (#FreeSpins style) risky; winnings/easy-money screenshots seen as misleading; automation tools (LinkedHelper etc.) detected. (Trade press, not official.)
API (Microsoft Learn, read 19 Dec 2026):
- Community Management API overview: org pages, org posts/comments/reactions, member posts, follower/page/share stats, video analytics (watch time, views, viewers). Development tier (500 calls/app/day, 100/member) -> Standard tier needs screencast per use case; CM API must be on its own app (not combined with other products). r_member_social closed (not accepting requests).
- Posts API (updated 13 May 2026): POST /rest/posts; headers Linkedin-Version YYYYMM + X-Restli-Protocol-Version 2.0.0. Organic: text, image, video, document, article, multi-image, poll, celebration; carousel = sponsored only. Mentions: @[Exact Name](urn:li:organization:ID) (case-sensitive org name); hashtags plain #tag in commentary. Scopes: w_organization_social, r_organization_social, w_member_social, r_member_social (restricted). Org roles allowed: ADMINISTRATOR, DIRECT_SPONSORED_CONTENT_POSTER, CONTENT_ADMIN. lifecycleState PUBLISHED on create (no native scheduling via API).
- Videos API (updated 2 Mar 2026): initializeUpload -> PUT 4 MB parts -> finalizeUpload with ordered etags; MP4; 3 s-30 min; 75 KB-500 MB (field text says 5 GB — inconsistent); 1 English SRT caption file; custom thumbnail optional. Version 202601 sunsets 15 Jan 2027.
- Org Share Statistics: organic only; rolling 12 months; DAY granularity; metrics impressionCount, uniqueImpressionsCount, clickCount, likeCount, commentCount, shareCount, engagement; needs rw_organization_admin with ADMINISTRATOR role.
- Member Post Statistics (memberCreatorPostAnalytics, r_member_postAnalytics): IMPRESSION, MEMBERS_REACHED, RESHARE, REACTION, COMMENT, POST_SAVE, POST_SEND, LINK_CLICKS, PREMIUM_CTA_CLICKS, FOLLOWER_GAINED_FROM_CONTENT, PROFILE_VIEW_FROM_CONTENT; DAILY or TOTAL (no daily for reach/link clicks/followers/profile views). Launched Jul 2025 (ContentGrip 22 Jul 2025).
- Rate limits: per-app and per-member daily, reset 00:00 UTC, not published, per-endpoint; see Developer Portal > Analytics; 429 on breach; email alert at 75% app quota.
- Share on LinkedIn (self-serve product, any dev app): w_member_social to post as the authenticated member via /v2/ugcPosts (text, article, image, video); limits 150 req/member/day, 100,000/app/day. No analytics.
- CM API vetting (MS Learn app review): registered legal organisations, commercial use only; verified business email; legal name/address/website/privacy policy; Page super admin verifies; rejection => new app. Vendor (singhamandeep.com, Jun/Oct 2026): not for individuals; 1-4 weeks review; must reach Standard tier within 12 months.
W8 LinkedIn Help "Create and host LinkedIn Live: Access criteria" (a568503, updated ~2025): >150 followers/connections, good standing, account/Page >=30 days old, not mainland China; no application, triggered by creating an Event; must stream via third-party tool (no native streaming).
W9 LinkedIn News 18 Mar 2026 (B2B Marketing Outlook, YouGov n=1,299 incl. India): 81% B2B CMOs say video speeds sales cycles; BrandLink publisher pre-roll; Top Voices 360; CTV ads.
W10 TechCrunch 4 Feb 2025: video uploads +36% YoY, video creation +100%; full-screen vertical video feed rolling out; creator average watch-time analytics; profile preview + follow from video.

V12 Elmer Lopez, "LinkedIn's 2026 Algorithm Explained (Why Your Reach Dropped)", 27 Aug 2026, youtube.com/watch?v=t1LpccZeRmY (read ~75%)
- Cites study: >half of long LinkedIn posts AI-written, +190% since ChatGPT (Originality.ai-type study). Flagged slop not deleted, just stops reaching out-of-network.
- From LinkedIn retrieval paper: goal is growing "professional interactors" (dwell, comment, repost); gains biggest for members with fewest connections.
- First 1-2 lines shape classification. AI tells: em dashes, "it's not X, it's Y", short complete punchy sentences.
- Headline as targeting: "I help [who] get [outcome]" not stack of titles. "Human test": original POV, real evidence (numbers, names, screenshots), human voice. Client case: 93-96% of reach out-of-network.

V13 Diandra Escobar (Distinctiva agency), "The NEW LinkedIn Algorithm Rules (8 Fixes for 2026)", 10 Apr 2026, youtube.com/watch?v=PxjDCR29aKc (full) — best-sourced creator explainer
- Timeline: 360Brew paper (150B params) posted then withdrawn from arXiv (licensing); Oct 2025 retrieval paper (arXiv 2510.14223, LLM = fine-tuned Llama 3); 12 Mar 2026 eng blog (Hristo Danchev) + corporate announcement + Tim Jurka (VP Eng) post.
- Old: several separate retrieval systems (chronological network, geo trending, collaborative filtering, industry trending, embeddings) — that is why 8am posting/pods/hashtags "worked".
- Correction (via ML practitioner Adam Bird): on the CONTENT side only author name, headline, company, industry, title are encoded; full profile (skills, history) is used on the VIEWER side. Your engagement on others' posts shapes YOUR feed, not your posts' reach. -> Headline is the key profile lever for distribution. (Conflicts with RvdB/Lara "whole profile" claim — treat whole-profile as unproven.)
- Retrieval tested config truncates post text to first ~60 tokens (~45-50 words) for candidate matching -> topic + audience must be in the opening.
- Engagement counts fed as percentiles (popularity correlation 30x, recall +15%): early real engagement lifts percentile; quality not velocity.
- Saves ~5x a like (AuthoredUp analysis). Tim Jurka: exceptional content can reach non-followers interested in the topic; each post has its own path (topic, format, timing).
- Retrieval paper A/B: bigger gains for members with fewer connections. Shield Feb 2026 median impressions/post: 1-5K followers ~479; 5-10K ~774; 25-50K ~2,143; 100K+ ~12,520.

V14 Outside The Golden Cage podcast, "LinkedIn Hashtags Don't Work Anymore", 26 Feb 2026, youtube.com/watch?v=845CjtHmOGw (full)
- Hashtags obsolete; dwell + "see more" clicks matter; use searchable keywords in post, headline, About (LinkedIn SEO); easy-to-answer closing question; first hour still matters; links pull people off-platform (smaller creators feel it more) — put link in post only when the post's goal is conversion.
V15 Ashley Leeds, "Should You Tag People on LinkedIn?", 19 Sep 2025, youtube.com/watch?v=0U1RMuiEvQI (full, short)
- Only tag people who are genuinely part of the post / will respond; mass tagging looks spammy; tagged people can untag themselves, which he believes hurts the post (opinion; ContentIn Nov 2026 found no data for a "tag-ignore penalty").

V16 Scott Aaron, "HUGE Update To LinkedIn Live and Live Events", 30 Mar 2026, youtube.com/watch?v=6F4WSfPfEvQ (full; reads LinkedIn notice)
- LinkedIn notice: from 22 Jun 2026 all Lives must be scheduled as Events in advance (can be minutes ahead); no spontaneous Lives. Event pages give pre/during/post notifications, attendee lists, theater mode.
- Tools: StreamYard, Restream, Riverside (multistream to LinkedIn/YouTube/Facebook; pre-recorded "live" via paid tiers). Event invites: up to ~1,000/week, filter by title/location. Attendees notified 24 h and 1 h before and after.

V17 Uncensored CMO (Jon Evans) with Jessica Jensen, LinkedIn CMO, 4 Mar 2026, youtube.com/watch?v=9XHB_HnBZmA (read ~70%: intro + all algorithm/creator/marketing sections) — OFFICIAL voice
- Posts up 41% in 3 years -> organic reach per post down (supply). Algorithm adjusted constantly; same post at different times performs differently (supply/demand randomness).
- AI-written posts are "quite noticeable"; AI fine as assist, over-reliance makes everything sound same. Gender/race not ranking factors.
- Her creator advice: have a point of view; short-form video, captions, visual hooks; reply to comments ("secret sauce"); comment thoughtfully on others' posts (comments can get tens of thousands of impressions); build network deliberately.
- Employees: leaders/staff should post in own personality, low production (phone, 3 min). Host's anecdote: personal profile ~15x reach of same-size Company Page.
- Paid/partner: BrandLink (creator/publisher video ads), Thought Leader Ads (promote employee/creator posts), ~20,000 events hosted on LinkedIn weekly.

V18 Scale SEE with Jasmin Alić (~400k followers), "World's #1 LinkedIn Expert on What Actually Works in 2026", 23 Oct 2026, youtube.com/watch?v=CYYKnrTL6Ns (full)
- Activity > post count: comments, replies, DMs. "Posting and ghosting" (scheduling then absent) is the main failure. Strategic commenting fixes low organic reach. LinkedIn prioritises connections over followers (his view) -> DMs with connections.
- >50% of LinkedIn content AI (stat he repeats) -> easy to stand out with real stories/ops/behind-the-scenes. He uses zero AI for writing.
- "You're not becoming an influencer, you're influencing decision makers in your industry."

V19 Tommy Clark (Compound), "Learn 97% of B2B LinkedIn Content Strategy in Under 16 minutes", 2 Nov 2026, youtube.com/watch?v=FHNXdlb6pMw (full)
- Content ecosystem: 2-3 voices (CEO + co-founder + ICP-credible exec), each targeting one segment/goal; CEO title confers attention.
- "Golden question": one sentence on why ICP follows this account; avoid positioning drift (audience of peers vs buyers).
- Content-market fit = product relevance x credibility x exec interest. Funnel TOFU (reach) / MOFU (authority) / BOFU (case study, testimonial; one case-study video booked 60+ demos).
- Content engine: bi-weekly 45-min content interview + async voice notes -> first-hand material is the moat vs AI. (Maps directly to OFFSTAGE: podcast episodes = interviews.)
- Idea = topic x format; savable (frameworks/templates) or sharable (polarising takes); "would my ICP share this in their team Slack?". Formats: tweet-style screenshots, workflow infographics, screenshot memos.
- Weekly review of outliers (5-10x avg) and whether engagers are ICP; ~20 targeted connection requests/day to ICP to fix audience mix (his number, not official).

V20 Lara Acosta, "The NEW LinkedIn Strategy you need to Blow Up in 2026", 26 Aug 2026, youtube.com/watch?v=JDZYNJQOee0 (read ~45%)
- Cites early-2026 report: 1.3B members; share who post rose from ~1-2% to ~3-5% -> competition still low but rising.
- "4-3-2-1": ~4 posts/week (Tue, Wed, Thu, Sun); pillars educate (Problem-Agitate-Solution, practitioner language) / storytell-document (building in public, specific numbers, screenshot as hook) / sell. Format matters less than strategy. Low-polish imperfect writing reads as human.

V21 Mark Firth, "The Ultimate Guide to LinkedIn Video for 2026", 12 Jun 2026, youtube.com/watch?v=OsIOAwGhWL4 (full; sponsored by Descript)
- Low-production wins: screen shares, desk takes, reacting to industry news. Plan hook + 3-5 points before filming.
- Repurpose one 10-min video -> 3-4 vertical clips + written post + newsletter draft. Twice/week, 90-day commitment; algorithm needs data to find viewers; first ~10 seconds retention matter.

V22 Michelle J Raymond, "LinkedIn Company Page vs Profile: Where Should Your Business Post?", 26 Aug 2025, youtube.com/watch?v=o6ogoHiRM48 (read ~75%)
- Same post goes further on a profile than a Page — not disputed. Ty Heath (LinkedIn B2B Institute) analogy: profile = front door (discovery), Company Page = living room (legitimacy check when buyers research). Don't leave Page a "ghost town".
- "Power of Two": consistent branding/CTA across profile + Page; Page comments on and reposts founder's best posts ("greatest hits"); solo/small business ~4 profile posts : 1 Page post. Separate Page for a podcast is a valid pattern.
