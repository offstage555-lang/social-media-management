# Daily cycle (IST)

The hourly cloud task (or CUE at session start) runs `python3 -m smm.runner tick --account <a>`. It starts what is due from
`team/jobs.json`: at most 3 runs a tick and 40 a day, priority 1 first (`smm.queue`). A job whose setup is missing is parked as
NEED (never guessed); a job with no work (no new comments or DMs) is skipped quietly.

| Time | Job | Agent / tool | Skills | Output |
| --- | --- | --- | --- | --- |
| Every hour | sheet-pull | Python (`input_master.py pull`) | - | Owner answers from the Input Master sheet |
| Every hour | publish-due | Python (`smm.publisher` + Buffer queue) | ig-29 | Only owner-approved versions, never twice |
| Every hour | transcribe | Python (`tools/transcribe.py`) | - | New episode transcripts, which start the clips job |
| Every 6 h | collect-facts | Python (`tools/ig_collect.py --due`) | ig-09 | Numbers, new comment and DM counts |
| 08, 12, 16, 20 | news-round | researcher | ig-02 | Industry and platform news |
| 10, 18 | comments | community | ig-30, ig-32 | Reply drafts for the owner, lead tags |
| 10, 14, 18, 22 | dms | community | ig-31, ig-32 | DM drafts inside the reply window |
| On new transcript | clips | clip-finder | ig-03 + `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip list with in/out points |
| 20:00 | daily-update | ig-manager | ig-00 | One-page update for CUE |

Every AI job reads its skill and the knowledge files listed in the skill's section 4 (`02_Common_Teams/knowledge/`).
Jobs with a Python checker (`check` in `jobs.json`) are marked `check_failed` when the checker fails, and the IG Manager sends
the work back with the rule IDs. Owner approvals come through CUE in one batch a day; nothing is posted without them.
