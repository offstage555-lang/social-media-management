# Deploy on a real account

Everything below is done once. After this the owner only records videos and approves. Times are in the account's timezone (profile `timezone`, D-27).

This is the Instagram checklist (written for the owner's Mac, the main target since D-24: no 24-hour server; the hourly run,
Postiz and the Tailscale Funnel run on the owner's own PC while it is on. A Windows or Linux PC uses the same steps with the
commands in `INSTALL_GUIDE.md` section 0; the Claude Code cloud task is optional and also needs the PC on, because Postiz lives there). The one guide for the final installation of the whole project (any
machine, every platform in one go, Postiz, HTTPS, backups, updates, troubleshooting) is **`INSTALL_GUIDE.md`** at the repo root.

## 0. What you need

| Item | Why | Cost |
| --- | --- | --- |
| Claude Code (logged in) and Python 3.10+, git | runs the team | your Claude plan |
| Instagram professional account (Business or Creator), and the Meta app already made | numbers, comments, DMs, publishing | free |
| Docker Desktop and the self-hosted Postiz stack (D-20) | every scheduled post on every platform goes through Postiz | free (open source, AGPL-3.0); 2 vCPU / 2 GB RAM minimum for Postiz |
| A public HTTPS address for Postiz (Tailscale Funnel on the PC, free and no domain; or Cloudflare Tunnel) | Meta fetches the video from Postiz and sends the OAuth callback | free |
| Meta developer app for Postiz with `instagram_content_publish` (App Review + Business Verification) | Postiz posts to Instagram | free; **can take weeks: start on day one** |
| Google Drive for Desktop (on the MacBook) | video inbox (INPUT/01_VIDEO) and edited media (INPUT/02_EDITED) | free |
| The owner's PC (Mac first; Windows/Linux too) for the hourly tick and Postiz, only while it is on (D-24); the Claude Code cloud task is optional | runs the hourly tick; off = nothing runs, it catches up when it wakes | free |
| Input Master Google Sheet | inputs and live status (approvals are in chat with CUE, D-17) | free |

## 1. Get the code and install everything (one command)

```
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management
python3 install.py <name>        # or: --yes (no questions; logins are listed as NEED). Windows: py install.py <name>
```

`install.py` does, in order (`./install.sh` only finds Python 3.10+ first, with Homebrew on a Mac): makes a private `.venv`,
`pip install -e "03_Instagram[all]"`, puts the agents and skills into Claude Code (`smm.install`), creates
`accounts/<name>/` (`smm.runner start`), runs `smm.setup_tools` (every tool in `03_Instagram/team/tools.json`: check,
install the free ones, then the logins one at a time; this also installs Docker with your yes and starts the Postiz stack,
`python3 -m smm.postiz_stack up`), and loads the hourly job for this OS (launchd on a Mac, systemd or cron on Linux, Task Scheduler on Windows; in the cloud it prints the scheduled-task prompt instead, step 8). Safe to run again.

