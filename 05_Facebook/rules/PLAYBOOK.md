# Facebook playbook (how we grow a B2B Page on Facebook)

Digest of `02_Common_Teams/knowledge/platforms/FACEBOOK.md` and its sources (F1, F2, F3, FBR, V), applied through each
account's profile. Rule IDs FP-xx are what reviews cite. Account facts (hosts and their name keywords and hashtags,
niche pack, regions, language, timezone, Page, episode link) come from the profile (D-27).

## §1 Reach and audience
- FP-01 Recommendations are most of the reach (unconnected sources about 37% of US Feed views vs about 15% from followed Pages): write for non-followers. The audience is older and more professional than Instagram's: plain, explanatory tone.
- FP-02 Keep to about three topic buckets (pillars, FB-08); a broad clickbait hook that pulls the wrong viewers earns low survey scores.

## §2 Hooks and captions
- FP-03 Topic clear within 2 s: on-screen text from frame 1 (at most 8 words, the owner's model burns it in) says the same as the spoken hook and caption line 1. No greeting, no logo intro.
- FP-04 Caption line 1: the complete hook in 125 characters or fewer, with the search phrase (Facebook search and Meta AI read it). The checker blocks a miss.
- FP-05 Reels, videos and albums: 30-60 words (hard 15-120; a full video up to 150); text and photo posts under 30 words (hard 80); a background post 130 characters at most. At most one honest, specific question.
- FP-06 Covers: a real, idle, lightly smiling frame with guest and host, shoulders in view; at most 3 words of cover text (FB-19).

## §3 Hashtags, mentions, alt text
- FP-07 0-3 CamelCase topic hashtags at the end (they help classification a little, no reach lift); the host's name tags do not count; never gambling tags.
- FP-08 @mention only Pages that are in the content (at most 3; the API cannot mention personal profiles). Alt text on every image: 1-2 sentences, never a keyword list.

## §4 Formats and length
- FP-09 Every video is a Reel; run the length test (under 30 s, 30-60 s, 60-90 s, full) and judge by views per post and view time (FB-28). One full episode per episode as a native video (FD-03).
- FP-10 Mix reels with text posts, quote cards and albums (they still engage on Pages); Stories on 3-5 days a week (they do not count in the ramp).

## §5 Plan and cadence
- FP-11 Mix about 70% educational, 20% engagement, 10% direct asks; no direct asks in the first 8-12 weeks.
- FP-12 At least 2 h between feed posts of one region; weekday mornings in each region's own time first; Saturday is weakest; after 4 weeks the Page's own active-audience data. (Code: the slot list is thinned to spread the day's posts, publisher.thin; the 2 h gap is a planning rule the writer and fb-manager check, not a hard block. The Reels API 30/24 h limit is a hard check in src/fb/sender.py.)
- FP-13 The ramp (FD-01): 3 a day in weeks 1-2, 6 a day in weeks 3-4, then up to `posts_per_day` while views per post hold.

## §6 Originality and crossposting
- FP-14 Our own clips only, uploaded natively with a Facebook caption (FD-02); never the identical file twice on the Page; a winner comes back only as a re-cut with a new opening after 30+ days.

## §7 Community
- FP-15 Reply in the first 2 hours that matter (drafts twice a day, the owner approves); Messenger inside 24 h (FD-04); leads tagged for the owner.

## §8 Links
- FP-16 Link posts get the least reach: the episode link only on the 2 big posts a month (FD-05); otherwise the Page's action button and a pinned Featured post carry it.

## §9 Measure
- FP-17 Non-follower views and shares over follower count; a 28-day review; topics judged against competitor outliers first (FB-29).
