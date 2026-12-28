# LINKEDIN: what is different here (digest for a future LinkedIn team)

Read this first if you build or run the LinkedIn team (`06_LinkedIn/`, not built yet; no work there without the owner's yes). It sums up our research in plain words; the detail sits in the source files.

Account context (D-27): read the account's profile (`accounts/<a>/config.json`: niche, niche pack, audience regions, language, timezone) and apply only what fits it. The notes below were researched for the example account OFFSTAGE (examples/accounts/offstage: B2B iGaming interview podcast; audience in EU/UK, LatAm and North America. Not India: the sources include India timing and "silent reader" notes; skip those for the example account. LinkedIn is the most natural platform for this audience (payments, licensing, compliance, operator people).)

Evidence tags: **[Official]** LinkedIn newsroom, help, engineering papers, Microsoft Learn docs, LinkedIn staff on record · **[Verified]** checked in `research/cross_platform/V_verification.md` (number given) · **[Data]** third-party study · **[Creator]** creator or agency test/report · **[Opinion]**.

Source keys (under `../research/`): L1 = `linkedin/L1_algorithm_policy_api.md` · L2 = `linkedin/L2_growth_distribution.md` · L3 = `linkedin/L3_craft_seo.md` · RLI = `linkedin/R2_li_deeper.md` · V = `cross_platform/V_verification.md` · R3D = `cross_platform/round3_good_bad/R3_D_clips_longform.md`.

---

## 1. How reach works
- The feed is an interest graph: since March 2026 one LLM-based retrieval model plus a ranking model built on each member's past actions. Posts reach people by topic match, not follower count; small new accounts got the biggest gains in LinkedIn's paper. [Official] (L1 F1, F7)
- The model scores dwell, clicks, skips, likes, comments and shares; posts seen but scrolled past count against the post. [Official, via summary of the engineering blog] (L1 F2)
- Only about the first 45-50 words of a post were used for matching in the tested setup; creators also say lines 1-3 decide the "see more" click. State topic and audience at the top. [Creator + partly Official] (L1 F3)
- Only a few author fields travel with a post (name, headline, company, industry, title), so the host's headline must name the audience and topic. [Official that profile data is used; detail Creator] (L1 F4)
- Own one lane: about 80% of posts and comments in "the business of iGaming: payments, licensing, markets". On-topic posts reach far outside the network; off-topic personal posts mostly stay with connections. [Data + Creator] (L1 F5)
- Reach is down for everyone (more posts on the platform) while engagement quality rose; don't compare with 2023-24 numbers. [Official + Data] (L1 F6)
- Generic AI-looking posts and automated or restating comments spread less outside the network (classifiers about 94% right in testing). [Verified, V #20] (L1 F9)
- Saves are the strongest signal in vendor data (one save worth about 5 likes; treat as rough). Frameworks, checklists, data and playbooks get saved. [Data] (L1 F11)
- Comments are distribution: substantive comments on others' posts can reach many people; reply fast in the first hour; don't post and vanish. [Official + Data] (L1 F10)
- Reach can arrive late (12-24 h or weeks later); don't delete early flops. [Official randomness + Creator] (L1 F17, F25)

## 2. Formats and length
- Document carousels are the top format in several data sets (about 1.3-1.4x reach); multi-image and portrait images do well; text-only has recovered; polls get reach but little engagement; link posts are worst for Pages. [Data] (L1 F13)
- Carousels: sources disagree on slide count (6-9 in RLI N16, 8-12 in L3 R16). Use 6-12, 1080x1350, a claim on the cover, one CTA on the last slide. (RLI N16; L3 §3 R16)
- Native video on personal profiles currently underperforms for reach; it is a trust format (guest clips, host to camera), not the main reach format. Long videos (3+ min) do better than 30-60 s in one data set; video clips 45-120 s in our checker rule. [Data + Creator] (L1 F13, F14; RLI N16; L3 R17)
- Interview clips for LinkedIn: 4:5, cut for usefulness (pricing, deal mechanics, hiring, failure post-mortems), restrained captions, a 5-6 s setup is acceptable. [Opinion] (R3D 7.3 rules 11, 19; `../clips/CLIP_RULES.md` CL-59)
- Post text: best median engagement around 2,000-2,500 characters (limit 3,000); our checker targets 900-2,200 for text posts and 300-1,200 for carousel or video posts. [Data] (L1 F18; L3 R1)
- Newsletters: each edition triggers an in-app notification and email to subscribers; the first edition notifies the whole network; links inside are not penalised. [Creator, mechanics observable] (L1 F15; RLI N8)
- Company Page vs person: the same post reaches far more from a person's profile. Run the host as the main voice; the the brand Page is the media brand and hub, reposting the best posts (about 4 profile posts to 1 Page post). [Data + Creator] (L1 F16; RLI N7)

## 3. Hooks (first lines)
- Core claim and topic keyword in the first 140 characters; line 1 is 10 words or fewer, not a question, no emoji. [Creator / house checker] (L3 §3 R2-R3)
- The hook contains at least one specific: a number, a named person or company, a date, or a proof item. [Creator] (L3 §3 R4)
- Niche jargon the buyer knows is fine here (unlike IG/YouTube), because the goal is the right few readers. (library row 280; L1 F5)
- Patterns: `../hooks/HOOK_BANK.md` (LI column; call-out hooks are strongest on LinkedIn).

## 4. Captions, keywords and SEO
- Keywords in the copy do the job hashtags used to do. Short paragraphs (3 lines max at mobile width); 3 emojis or fewer; no Unicode bold. [Data + Creator] (L1 F19; L3 R5-R7)
- End with a specific question ("Which PSP failed you in Brazil?"), not "Thoughts?". Questions add comments in vendor data. [Data] (L1 F18)
- Ban stock AI phrasing (contrast frames, "here's the thing", "delve", "landscape", em dashes); draft only from real episode material and have a human add a point of view. [Official mechanism + Creator] (L1 F9; L3 R14; RLI N4, N5)
- Newsletter articles are good for Google and AI-search citations. [Creator] (L1 F15)

## 5. Hashtags
- Posts without hashtags do slightly better; 10+ is reported to cost visibility. Use 0-2 neutral tags (#iGaming, #Payments, #Compliance), never promotional ones (#FreeSpins, #CasinoBonus). [Data] (L1 F19, §5 item 5; L3 R8)
- **Host's name (D-25 via the profile, PLAYBOOK §6a).** Every post where a host from the profile hosts or appears names the host in the copy (the host's full name keyword; a shorter keyword once more where natural) and adds the host's name hashtags (example account: #HarshRajPandey #HarshPandey. These two name tags are not topic tags and do not count in the 0-2 above (at most 4 in all). Tag his LinkedIn profile on episode posts from the company page. [Owner rule]

## 6. Mentions, tags and Collaborative Posts
- Tag only people really in the post (guest and their company); 1-3 others at most. No evidence for a penalty when tagged people ignore it, but mass tagging looks spammy. Company mentions need the exact Page name. [Data + Opinion] (L1 F20)
- Collaborative Posts (23 Jul 2026): up to 5 collaborators (members or Company Pages), each must accept, almost all formats. [Verified, V #21] Public-only posts, creator-only edits and split analytics come from a trade report only. [V #21]
- Because the collaborator can't edit, the guest approves the exact text before the invite; draft a suggested first comment for the guest. [Creator] (RLI N1; CLIP_RULES CL-51)
- Guests should @-tag the the brand Page; only posts that tag the Page can later be promoted as Thought Leader or partnership ads. [Official UI shown by a creator] (RLI N2)
- Guest consent before clips, quotes or tags go out. (L1 §5 item 12)

## 7. Links
- No official LinkedIn statement on link penalties. Data studies say a body link cuts median reach about 19%, and link comments are hidden under "most relevant" sorting; another study blames only the preview card. [Not found officially, V #23] (L1 F12)
- Working rule: main posts use native media; episode links go in the newsletter, Featured section, DMs or a weekly "episode out" post; log reach for link vs no-link posts for 20 posts before fixing the rule. [V #23]

## 8. Timing and cadence
- Best times conflict: one global study (4.8M posts, local time) finds weekdays 3-8 pm strongest; US-centric sources say Tue-Thu 8-11 am in the audience's time zone. Test both for 6 weeks. [Data] (L2 §4)
- For EU/UK plus the Americas, an EU afternoon slot (about 15:00-17:00 CET) also hits Brazil late morning and Mexico morning; an EU morning slot (about 09:00-10:00 CET) serves Page posts. Shift one hour in EU summer time. Ignore the India-morning slot in L2. The host must be free for the hour after posting. [Opinion, derived] (L2 §4)
- Cadence: host 3-4 posts a week (Tue-Fri), max 1 a day; Page 3-5 a week, never several a day; no two posts within 24 h; newsletter biweekly or weekly; Live monthly. [Creator] (L1 F17; L2 §4; L3 R20)
- Host comments: about 8-20 substantive comments a day in the lane, written by a human. (L2 §4; L1 F10)
- Wait for 30-40 posts before comparing hook types; reach benchmarks are now very low. [Creator] (RLI N15)

## 9. What to measure
- Saves, sends, followers gained, profile views, and the share of engagers who are the ideal customer (role, company, market); not likes. [Official metrics + Data] (L1 F6, F11, F23)
- Member post analytics via API: impressions, members reached, reactions, comments, reshares, saves, sends, link clicks, followers gained, profile views. Page share statistics: organic only, rolling 12 months. Video: watch time, views, viewers. [Official] (L1 F23, §4)
- Inbound DMs, guest requests and meetings are the business result. A post with few impressions but all-ICP engagers can be a win (library rows 53, 280). (RLI N12; L1 F6)

## 10. Live and Events
- Live needs 150+ followers/connections, good standing, an account or Page 30+ days old, and a third-party streaming tool; access comes from creating an Event with "LinkedIn Live" format. [Verified, V #25] The "must be an Event from 22 Jun 2026" date is a creator report. [V #25] (L1 F21)
- Plan a monthly Live roundtable set up as an Event a week ahead (simulcast to YouTube). [Opinion] (L1 F21; RLI N9)

## 11. Verified facts vs creator claims
| Claim | Status | Where |
|---|---|---|
| Generic AI-looking posts and restating comments spread less | Confirmed (newsroom) | V #20 |
| "Seems like AI slop" button; private author flags | Partly (CPO's own post via press) | V #20 |
| Collaborative Posts: up to 5, must accept, most formats | Confirmed; edit/analytics details trade report | V #21 |
| Page invite credits changing; no number published; employees 30/month, other members 50/month for Pages under 5,000 followers | Partly | V #22 |
| Body link costs about 19% reach | Not found officially (data study) | V #23 |
| Share on LinkedIn API (`w_member_social`, 150 calls/member/day); Community Management API only for registered organisations | Confirmed; "12-month deadline" and "1-4 week review" are vendor estimates | V #24 |
| Live access criteria | Partly | V #25 |
| Exact multipliers ("saves = 5x", "daily posting = -45%") | Vendor estimates | L1 §6 |
| Pods, "link in first comment", "hashtags drive discovery" | Myths | L1 §6 |

## 12. API and automation limits
- Host profile: Share on LinkedIn (`w_member_social`) is enough to post as the member; 150 calls/member/day, 100k/app/day; no analytics, no Page posting. [Verified, V #24]
- Company Page by API needs the Community Management API: a registered legal organisation, verified business email, Page super admin verification and a dedicated app; Development tier 500 calls/app/day. If the brand has no legal entity, post to the Page through an approved partner (e.g. Buffer) or by hand. [Verified, V #24]
- Buffer's API can publish to LinkedIn profiles and Pages (3,000 characters) and add a first comment. [Verified, V #27]
- We do not use Buffer: every scheduled post on every platform goes through our self-hosted Postiz (owner decision D-20, 25 Dec 2026; `03_Instagram/tools/postiz_publish.py`, `INSTALL_GUIDE.md`). The Buffer line above is kept as research.
- Posts API has no scheduling: create only as PUBLISHED and schedule in our own system or a partner tool. Pin a current monthly API version (202601 sunsets 15 Jan 2027). Video by API: MP4, 3 s to 30 min. [Official] (L1 §4)
- **Main design limit:** bots, extensions and AI agents that automate or scrape the LinkedIn website are banned. Agents research, draft, schedule via API or approved tools, and analyse; they never click, like, comment, connect or DM through a browser. [Official] (L1 F24)
- `r_member_social` is closed to new apps. (L1 §4)

## 13. Things NOT to do
- No consumer-gambling framing: no odds, tips, "bet now", bonus codes, free spins, winnings screenshots or income claims. [Official policy] (L1 §5 items 1, 3)
- No giveaways, contests, sweepstakes or lotteries, even "win a conference ticket". [Official] (L1 §5 item 2)
- No paid ads promoting gambling (banned "of any kind"); whether B2B podcast promotion would pass is unknown, so plan organic-only. [Official] (L1 §5 item 6)
- No engagement pods (including WhatsApp/Telegram "support groups"), no "comment X to get the report" posts, no "DM me" CTAs, no auto-commenting. [Official + Data] (L1 F8, §5 item 9)
- No bulk connection requests or pitch-style DMs with commission wording. (L1 §5 item 10)
- No unedited AI drafts and no invented numbers; every post has a first-hand specific checked against the transcript. (L1 F9; L3 R12; RLI N5)
- Disclose sponsored segments and synthetic media (AI voice or face of a guest). [Official] (L1 §5 items 7, 11)
- Don't state a market is legal or licensed unless verified. (L1 §5 item 8)

## Change log
- 24 Dec 2026: created from L1, L2, L3, RLI, V, R3D.
- 25 Dec 2026: host's name keywords and hashtags (owner rule, PLAYBOOK §6a).
