# Deploy on a real account

Everything below is done once. After this the owner only records videos and approves. Times are IST.

## 0. What you need

| Item | Why | Cost |
| --- | --- | --- |
| Claude Code (logged in) and Python 3.10+, git | runs the team | your Claude plan |
| Instagram professional account (Business or Creator), and the Meta app already made | numbers, comments, DMs, publishing | free |
| Buffer account with the Instagram channel connected | scheduling and posting | free plan (check its post limits) |
| Google Drive for Desktop (on the MacBook) | video inbox (INPUT/01_VIDEO) and edited media (INPUT/02_EDITED) | free |
| The owner's MacBook, awake for most of the day | runs the hourly tick (D-15) | free |
| Input Master Google Sheet | inputs and live status (approvals are in chat with CUE, D-17) | free |

## 1. Get the code and install everything (one command)

```
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management
./install.sh <name>              # or: ./install.sh <name> --yes   (no questions; logins are listed as NEED)
```

`install.sh` does, in order: finds Python 3.10+ (installs it with Homebrew if missing), makes a private `.venv`,
`pip install -e "03_Instagram[all]"`, puts the agents and skills into Claude Code (`smm.install`), creates
`accounts/<name>/` (`smm.runner start`), runs `smm.setup_tools` (every tool in `03_Instagram/team/tools.json`: check,
install the free ones, then the logins one at a time), and loads the hourly launchd job (step 8). Safe to run again.

What installs itself (free, D-05): ffmpeg, Tesseract, Google Drive for Desktop, Claude Code CLI, faster-whisper and its
model, PySceneDetect, OpenCV, Pillow, Playwright + Chromium, pyloudnorm, pytesseract, matplotlib, google-api-python-client.
Homebrew itself needs your typed yes (official script; it asks for your Mac password); on Apple Silicon it lives in
/opt/homebrew/bin, which install.sh and setup_tools add to PATH themselves. The Google Drive installer is a macOS package, so macOS
may ask for your Mac password once.
What needs you (logins only): Claude Code login, Google Drive sign-in, Meta token (+ App Review for hashtags and DMs),
Input sheet web app URL, Buffer key and channel, optional YouTube key and news feeds. Secrets go only into the hidden
prompt of `set_secret.py`, which `setup_tools` opens for you; each login is verified with a live call.

```
cd 03_Instagram
python3 -m smm.setup_tools --account <name> --check     # any time: what is ready (accounts/<name>/instagram/board/tools_status.md)
python3 -m smm.setup_tools --account <name> --verify    # live calls for Meta, Buffer, sheet, YouTube, Claude
python3 -m pytest -q                                     # every test must pass
```

Open the `social-media-management` folder in Claude Code and say: **"start, account <name>"**, with the company and account
details (or point to the Input sheet). CUE introduces itself, shows the tool list, and asks you only for logins and approvals.

## 2. Account folder and profile

`python3 -m smm.runner start --account <name>` creates `accounts/<name>/` (never in git). CUE fills `PROFILE.md` from your details and reads it back for your yes. Required: Instagram handle, account type, what the company does, the audience, the 90-day goal, at least 3 competitors.

## 3. Secrets (in your own terminal, never in chat)

```
python3 01_Main_Manager/setup/set_secret.py --account <name>
```

| Key | From |
| --- | --- |
| `IG_USER_ID`, `IG_ACCESS_TOKEN` | Meta app: long-lived token with insights, comments and messages permissions. Instagram Login: set `IG_GRAPH_HOST=graph.instagram.com` |
| `IG_API_VERSION` | check the current Graph API version |
| `BUFFER_API_KEY`, `BUFFER_CHANNEL_ID` | Buffer settings; channel ID: `python3 03_Instagram/tools/buffer_publish.py --account <name> channels` |
| `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN` | step 5 (`setup_tools` runs `input_master.py init`, which writes the token) |
| `YOUTUBE_API_KEY` (optional) | Google Cloud console, YouTube Data API v3 (free quota) |

The token is refreshed every week by the runner (`tools/refresh_token.py`), which writes the new token to this local `.env` (D-15). CUE's report warns 7 days before expiry (from `board/token.json`), and a failed refresh shows as "token" in Dikkat.

## 4. Buffer queue times

In Buffer, set the Instagram channel's posting schedule to the calendar slots (IST) from `accounts/<name>/instagram/WORKFLOW.md` (until the first audit: 3 reels + 1 carousel a week, evenings IST). Approved posts go into this queue and Buffer posts them (decision D-14). You never press publish.

## 5. Input Master sheet

Follow `01_Main_Manager/input_master/SETUP_INPUT_MASTER.md` (Apps Script web app), then `python3 01_Main_Manager/scripts/input_master.py --account <name> init`. The runner writes one Live Activity row per job (job id and status only). The sheet's Start Here "Mode" = Pause pauses the team at the next hourly sheet-pull. Approvals do not go through the sheet: the owner answers CUE in chat (D-17).