What installs itself (free, D-05): ffmpeg, Tesseract, Google Drive for Desktop, Claude Code CLI, faster-whisper and its
model, PySceneDetect, OpenCV, Pillow, Playwright + Chromium, pyloudnorm, pytesseract, matplotlib, google-api-python-client.
Homebrew itself needs your typed yes (official script; it asks for your Mac password); on Apple Silicon it lives in
/opt/homebrew/bin, which install.py and setup_tools add to PATH themselves. The Google Drive installer is a macOS package, so macOS
may ask for your Mac password once.
What needs you (logins only): Claude Code login, Google Drive sign-in, Meta token (+ App Review for hashtags and DMs),
Input sheet web app URL, Docker Desktop (your yes; open it once and accept its terms), Postiz: your admin sign-up, its public HTTPS
address, the Meta app keys (hidden prompt into Postiz's own `stack.env`), Instagram connected inside Postiz, the Postiz API key
and the channel id; optional YouTube key and news feeds. Secrets go only into the hidden
prompt of `set_secret.py`, which `setup_tools` opens for you; each login is verified with a live call.

```
cd 03_Instagram
python3 -m smm.setup_tools --account <name> --check     # any time: what is ready (accounts/<name>/instagram/board/tools_status.md)
python3 -m smm.setup_tools --account <name> --verify    # live calls for Meta, Postiz, sheet, YouTube, Claude
python3 -m pytest -q                                     # every test must pass
```

Open the `social-media-management` folder in Claude Code and say: **"start, account <name>"**, with the company and account
details (or point to the Input sheet). CUE introduces itself, shows the tool list, and asks you only for logins and approvals.


Then the account profile (D-27, once): `python3 -m smm.onboard --account <name>` (or CUE in chat: `--next` /
`--answer`). It reads the Input Master sheet first and asks only the missing answers: brand, hosts and their name
keywords/hashtags, niche pack, audience, language, timezone, posting window, approval mode, episode link, guest
permission, handles. Answers: `accounts/<name>/config.json` (`INSTALL_GUIDE.md` 0.5).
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
| `POSTIZ_API_URL`, `POSTIZ_API_KEY` | `http://localhost:4007/api/public/v1`; key: Postiz > Settings > Public API. Channel id (not a secret): `python3 03_Instagram/tools/postiz_publish.py --account <name> channels --save instagram=<id>` writes `accounts/<name>/postiz.json` |
| `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN` | step 5 (`setup_tools` runs `input_master.py init`, which writes the token) |
| `YOUTUBE_API_KEY` (optional) | Google Cloud console, YouTube Data API v3 (free quota) |

The token is refreshed every week by the runner (`tools/refresh_token.py`), which writes the new token to this local `.env` (D-15). CUE's report warns 7 days before expiry (from `board/token.json`), and a failed refresh shows as "token" in Dikkat.

## 4. Posting window and slots (Postiz, D-20, D-24)

Every scheduled post goes through Postiz via `tools/postiz_publish.py`. `smm.runner start` writes the posting window into
`accounts/<name>/postiz.json` (10:00-23:00 in the account's timezone (profile `posting_window`), 16 slots a day spread evenly; no night slots):

```
{"channels": {"instagram": {"id": "<from channels --save>", "identifier": "instagram"}},
 "window": {"instagram": "10:00-23:00"}, "per_day": {"instagram": 16},
 "max_per_tick": 10}
```

Change `window` / `per_day` (max 16) per account, or give your own `"slots": {"instagram": ["10:00", "13:00", ...]}` (kept
inside the window). A post with a `Publish at: YYYY-MM-DD HH:MM` line uses that time (it must be inside the window); otherwise the next free slot in
the window. Posts are handed to Postiz **just in time**, about 90 minutes before their slot (`"horizon_min"`, at least 75), so
the report says "line mein hain" for approved posts that wait for their hand-off; at hand-off the yes must still be valid at the
slot time. When the PC was off at a slot, that post moves to the next free slot inside the window when the PC wakes (only
while your yes is valid; never two at one slot) and CUE's report lists what moved (`INSTALL_GUIDE.md` 0.0). Approved posts are uploaded and scheduled
within the hour; Postiz posts them (decision D-14). You never press publish. Do not schedule our posts by hand in Postiz.

## 5. Input Master sheet

Follow `01_Main_Manager/input_master/SETUP_INPUT_MASTER.md` (Apps Script web app), then `python3 01_Main_Manager/scripts/input_master.py --account <name> init`. The runner writes one Live Activity row per job (job id and status only). The sheet's Start Here "Mode" = Pause pauses the team at the next hourly sheet-pull. Approvals do not go through the sheet: the owner answers CUE in chat (D-17).

## 6. Video inbox and edited media (D-16, D-21)

Sync the Drive folders `INPUT/01_VIDEO` (raw recordings) and `INPUT/02_EDITED` (finished clips cut by your own model, and
covers; one subfolder per platform, e.g. `02_EDITED/instagram`) with Drive for Desktop, then write their local paths:

```
accounts/<name>/instagram/config.json
{
  "video_inbox":  "/Users/<you>/Google Drive/.../INPUT/01_VIDEO",
  "edited_inbox": "/Users/<you>/Google Drive/.../INPUT/02_EDITED/instagram"
}
```

Each post pack says `Media: <file name>`; that file must be in the edited inbox. After your yes, `tools/postiz_publish.py`
uploads exactly that file (its sha256 was stored with your yes) to our own Postiz and schedules it; no public link is needed
any more. `setup_tools` finds these folders under `~/Library/CloudStorage` by itself and asks only
for your yes; it also sets `photo_inbox` (Drive `INPUT/03_PHOTO`: retention screenshots, named `retention_<reel code>_drop<seconds>.png`
when you know the second). New videos are transcribed every hour (faster-whisper is installed by `install.py`).

## 7. Read-only checks before anything is posted

The dry run uses a **separate test account** so it never touches the real one's state or "already sent" logs. `--fake`
refuses any account whose `.env` holds real secrets; test values start with `FAKE`.

```
cd 03_Instagram
python3 -m smm.runner start --account <name>_test             # test account; fill its .env with FAKE... values
python3 -m smm.runner tick --account <name>_test --fake       # whole loop, nothing sent, no model call
python3 tools/ig_collect.py --account <name> --facts          # real account: numbers arrive (read only)
python3 tools/community_send.py --account <name> --dry-run    # what would be sent (nothing yet)
python3 tools/postiz_publish.py --account <name> channels     # Postiz answers with your Instagram channel (live, read only)
python3 -m smm.runner tick --account <name>                   # real agents; posting and replies still wait for your yes
python3 -m smm.runner report --account <name>
```

## 8. Hourly run (the owner's PC, D-24; Mac shown; optional cloud task: `CLOUD_TASK_PROMPT.md`)

`install.py` writes and loads this job for you (`python3 -m smm.host --install <name>` on any OS) (`python3 -m smm.setup_tools --account <name> --launchd` does it again; it uses the
`.venv` python and a PATH with Homebrew and `~/.local/bin`). By hand: create `~/Library/LaunchAgents/com.smm.<name>.plist`
(replace the paths and `<name>`), then load it:

```
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.smm.<name></string>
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
launchctl load ~/Library/LaunchAgents/com.smm.<name>.plist
launchctl start com.smm.<name>                       # one tick now; check logs/tick.log
```

Use the python that has `smm` installed (`which python3` after `pip install -e .`) and make sure `claude` is on that PATH.
launchd runs a missed hour when the Mac wakes; `board/tick.lock` stops two ticks overlapping. A cron line works too:
`2 * * * * cd /Users/<you>/social-media-management/03_Instagram && python3 -m smm.runner tick --account <name> >> ../accounts/<name>/instagram/logs/tick.log 2>&1`.
While the Mac sleeps or is off nothing runs (D-24); CUE's report says "Runner N ghante se nahi chala". When it wakes: posts whose
Postiz slot passed get the next free slots inside the window, a missed weekly job runs once, and the report says which posts
moved. Suggested (not forced): System Settings > Battery > Options > "Prevent automatic sleeping on power adapter when the
display is off". Only one runner per account: do not also turn on the cloud task. The cloud task is optional and also needs the
Mac on (Postiz lives on it): `CLOUD_TASK_PROMPT.md` (read its token caveat first).

## 9. First post

CUE shows the day's pack (bulk approval is the policy, D-23): say yes to the whole list in chat and CUE runs
`python3 -m smm.approve --account <name> yes --pack <pack id>` (each post still gets its own row and sha256; say no to any single
post, or leave it out, and CUE records that too). Within the hour it is scheduled in Postiz at its slot; check it once in Postiz's calendar. After the slot, CUE's report says "live" (or shows Instagram's error in Dikkat).

## Stop at any time

Tell CUE "pause" (or run `python3 -m smm.runner pause --account <name> --why "..."`, or set the sheet's Mode to Pause). Publishing and reply sending stop; research continues. Posts already waiting in Postiz are listed in `board/postiz_to_cancel.csv`: run `python3 03_Instagram/tools/postiz_publish.py --account <name> cancel` (or delete them in Postiz). Only you resume.
