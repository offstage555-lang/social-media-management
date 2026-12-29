# Facebook team decisions

The one decision log is `03_Instagram/docs/DECISIONS.md` (D-34 builds this team). The owner's answers to the five open
questions of the Facebook plan (29 Dec 2026, "the recommended defaults for all 5") are the team's FD decisions:

| ID | Question | Decision | Where in code |
| --- | --- | --- | --- |
| FD-01 | Volume: 400-500 a month at once, or ramp? | **Ramp:** 3 feed posts a day in weeks 1-2, 6 a day in weeks 3-4, then up to the profile's `posts_per_day` (max 16) only while views per post hold (+2 a day a week when last week's views per post are at least 80% of the two weeks before; -2 under 60%). Stories do not count (one story slot a day on top). Profile `platforms.facebook.ramp` on/off, `ramp_start`. | `src/fb/ramp.py`; the publisher's day cap (`post_check.day_cap`, engine `publisher.day_cap`); `plan_check.py`; the packaging prompt |
| FD-02 | Crosspost: Instagram auto-share or native upload? | **Native upload via Postiz with a Facebook caption** (own approval, own keywords); Instagram's "Share to Facebook" stays off (an owner step; question FQ-autoshare). | FB-09, FB-14; `fb_jobs.owner_todo` |
| FD-03 | Full episodes on Facebook? | **Yes, one per episode as a native video** (Postiz `/videos`), plus 60-90 s cuts in the length test. | FB-13 (`script_check`: one full row, one 60-90 s cut), FB-16, FB-28 |
| FD-04 | Messenger replies? | **Yes, drafts only**, the owner's yes, inside the 24-hour window (no Human Agent tag); Groups stay with the owner by hand. Profile `platforms.facebook.messenger` on/off. | `src/fb/community.py` (window from the last message), FB-25 |
| FD-05 | Links (free Page ~2 a month)? | **Only the episode link, only on 2 big posts a month**; the Page action button and a pinned post otherwise; no Meta One purchase. Profile `platforms.facebook.links_per_month` (default 2). | `post_check.link_problems` (counted from the senders' logs) |
| FD-06 | Ads and boosts | Not in scope: never by the team; the owner's own decision after legal review. | FC-14, `compliance_check.py`, `plan_check.py` |
| FD-07 | The Graph API fallback sender | An exception to D-20 (like D-29 for YouTube), only when the profile's `platforms.facebook.sender` is `api`: the same ledger, guards and PAUSE. | `src/fb/sender.py`, `tools/fb_publish_api.py`, NEEDS `API_SENDER` / `POSTIZ_SENDER` |
