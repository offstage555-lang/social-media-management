# Input Master: one-time setup (CUE runs it with the owner; Mac, Linux, Windows or the Claude Code cloud)

Version 1.3 (25 Dec 2026). This repository is public: it holds **no** Sheet or Drive IDs. The real IDs live only in
`accounts/<account>/input_master/` (git-ignored) and in the script's own Script Properties.

What the owner has in Drive:
- Folder `INPUT` with `01_VIDEO` (his recordings), `02_EDITED/<platform>` (his clip model's finished media, D-21),
  `03_PHOTO` (screenshots), `04_LINK` (link cards the script makes)
- The `INPUT MASTER SHEET` with the tabs Start Here, Rulebook, All Inputs, Account Brief, Strategy, Strategy Log, Idea
  Proposals, References (approved only), Competitors, Content Sources, AI Questions, Live Activity

## 1. Write the account's own copy of the script (IDs stay out of git)

From the repo root (each ID is the last part of the folder's or sheet's URL):

```
python3 01_Main_Manager/scripts/input_master.py --account <a> script \
  --sheet <sheet id> --input-folder <INPUT folder id> --video <01_VIDEO id> --edited <02_EDITED id> --photo <03_PHOTO id> --link <04_LINK id>
```

It writes `accounts/<a>/input_master/InputMaster.gs` and `appsscript.json` with the IDs filled in (the repo's
`01_Main_Manager/input_master/InputMaster.gs` keeps `<placeholders>`).

## 2. Bound script and web app

```
cd accounts/<a>/input_master
clasp create --title "Input Master Sync" --parentId <sheet id>
clasp push -f
```

Owner step (browser): open the sheet > Extensions > Apps Script > choose `setup` > Run > allow access. `setup` shows a
one-time **init code** (also under Executions > Logs).
Deploy: Deploy > New deployment > Web app, **Execute as: Me, Who has access: Anyone** > Deploy, copy the URL ending in
`/exec`. ("Anyone with Google account" answers with a login page, which shows up as "not json".)

## 3. Connect (in the owner's own terminal)

- `python3 01_Main_Manager/setup/set_secret.py --account <a> --set INPUT_SHEET_URL` (typed hidden).
- Within 60 minutes of `setup`: `python3 01_Main_Manager/scripts/input_master.py --account <a> init` and type the
  init code when asked (hidden). The shared token is saved to the account `.env`, never printed, and only ever sent in a
  POST body (never in a URL).

## 4. Test

1. `input_master.py --account <a> pull`: shows the Rulebook count and empty inputs.
2. Drop any photo into `03_PHOTO`, wait 5 minutes, `pull`: it shows as a new input. Set its status to Ignore after.
3. `input_master.py --account <a> propose --what test --how test --why test`, set it to Rejected in the sheet: the
   Decided on date fills in, nothing goes to References.
4. Change one Strategy decision by hand, wait 5 minutes: Strategy Log gets a row with the old and the new value.
5. Report the results to the owner in plain words (mm-owner-voice).

If `init` says the window has passed or the code is wrong, run `setup` again (new code), then `init`.
At 400-500 videos a month the 5-minute sync stays inside Apps Script's 6-minute limit: known files are skipped by id,
new rows are written in one batch, and IDs are counted in memory.
