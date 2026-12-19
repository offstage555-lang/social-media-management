# Instagram Metrics Dictionary

Every analyst and every report uses these exact definitions. If two agents use different maths for the same word, the numbers are useless. Owner: IG-09 Metrics Collector (definitions) and IG-00 (approval of changes).

## 1. Snapshot rule

A post's numbers change for days. Numbers are only compared at the same age.

| Snapshot | When | Used for |
|---|---|---|
| S1 | 1 hour after publish | Early test-group signal for reels (skip rate, first shares) |
| S24 | 24 hours | Daily check, spike detection |
| S72 | 72 hours | Main comparison point for posts and reels |
| S7 | 7 days | Final score for weekly reports |
| S28 | 28 days | Evergreen and search value, monthly review |

Never compare a 3-day-old reel with a 3-week-old reel.

## 2. Core ratios (always "per reach", never raw counts)

| Metric | Formula | Why it matters |
|---|---|---|
| Sends per reach | shares (sends) ÷ reach × 1,000 | Strongest signal for non-follower reach (PLATFORM_FACTS F1) |
| Likes per reach | likes ÷ reach × 1,000 | Ranking signal, mainly with followers |
| Saves per reach | saves ÷ reach × 1,000 | Lasting value, key for carousels |
| Comments per reach | comments ÷ reach × 1,000 | Conversation; check quality, not only count |
| Follows per reach | follows from the post ÷ reach × 1,000 | Conversion to audience |
| Profile visits per reach | profile visits ÷ reach × 1,000 | Interest in the account |
| Non-follower share | reach from non-followers ÷ reach | Discovery strength |
| Reach source mix | % of reach from Reels, Home, Explore, Profile, Hashtags, Search, Other | Where distribution came from |

## 3. Reel watch metrics

| Metric | Definition |
|---|---|
| Views | Instagram's "views" metric (replaced plays and impressions, F6) |
| Average watch time | Total watch time ÷ views, in seconds |
| Percent watched | Average watch time ÷ reel length |
| Skip rate | reels_skip_rate: share of views that left in the first 3 seconds |
| 3-second hold | 1 − skip rate |
| Replays | Only if Instagram shows it; never estimated |

## 4. Story metrics

Completion = viewers of the last frame ÷ viewers of the first frame. Per frame: taps forward, taps back, exits, replies, sticker taps. A frame with exits above 2x the sequence average is a "leak frame".

## 5. Baseline (what is "normal" for us)

- Baseline = the median (not the average) of the last 20 posts of the same format at the same snapshot.
- Fewer than 10 posts of that format: write "no baseline yet" and do not call anything a winner or a flop.
- Performance index = post value ÷ baseline. 1.0 = normal. 2.0 or more = outlier high. 0.5 or less = outlier low.
- Competitor baseline = the same median for that competitor's own last 20 posts of that format.

## 6. Winner and loser rules

- A post is a "winner" only when its index is 1.5 or more on sends per reach or average watch time, not on likes alone.
- One post is a signal. A pattern needs at least 3 posts showing the same thing.
- Before calling a cause, rule out: posting time, collab, paid boost, a share from a big account, a news event, a trial reel.

## 7. Account metrics

Followers, follows, unfollows, net follows, total views, account interactions, reach, profile visits, link taps. Always weekly and per 28 days, with the same period last month next to it.

## 8. Data hygiene rules

1. Every row has: date and time (account time zone from PROFILE.md), post ID, format, snapshot, source (API or screenshot).
2. Missing numbers are left empty and marked "not available", never filled with 0 or a guess.
3. Boosted (paid) posts are flagged. Their organic and paid numbers are never mixed.
4. Reels crossposted to Facebook: Instagram views and combined views are separate columns.
5. Time zones: stored in the account's main time zone, converted only in the timing report.
