# Deploy on a real account

Everything below is done once. After this the owner only records videos and approves. Times are IST.

## 0. What you need

| Item | Why | Cost |
| --- | --- | --- |
| Claude Code (logged in) and Python 3.10+, git | runs the team | your Claude plan |
| Instagram professional account (Business or Creator), and the Meta app already made | numbers, comments, DMs, publishing | free |
| Buffer account with the Instagram channel connected | scheduling and posting | free plan (check its post limits) |
| Google Drive for Desktop | video inbox and outputs | free |
| Input Master Google Sheet | inputs, approvals, live status | free |

## 1. Get the code and install (5 minutes)

```
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management/03_Instagram
pip install -e ".[dev]"
python3 -m pytest -q          # every test must pass
python3 -m smm.install        # puts the agents and skills into .claude/
```

Open the `social-media-management` folder in Claude Code and say: **"start, account <name>"**, with the company and account details (or point to the Input sheet). CUE runs the rest of this list with you.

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
| `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN` | step 5 |

The token is refreshed every week by the runner (`tools/refresh_token.py`); CUE warns 7 days before expiry if refresh fails.

## 4. Buffer queue times

In Buffer, set the Instagram channel's posting schedule to the calendar slots (IST) from `accounts/<name>/instagram/WORKFLOW.md` (until the first audit: 3 reels + 1 carousel a week, evenings IST). Approved posts go into this queue and Buffer posts them (decision D-14). You never press publish.

## 5. Input Master sheet

Follow `01_Main_Manager/input_master/SETUP_INPUT_MASTER.md` (Apps Script web app), then `python3 01_Main_Manager/scripts/input_master.py --account <name> init`. Add the tabs from `03_Instagram/docs/INPUT_SHEET.md` (Live Status, Activity Log, Owner To-do, Brand Kit, Milestones, Decisions).

## 6. Video inbox

Sync the Drive folder `INPUT/01_VIDEO` with Drive for Desktop, then write its local path:

```
accounts/<name>/instagram/config.json   {"video_inbox": "/Users/<you>/Google Drive/.../INPUT/01_VIDEO"}
```

Install free Whisper once: `pip install faster-whisper`. New videos are transcribed every hour.

## 7. Read-only checks before anything is posted

```
cd 03_Instagram
python3 tools/ig_collect.py --account <name> --facts          # numbers arrive (read only)
python3 -m smm.runner tick --account <name> --fake            # whole loop, nothing sent
python3 -m smm.runner tick --account <name>                   # real agents; posting still waits for your yes
python3 -m smm.runner report --account <name>
```

## 8. Hourly run

Cloud (works with the computer off): create a scheduled task, hourly, with `01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`. Account state lives in a private repo (`python3 01_Main_Manager/setup/state_sync.py --account <name> init --remote <private repo URL>`).

## 9. First post

Thursday: approve the first post in the sheet. Check that it appears in the Buffer queue at the right time, and that the live link shows in the Activity Log after it posts.

## Stop at any time

Tell CUE "pause" (or run `python3 -m smm.runner pause --account <name> --why "..."`). Publishing and sending stop; research continues. Only you resume.
