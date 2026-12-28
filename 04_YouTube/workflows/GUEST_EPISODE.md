# Guest episode, end to end (times in the account's timezone)

| Step | Who | What | Where |
| --- | --- | --- | --- |
| 1 | Owner -> CUE | "Guest confirmed: <name>, <LinkedIn URL>" (+ any profile PDF he saved himself in INPUT/04_GUESTS/<slug>/) | chat |
| 2 | CUE (Python) | `tools/guest_intake.py` writes the guest card; the URL is an identifier only (YC-04) | inputs/guests/<slug>.md |
| 3 | yt-producer | guest research from public sources + owner files; "Missing info" to CUE | research/YT_guest_<date>_<slug>.md |
| 4 | yt-producer | interview script (cold open <= 30 s, beats every 3-5 min, 25-40 Qs with follow-ups, chapters) + host prep sheet | scripts/YT_interview_*, YT_record_* |
| 5 | yt-auditor | interview review: PASS, or FAIL with fixes (one rewrite; a second FAIL -> owner) | checks/YT_interview_review_* |
| 6 | Owner | reads the prep sheet; records by the date on it | studio |
| 7 | Owner's model | raw episode to INPUT/01_VIDEO; long cut, Shorts, captions to INPUT/02_EDITED/youtube (D-21) | Drive |
| 8 | Python | transcript, thumbnail frames | episodes/, media/ |
| 9 | yt-producer, yt-seo | moment list (shared with Instagram via CUE); thumbnail brief with the Studio prompt | clips/, designs/ |
| 10 | yt-writer + yt-seo | upload pack per video (titles A/B, description, chapters, tags with host names, end screen) | pack/<week>/<date>/ |
| 11 | yt-manager | pack review, one line per upload | checks/YT_pack_<date>.md |
| 12 | Owner (via CUE) | yes to the day's pack (or per upload) | board/approvals.csv |
| 13 | Python | Postiz at the slot (or the API with publishAt); captions and playlist extras | board/published.csv |
| 14 | Owner | Studio steps: thumbnail via "Get suggestions" (faces checked), end screen, cards, Test & Compare, paid promotion, pin | board/owner_steps.md |
| 15 | yt-analyst | episode review at 7, 28, 90 days -> "Feedback into scripts" -> the next guest's script | analysis/YT_episode_* |