## 6. Video inbox, edited media and the media link (D-16)

Sync the Drive folders `INPUT/01_VIDEO` (raw recordings) and `INPUT/02_EDITED` (final reels and covers from you or the editor)
with Drive for Desktop, then write their local paths and how Buffer gets a public link to an edited file:

```
accounts/<name>/instagram/config.json
{
  "video_inbox":  "/Users/<you>/Google Drive/.../INPUT/01_VIDEO",
  "edited_inbox": "/Users/<you>/Google Drive/.../INPUT/02_EDITED",
  "media_url_template": "https://<public host>/<folder>/{name}",
  "media_urls": {"week-one.mp4": "https://drive.google.com/uc?export=download&id=<file id>"}
}
```

Each post pack says `Media: <file name>`; the editor drops that file in `INPUT/02_EDITED`. Buffer needs a public URL: either a
host where the file name is in the link (`media_url_template`, `{name}` is filled in), or one Drive share link per file in
`media_urls` (Drive links use file IDs, so the template cannot build them). Without either, posts wait with a clear NEED; the
system never uploads anything on its own. `setup_tools` finds these folders under `~/Library/CloudStorage` by itself and asks only
for your yes; it also sets `photo_inbox` (Drive `INPUT/03_PHOTO`: retention screenshots, named `retention_<reel code>_drop<seconds>.png`
when you know the second). New videos are transcribed every hour (faster-whisper is installed by `install.sh`).

## 7. Read-only checks before anything is posted

The dry run uses a **separate test account** so it never touches the real one's state or "already sent" logs. `--fake`
refuses any account whose `.env` holds real secrets; test values start with `FAKE`.

```
cd 03_Instagram
python3 -m smm.runner start --account <name>_test             # test account; fill its .env with FAKE... values
python3 -m smm.runner tick --account <name>_test --fake       # whole loop, nothing sent, no model call
python3 tools/ig_collect.py --account <name> --facts          # real account: numbers arrive (read only)
python3 tools/community_send.py --account <name> --dry-run    # what would be sent (nothing yet)
python3 -m smm.runner tick --account <name>                   # real agents; posting and replies still wait for your yes
python3 -m smm.runner report --account <name>
```

## 8. Hourly run on the MacBook (D-15)

`install.sh` writes and loads this job for you (`python3 -m smm.setup_tools --account <name> --launchd` does it again; it uses the
`.venv` python and a PATH with Homebrew and `~/.local/bin`). By hand: create `~/Library/LaunchAgents/com.offstage.smm.<name>.plist`
(replace the paths and `<name>`), then load it:

```
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.offstage.smm.<name></string>
  <key>WorkingDirectory</key><string>/Users/<you>/social-media-management/03_Instagram</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/python3</string><string>-m</string><string>smm.runner</string>
    <string>tick</string><string>--account</string><string><name></string>
  </array>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin</string></dict>
  <key>StartCalendarInterval</key><dict><key>Minute</key><integer>2</integer></dict>
  <key>StandardOutPath</key><string>/Users/<you>/social-media-management/accounts/<name>/instagram/logs/tick.log</string>
  <key>StandardErrorPath</key><string>/Users/<you>/social-media-management/accounts/<name>/instagram/logs/tick.err</string>
</dict></plist>
```

```
launchctl load ~/Library/LaunchAgents/com.offstage.smm.<name>.plist
launchctl start com.offstage.smm.<name>                       # one tick now; check logs/tick.log
```

Use the python that has `smm` installed (`which python3` after `pip install -e .`) and make sure `claude` is on that PATH.
launchd runs a missed hour when the Mac wakes; `board/tick.lock` stops two ticks overlapping. A cron line works too:
`2 * * * * cd /Users/<you>/social-media-management/03_Instagram && python3 -m smm.runner tick --account <name> >> ../accounts/<name>/instagram/logs/tick.log 2>&1`.
While the Mac sleeps nothing runs; CUE's report says "Runner N ghante se nahi chala". Only one runner per account: do not also
turn on the cloud task. Optional fallback with the Mac off: `CLOUD_TASK_PROMPT.md` (read its token caveat first).

## 9. First post

Thursday: CUE shows the pack; approve the first post in chat (CUE runs `python3 -m smm.approve --account <name> yes <id>`). Within the hour it appears in the Buffer queue at the right time; check it there once.

## Stop at any time

Tell CUE "pause" (or run `python3 -m smm.runner pause --account <name> --why "..."`, or set the sheet's Mode to Pause). Publishing and reply sending stop; research continues. Posts already in the Buffer queue are listed in `board/buffer_to_cancel.csv`: tap "Pause Queue" in Buffer. Only you resume.
