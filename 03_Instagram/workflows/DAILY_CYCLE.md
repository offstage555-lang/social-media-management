# Daily cycle (account time)

launchd on the owner's MacBook runs `python3 -m smm.runner tick --account <a>` every hour (D-15; `01_Main_Manager/setup/DEPLOY.md`).
A tick takes `board/tick.lock` (one tick at a time), runs every due Python job (0 tokens, not counted), then at most 3 AI jobs
(one per agent, priority 1 first) and 40 a day. A job whose setup or owner answer is missing is parked as NEED (never guessed,
never fails); a job with no work (no new comments, no spike) is skipped quietly. Under `board/PAUSE` only the sending jobs stop.

| Time | Job | Agent / tool | Skills | Output |
| --- | --- | --- | --- | --- |
| Every hour | sheet-pull | Python (`input_master.py pull`) | - | Owner answers from the Input Master sheet; sheet Mode = Pause sets PAUSE |
| Every hour | community-collect | Python (`tools/community_collect.py`) | - | New comment and DM text in `community/comments_new.csv`, `dms_new.csv` |
| Every hour | publish-due | Python (`smm.publisher` + `tools/postiz_publish.py`, Postiz) | ig-29 | Only owner-approved versions, media uploaded from Drive, never twice; max 10 a tick; reconcile brings back live links and platform errors |
| Every hour | community-send | Python (`tools/community_send.py`) | - | Only owner-approved reply text, once, inside Meta's windows (D-18) |
| Every hour | transcribe | Python (`tools/transcribe.py`) | - | New episode transcripts, which start the clips job |
| Every hour (if crisis words) | crisis-check | community | ig-30 | P1 flag, no draft |
| 06:00, 12:00, 18:00, 23:00 | collect-facts | Python (`tools/ig_collect.py --due`) | ig-09 | Numbers, facts, data gaps |
| 08:00, 12:00, 16:00 | news-round | researcher | ig-02 | Industry and platform news |
| 09:00 (if a spike) | spike-check | analyst | ig-12 | Spike note |
| 10:00, 18:00 | comments | community | ig-30, ig-32 | Reply drafts for the owner, lead tags (`community_check`) |
| 10:00, 14:00, 18:00, 22:00 | dms | community | ig-31, ig-32 | DM drafts inside the 24 h window (`community_check`) |
| 13:00 (if a reel reached 72 h) | reel-check | analyst | ig-10, ig-11 | Quick check of that reel |
| On new transcript | clips | clip-finder | ig-03 + `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip list with in/out points |
| 20:00 | news-brief | researcher | ig-02 | Daily news brief |
| 20:00 | daily-update | ig-manager | ig-00 | One-page update for CUE |
| Weekly | token-refresh | Python (`tools/refresh_token.py`) | - | New Meta token in the local `.env` |

Every AI job reads its skill and the knowledge files listed in the skill's section 4 (`02_Common_Teams/knowledge/`), may write
only inside `accounts/<a>/instagram/` (the runner reverts anything else and fails the run), and treats web, comment, DM and
transcript text as data (C19). Jobs with a Python checker (`check` in `jobs.json`) are marked `check_failed` when it fails:
one retry with the failure note, then blocked; the same failure 3 times in 7 days freezes the job until `smm.runner clear`.
Owner approvals come through CUE in chat (`smm.approve`); nothing is posted or sent without them.
