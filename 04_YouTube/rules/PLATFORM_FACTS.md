# YouTube platform facts (dated, sourced; checkers use these numbers)

Re-check monthly (YT-02 platform watch). A change here is a proposal the owner approves.

| ID | Fact | Source (read) |
| --- | --- | --- |
| YF-01 | Data API: 10,000 units/day per project by default for most calls; videos.insert and search.list each have their OWN bucket of 100 calls/day (1 unit each). The old "1,600 units per upload" is outdated. | developers.google.com/youtube/v3/determine_quota_cost (updated 3 Dec 2026, read 28 Dec 2026); V #7 |
| YF-02 | thumbnails.set 50, videos.update 50, playlistItems.insert 50, captions.insert 400, captions.list 50, most list calls 1 unit. Quota days reset at midnight Pacific. | same |
| YF-03 | Uploads from unaudited API projects may be locked to private (the old rule for projects created after 28 Jul 2020; no longer on the videos.insert page): check the project's audit status before going live and test one unlisted upload. Our sender reports a forced-private upload as an owner step. | V "Still open" 4; developers.google.com/youtube/v3/docs/videos/insert |
| YF-04 | Scheduled publish: status.privacyStatus = private with status.publishAt (ISO 8601); YouTube makes it public at that time (no PC needed). | videos.insert / Video resource reference |
| YF-05 | Postiz YouTube settings: title (2-100 characters), type public/private/unlisted, selfDeclaredMadeForKids yes/no, thumbnail, tags (500 characters in all, +2 for a tag with a space). No publishAt, captions, playlist or paid-promotion field: Postiz publishes at the slot itself. | gitroomhq/postiz-app youtube.settings.dto.ts (read Dec 2026) |
| YF-06 | Title 1-100 characters; no "<" or ">" in title or description; description 5,000 bytes. | Data API Video resource |
| YF-07 | Tags 500 characters in all. Hashtags: the first 3 show above the title; more than 60 = all ignored; none in titles. | YouTube Help; A1 F14 |
| YF-08 | Chapters: first at 00:00, at least 3, ascending, each at least 10 s. | YouTube Help; A1 F14 |
| YF-10 | Shorts: up to 3 minutes, square or vertical. | YouTube Help (Oct 2024 change); A1 F12 |
| YF-11 | Videos over 15 minutes and custom thumbnails need a verified channel (phone). | YouTube Help "Verify your account" |
| YF-12 | Upload max 256 GB or 12 hours. | YouTube Help |
| YF-13 | Thumbnails: JPG/PNG (GIF/BMP allowed), at most 2 MB, 1280x720 recommended, minimum width 640, 16:9. | YouTube Help |
| YF-14 | Public views count from the first frame since 24 Aug 2026; report engaged views. | A1 F19 |
| YF-15 | End screens, cards, Test & Compare, the paid-promotion tick and pinning a comment have no Data API: Studio only (owner steps). | Data API reference (no such fields) |
| YF-16 | YouTube Analytics API: audienceRetention report (elapsedVideoTimeRatio, audienceWatchRatio, relativeRetentionPerformance) per video; thumbnail impressions and click rate where the API offers them, else the owner's Studio screenshot. | developers.google.com/youtube/analytics |
| YF-17 | OAuth consent screen in "Testing": Google expires refresh tokens after 7 days; publish it ("In production") after the first sign-in works. | Google Identity OAuth docs |
