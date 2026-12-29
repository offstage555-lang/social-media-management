# Changelog (YouTube team)

## 0.1.2 — 29 Dec 2026 (fix-all pass)
- Guest research Missing info as owner questions with ids (GQ-...): `smm.cue done <id> [answer]`; an answer goes into the
  guest's owner files, so research and the interview script rerun (one script round per research version, `-r<n>`).
- Playlists: onboarding question `yt_playlists` (name=id, or auto) and the channel's own playlists read by name
  (`playlists.list`, `yt_upload.py playlists`, also once inside `extras` when a name is unknown).
- The dry-run pack and draft reviews can fail (RR-07 title, RR-05 stack of asks); `postiz_publish.py hold` (D-31).

## 0.1.1 — 29 Dec 2026 (shared changes applied, combined CUE E2E)
- The shared engine changes (docs/SHARED_CHANGES.md 1-9) are in the engine; `src/yt/compat.py` and `tests/_bridge/` removed.
- Fixed in the combined E2E (/tmp/E2E_CUE_IG_YT.md): the YouTube tools and the quota day used the machine clock instead of
  the runner's (SMM_NOW: no metrics snapshots, wrong quota day, expired yeses looked valid); after a pack REJECT or the
  owner's no the video was never packaged again (NEW_EDITED_MEDIA); Postiz uploads with the same title got one video id
  and no Studio owner steps; the API sender could see a Postiz-sent version; thumbnail briefs never reached "Karna hai";
  the guest research's Missing info never reached the owner; a Short opening on a greeting or filler passed script_check;
  the host prep sheet now says how to name the raw file (the record-by reminder clears itself). RR-07 title warning.
- Independent check (VERIFY_YT B1-B17) fixed: one video one upload across every sender log; API uploads retried
  (quota day, backoff, crash lookup) and the owner told; pack ids include media bytes; owner lines from the catalogue;
  long_slot/default_privacy used; SMM_YT_UPLOADS_PER_DAY; Postiz uploads counted; OAuth loop; guest same-name cards.
- Setup: probes for google-cloud-project, yt-oauth, postiz-channel-youtube, youtube-verified (owner's yes), drive-folders-youtube.

## 0.1.0 — 29 Dec 2026
- Built from `02_Common_Teams/platform_template/` after the owner's go-ahead: 7 agents, 34 skills (YT-00..YT-33),
  36 jobs, tools.json, rules (YC/YP/YF), the guest pipeline (LinkedIn as identifier only), upload-pack checker,
  Postiz YouTube settings, the Data API fallback with quota ledger and publishAt, extras (captions, playlists),
  owner steps for Studio-only work, YouTube Analytics collector and sealed numbers blocks, tests with a 14-day run.
- Needs the shared engine changes in `docs/SHARED_CHANGES.md`; until they land, `src/yt/compat.py` bridges them.
