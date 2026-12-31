# INSTALL_GUIDE: final installation of the whole project (every platform, one go)

This is the one guide for installing the social media system (any brand, niche, language and timezone: D-27) on its final machine. **Main target (D-24): the
owner's own PC** (the MacBook first; a Windows or Linux PC works the same). There is no 24-hour server: the hourly run,
Postiz (Docker) and the Tailscale Funnel address run on the PC **only while it is on**; when it is off, nothing runs, and
when it wakes the system catches up by itself (section 0.0). A Linux server and a Claude Code cloud task stay possible
(optional). One Python installer does the same steps on each (`python3 install.py <account>`); section 0 gives the steps.
It covers every platform team in one pass (the common engine `02_Common_Teams/engine` plus every team whose `platform.json` says `built`). Instagram, YouTube, Facebook and LinkedIn are ready now (YouTube: D-28, Facebook: D-34, 29 Dec 2026; LinkedIn: D-37, 30 Dec 2026).

- Instagram-only day-to-day checklist: `01_Main_Manager/setup/DEPLOY.md`.
- Decisions behind this guide: `03_Instagram/docs/DECISIONS.md` (D-14 the owner only approves, D-15 MacBook (now one option),
  D-16/D-21 media from Drive, D-17 approvals in chat, D-19 auto-install, **D-20 Postiz for all scheduling**, **D-21 clips from the
  owner's model**, D-22 deploy anywhere, **D-23 volume: bulk (pack) approval is the policy**, **D-24 no 24-hour server: the
  owner's PC while it is on; posting window 10:00-23:00 in the account's timezone (profile `posting_window`)**).
- Lines marked **verify on install** could not be confirmed from the official docs on 25 Dec 2026. Check them when you install,
  then fix this guide.

> **Start the developer app approvals first, on day one.** Meta App Review and Business Verification, Google's OAuth
> verification for YouTube uploads, TikTok's audit and LinkedIn's product access can take **days to weeks**. Until they
> are approved, posting works only for accounts that have a role on the app (admin/developer/tester).

---

## 0. Deploy targets (exact steps)

Whatever the target, the parts are the same: the code (this public repo), the account's state (`accounts/<a>/`, never in
git), the secrets (never in git or chat), the media (Drive `INPUT/`), Postiz (it must keep running between hourly runs) and
the hourly tick (`python -m smm.runner tick --account <a>`). `python3 -m smm.host` (from `03_Instagram/`) prints what it
detected: OS, deploy target, scheduler, Python.

| Target | Hourly run | State | Secrets | Media | Postiz |
| --- | --- | --- | --- | --- | --- |
| **Owner's Mac** (main, D-24) | launchd LaunchAgent (a slot missed in sleep runs at wake) | local disk (Time Machine) | `accounts/<a>/.env` | Drive for Desktop | Docker Desktop on the Mac + Tailscale Funnel |
| **Owner's Windows PC** (main, D-24) | Task Scheduler (schtasks), hourly | local disk | `accounts\<a>\.env` | Drive for Desktop (`G:\My Drive\INPUT`) | Docker Desktop (WSL 2) on the PC + Tailscale Funnel |
| **Owner's Linux PC** (main, D-24) | systemd user timer (`Persistent=true`: runs once after wake) or cron | local disk | `accounts/<a>/.env` | rclone (`drive_fetch.py` or the cron in 4.2) | Docker Engine on the PC + Tailscale Funnel |
| Linux server (optional) | systemd user timer (or cron) | local disk (+ private state repo as backup) | `accounts/<a>/.env` | rclone | the same server (Docker Engine) |
| Claude Code cloud (optional) | Claude Code scheduled task, hourly (`01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`) | private state repo (`state_sync.py pull/push`) | the task's environment variables | Drive API or rclone (`tools/drive_fetch.py`, job `drive-fetch`) | still the owner's PC (its Funnel URL): works only while the PC is on |

### 0.0 The PC is the server (D-24): on = it works, off = nothing runs

- **While the PC is on** (awake): the hourly tick, Postiz and the Funnel address run; posts go out at their slots.
- **Just-in-time hand-off** (by design, not by hope): a post goes to Postiz only about **90 minutes before its slot**
  (`postiz.json` `"horizon_min"`, at least 75), never days ahead. So a sleeping PC never holds more than about the next hour
  of posts inside Postiz: if Postiz fires overdue posts the moment Docker starts again, that can be one or two posts at most
  (they are recorded as `late` and named in the report). At hand-off the publisher checks again: inside the posting window,
  no PAUSE, and the owner's yes still valid **at the slot time** (not only now); otherwise the post is held and offered again.
- **Sleep guard (D-31, profile `sleep_guard`, on by default)**: each tick keeps the PC awake through the posting window
  (from 90 min before it) and through every slot already handed to Postiz (macOS `caffeinate -i`, Linux `systemd-inhibit`,
  Windows `SetThreadExecutionState`, the same as `powercfg /requestsoverride` without admin rights); it lapses by itself if
  the runner stops. Where nothing can keep the PC awake, a post goes to Postiz only in the last 75 minutes before its slot.
  Before the PC sleeps, `python3 -m smm_core.sleep_guard pre-sleep --account <a>` (the OS hook: sleepwatcher on macOS, a
  systemd unit before `sleep.target`, a Task Scheduler event trigger on Windows; `sleep_guard hooks` writes them, deploy
  turns them on: `02_Common_Teams/DEPLOY_TODO.md`) takes every future post back out of Postiz; the next tick hands it over
  again while the owner's yes is valid. Status: `python3 -m smm_core.sleep_guard status --account <a>`.
- **While it is off or asleep**: nothing runs, nothing posts, nothing is lost. Nothing is sent "blind" either.
- **Docker Desktop / Postiz start with the PC** (Mac and Windows: Docker Desktop > Settings > General > "Start Docker Desktop
  when you sign in"; Linux: `sudo systemctl enable docker`; the Postiz containers restart by themselves). The scheduler runs the
  missed tick at wake: launchd and systemd (`Persistent=true`) do it themselves; the Windows task is created from XML with
  `StartWhenAvailable` (and runs on battery, and is not stopped when the laptop is unplugged); Linux cron (the fallback) waits
  for the next hour.
- **When it wakes**, the **first tick** (a gap of more than 75 minutes is recorded in `board/runner_state.json` `offline`) does
  the cleanup **before any job**, even under PAUSE:
  1. posts we created in Postiz whose slot passed while the PC was off and that are still unpublished are deleted there
     (`postiz_publish.py reconcile --offline`, state `missed`) and go back through the normal path: the **next free slots inside
     the posting window**, just in time (never two at one slot, never outside the window, and only while the owner's yes is still
     valid at the new slot; a post whose yes ran out comes back to the owner as a fresh pack: `relist --pack <day>`, then one yes);
  2. approved posts that never reached Postiz simply take the next free slots the same way;
  3. a weekly or monthly job whose slot fell in the gap (Monday research, Sunday plan, Friday numbers ...) runs **once**;
  4. CUE's report says which posts moved and from which slot to which ("Because the PC was off, N post(s) missed their slot; they moved to the next free slots").
- **Posting window**: 10:00-23:00 in the account's timezone (profile `posting_window`) by default, slots spread evenly, up to 16 a day per platform (`accounts/<a>/postiz.json`
  `"window": {"instagram": "10:00-23:00"}`, `"per_day": {"instagram": 16}`; or the owner's own `"slots"` list, which is
  kept inside the window). No night slots.
- **Suggested, not forced: no sleep while plugged in**, so posts go at their own times:
  - Mac: System Settings > Battery > Options > "Prevent automatic sleeping on power adapter when the display is off" (or
    `sudo pmset -c sleep 0` in your terminal). The lid can stay closed only with an external display.
  - Windows: Settings > System > Power & battery > Screen and sleep > "When plugged in, put my device to sleep after: Never"
    (or `powercfg /change standby-timeout-ac 0`).
    The hourly task itself (`schtasks /Create /XML`, file `accounts\<a>\logs\tick_task.xml`) has StartWhenAvailable,
    DisallowStartIfOnBatteries=false and StopIfGoingOnBatteries=false.
  - Linux: Settings > Power > Automatic Suspend: off when plugged in (or `systemd-inhibit` around a session).

### 0.1 Claude Code cloud (optional since D-24)

Optional: the owner's PC is the main target (section 0.0). The cloud task is kept for when the owner wants the AI work to run
in Claude Code's cloud, but **it also needs the PC on**, because Postiz lives on the PC (D-24: no server); with the PC off the
cloud task's sends simply wait (a Postiz outage is a wait, never a failure). The hourly cloud session installs only the
pip extras it is given (`--extras youtube`): the media tools (Whisper, OpenCV, Playwright ...) stay on the PC (M1).
A cloud session is cloned fresh for every run and thrown away after it, so nothing may live only on its disk; two writers at
once (a CUE chat and the hourly task) merge without losing rows (`state_sync.py`: CSV union merge, JSON key merge, 3 retries).

1. **Postiz on the owner's PC** (section 4.1 steps 2-6 and its Tailscale Funnel address, section 7; it cannot run in the cloud
   session, so the setup in the cloud lists docker, the Postiz stack, its public URL and the Meta app as `n/a`). Note its API
   URL `https://<machine>.<tailnet>.ts.net/api/public/v1` and its API key. (A VPS with section 0.2 also works, if the owner ever wants one.)
2. **Private state repo**: `gh repo create <you>/<account>-state --private`. On any machine with the repo and the account
   folder: `python3 01_Main_Manager/setup/state_sync.py --account <a> init --remote https://github.com/<you>/<account>-state.git`
   (it refuses a public remote; `.env*`, tokens, logs, media, comments, DMs and leads are never pushed).
3. **Drive access without Drive for Desktop**: a Google Cloud service account (tools.json `drive-api` steps), share the INPUT
   folders with its e-mail (Viewer), put the folder ids into `accounts/<a>/instagram/config.json` `drive_folders`
   (`{"video_inbox": "<01_VIDEO id>", "edited_inbox": "<02_EDITED/instagram id>", "photo_inbox": "<03_PHOTO id>"}`), commit it
   to the state repo (`state_sync.py push`). rclone instead: `SMM_RCLONE_REMOTE=gdrive` and folder paths.
4. **The scheduled task**: in Claude Code create a scheduled task, hourly at minute 2, with two repositories (this repo,
   read; the state repo, push). Put every secret into the task's **environment variables**, never into the prompt:
   `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_HOST`, `IG_API_VERSION`, `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET`,
   `POSTIZ_API_URL`, `POSTIZ_API_KEY`, `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`, `GOOGLE_SERVICE_ACCOUNT_JSON`, and
   `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`: the agents' headless `claude -p` runs inside the task use it; check it
   on the first manual run, it is not verified offline) (two accounts on
   one task: prefix a value with `SMM_<ACCOUNT>__`, e.g. `SMM_MYBRAND__IG_ACCESS_TOKEN`). Network allowlist:
   `graph.facebook.com`, your Postiz host, `www.googleapis.com`, `oauth2.googleapis.com`, `script.google.com`,
   `script.googleusercontent.com`, the news feed hosts, `pypi.org`, `files.pythonhosted.org`. Paste the prompt from
   `CLOUD_TASK_PROMPT.md`.
5. **The weekly token refresh**: the task cannot rewrite its own environment. When the refresh makes a new token, CUE's report
   says so (`board/secret_update_needed.json`, names only); the owner runs
   `python3 01_Main_Manager/setup/set_secret.py --account <a> --show-cloud-update` in a session and copies the value into the
   task's settings. A Page or Business System User token never expires and avoids this step (better).
6. **Check**: run the task once by hand; `python3 -m smm.setup_tools --account <a> --check` in the task shows `deploy: cloud`
   and the cloud-only tools; `python3 -m smm.runner report --account <a>` after the run.

### 0.2 Linux PC or server (Ubuntu 22.04/24.04 or Debian 12; Fedora with dnf)

```
sudo apt-get update && sudo apt-get install -y git python3 python3-venv python3-pip ffmpeg tesseract-ocr rclone
curl -fsSL https://get.docker.com | sudo sh            # Docker Engine + compose plugin (v2.24+), Docker's own packages
sudo usermod -aG docker $USER && newgrp docker
curl -fsSL https://claude.ai/install.sh | bash          # Claude Code CLI (verify on install); then: claude setup-token on a logged-in machine
git clone https://github.com/offstage555-lang/social-media-management.git && cd social-media-management
python3 install.py <account>                            # the same 7 steps as everywhere; sudo lines are shown, never run
python3 01_Main_Manager/setup/set_secret.py --claude-token   # paste the setup-token (hidden); agents load it
sudo loginctl enable-linger $USER                       # the user timer keeps running after logout
```

`install.py` step 6 writes and enables `~/.config/systemd/user/smm-<a>.{service,timer}` (or a crontab line where
there is no user systemd). Media: section 4.2 (rclone). Postiz: `cd 03_Instagram && ../.venv/bin/python -m smm.postiz_stack up`, then section 7.

### 0.3 Mac (the owner's MacBook: the main target, D-15, D-24)

```
git clone https://github.com/offstage555-lang/social-media-management.git && cd social-media-management
./install.sh <account>      # finds or installs Python 3.10+ (Homebrew, your typed yes), then runs python3 install.py <account>
```

Then section 4.1. The launchd job is `~/Library/LaunchAgents/com.smm.<a>.plist` (minute 2 of every hour; a run missed
while the Mac slept runs once when it wakes). Docker Desktop: Settings > General > "Start Docker Desktop when you sign in", so
Postiz is back after a restart. Off or asleep = nothing runs; section 0.0 says what happens when it wakes and how to stop sleep
while plugged in (a suggestion).

### 0.4 Windows 10/11

In PowerShell:

```
winget install -e --id Git.Git
git clone https://github.com/offstage555-lang/social-media-management.git; cd social-media-management
powershell -ExecutionPolicy Bypass -File .\install.ps1 <account>    # finds or installs Python 3.12 (winget), then py install.py <account>
```

Setup installs ffmpeg, Tesseract, Google Drive for Desktop and Docker Desktop with winget (the Claude Code installer is a
piped script, so it is shown as your step: `irm https://claude.ai/install.ps1 | iex`). Drive for Desktop shows the Drive as
`G:\My Drive`; setup finds `G:\My Drive\INPUT\...` by itself (or set `SMM_DRIVE_ROOT`). Step 6 creates the Task Scheduler
task `SMM-<a>` (hourly). Docker Desktop needs WSL 2 (it offers to turn it on). Every command in this guide works the
same with `py` instead of `python3` and `.venv\Scripts\python.exe` instead of `../.venv/bin/python`.

---

### 0.5 Any account: profile, onboarding, niche pack (D-27)

**A new platform team:** `python3 01_Main_Manager/tools/new_team.py --folder 0N_<Name> --platform <Name> --prefix XX`
(or copy `02_Common_Teams/platform_template/`), fill it, set `"built": true` in its `platform.json`, then
`python3 -m smm.install 0N_<Name>` (from the repo root; `--remove` takes it out again, touching only that team's files).
`install.py` installs every built team.

The repository is general. Nothing about one user is in code, rules or skills; every account answers its own questions
once, after `install.py`:

```
python3 01_Main_Manager/scripts/input_master.py --account <a> pull     # when the Input Master sheet is connected (most answers)
python3 -m smm.onboard --account <a>                                  # asks only what the sheet did not answer, one at a time
python3 -m smm.onboard --account <a> --status                         # what is filled / missing
python3 -m smm.onboard --account <a> --platform youtube               # a platform added later: only its questions
```

In Claude Code, CUE does this in chat (`--next`, then `--answer <id>="<owner's words>"`). Answers go to
`accounts/<a>/config.json` (schema `02_Common_Teams/onboarding/profile.schema.json`) with a summary in `PROFILE.md`:
brand, hosts with their name keywords and hashtags, niche and **niche pack** (`02_Common_Teams/niche_packs/`: `default`
adds no rule, `igaming` adds 18+, blocked gambling phrases and hashtags, an India-law note), audience regions,
language, **timezone** (Enter = this machine's zone; every schedule, log and report uses it), posting window, posts a
day, approval mode (`pack` or `item`), episode link destination, the leading LinkedIn profile, who grants guest
tag/collab permission, handles and competitors. Never a password or token: those go through `set_secret.py`.
The sheet template has a row for every question (Account Brief, section "0. Account profile"; `InputMaster.gs`
`PROFILE_FIELDS`, added by `setup()`). Example profiles: `examples/accounts/offstage/` (the first user) and
`examples/accounts/greenleaf/` (made up).

**Upgrading a machine installed before v0.13:** nothing to move. The hourly job now has a neutral name
(`com.smm.<a>`, `smm-<a>`, `SMM-<a>`, cron tag `# smm <a>`); `install.py` removes the old-named job first, so it never runs
twice. Existing folders `~/.offstage/` (Postiz stack, pinned CLIs) and `~/.config/offstage-smm/` are kept and used
(`SMM_HOME` / `SMM_CONFIG_DIR` override); a new machine gets `~/.smm/` and `~/.config/smm/`. An old account without
`config.json` keeps working (its niche pack is detected from PROFILE.md) until onboarding writes the profile; set its
`timezone` there (the default is the machine's zone).

## 1. Overview

```
 Owner ──(records; his own model cuts the clips)──► Google Drive  INPUT/01_VIDEO, INPUT/02_EDITED/<platform>, INPUT/03_PHOTO
   │                                                    │  (Drive for Desktop on the Mac, rclone on a Linux server)
   │ chat (Telegram bot later)                          ▼
   ▼                                      ┌──────────── this machine ─────────────────────────────────────────┐
 CUE (Claude Code, repo root) ◄── report ─┤ hourly tick (launchd / systemd timer): python -m smm.runner tick    │
   │  smm.approve: the owner's yes        │   ├─ AI jobs: claude -p --agent … (agents: no Postiz, no keys)      │
   ▼  (board/approvals.csv, sha256)       │   ├─ Python jobs: collector, checkers, transcripts, frames …        │
 one approval ledger ────────────────────►│   └─ publish-due: smm.publisher.prepare  ──►  tools/postiz_publish.py │
                                          │                         (checker, exact yes, media sha, spec, slot)  │
                                          │   Docker:  Postiz + Postgres + Redis + Temporal (+ Elasticsearch)    │
                                          │            http://127.0.0.1:4007  ◄── upload media, schedule post     │
                                          └───────────────▲───────────────────────────────┬─────────────────────┘
                                   HTTPS reverse proxy /  │                               │ at the slot
                                   Cloudflare Tunnel      │ OAuth callbacks,              ▼
                                   https://postiz.<domain>│ media fetch           Instagram / YouTube / Facebook / LinkedIn
                                                          └────────────────────── (official APIs, your developer apps)
```

Only Python sends. Agents draft and review; they never get Postiz (API, MCP or CLI), Docker, or any key.

---

## 2. Requirements

| Part | Minimum | Recommended | Notes |
| --- | --- | --- | --- |
| OS | macOS 13+, Ubuntu 22.04/24.04, Debian 12, Fedora 39+, Windows 10/11, or a Claude Code cloud session | same | per-OS install commands in `team/tools.json` |
| CPU | 2 vCPU | 4 vCPU | Postiz docs: 2 vCPU minimum, 4 recommended [P1] |
| RAM | 4 GB free for the whole system | 8 GB+ | Postiz alone: 2 GB minimum, 8 GB recommended, 4 GB+ with scheduled workflows [P1]; Temporal's Elasticsearch is set to 256 MB heap in the official compose [P2]; faster-whisper "small" needs about 1-2 GB while transcribing (verify on install); Claude Code CLI is light (the models run in the cloud) |
| Disk | 40 GB free | 100 GB+ | Postiz: 20 GB minimum, 50 GB recommended, plus the uploads volume [P1]. At 400-500 short videos a month per platform the uploads volume grows fast: plan cleanup (section 9) or Cloudflare R2 (section 7) |
| Docker | Docker Desktop (Mac) or Docker Engine + Compose v2 (Linux) | Compose v2.24+ | Our override uses `!override` (Compose 2.24+) |
| Python | 3.10+ | 3.12 | `install.py` makes a private `.venv` (`bin/python`, Windows `Scripts\python.exe`) |
| Other | git, ffmpeg/ffprobe, Claude Code CLI (logged in) | Tesseract, Chromium (Playwright) | installed by `install.sh` / `smm.setup_tools` |
| Node.js | 22+ with npm (skill finder, HyperFrames, ffmpeg-skill) | current LTS | installed by `smm.setup_tools` (Homebrew `node`, winget `OpenJS.NodeJS.LTS`); on Linux a NEED line gives the NodeSource LTS one-liner (needs sudo). Without Node only the three CLIs wait; the skills still install (D-26) |
| Network | Outbound HTTPS + Tailscale Funnel (free) | your own domain on Cloudflare (stable) | Postiz needs a public HTTPS address for OAuth callbacks and media fetches (section 7): free with Tailscale Funnel, stable with your own domain |
| Power | MacBook awake most of the day | a server that never sleeps | While the machine sleeps nothing runs; CUE's report says so |

Licences: Postiz is AGPL-3.0 [P3]. We run it unmodified for ourselves. If you ever change Postiz's code and offer it to others
over a network, the AGPL requires publishing those changes. Docker Desktop is free for personal use and small businesses
(under 250 employees and under $10M revenue), otherwise a paid licence is needed (verify on install). Docker Engine on Linux is free.

---

## 3. Accounts and logins checklist (per platform)

Tick each line. Secrets are always typed in **your own terminal** (hidden prompts), never in chat, never in this repo.

### Common (once)

- [ ] GitHub access to this repo (public) and, optionally, a private state repo
- [ ] Claude Code login (`claude`, then sign in), a Claude plan
- [ ] Google account with Drive: `INPUT/01_VIDEO`, `INPUT/02_EDITED/<platform>`, `INPUT/03_PHOTO`
- [ ] Input Master Google Sheet + Apps Script web app (`01_Main_Manager/input_master/SETUP_INPUT_MASTER.md`)
- [ ] Docker Desktop (Mac): your typed yes to install, open it once, accept its terms
- [ ] Postiz admin account: the **first sign-up** on your Postiz becomes the admin; after it, sign-up is closed (we set `DISABLE_REGISTRATION=true`) [P4]
- [ ] Postiz public HTTPS address (section 7)
- [ ] Postiz API key (Postiz > Settings > Public API; verify on install: the menu name can change between versions) [P5]
- [ ] **Owner PIN** (round 3/4, in your own terminal, once): `python3 -m smm.approve --account <a> owner-pin` (14+ characters
      with a letter and a digit or symbol: use a passphrase of 4 or more words; write down the key fingerprint it prints: every report shows
      it). From then on every yes you give in chat is a request until you type `python3 -m smm.approve --account <a> sign`
      (it lists what you said yes to and asks your PIN once); nothing is sent on an unsigned yes, a "no" needs no PIN.
      Until you set it the report says "Owner PIN not set" (a process in CUE's session could fake a yes). Only the public
      key is kept (`~/.config/smm/owner/<a>.json`); whoever can read that file can guess a short PIN offline.
      A reset (a new PIN without the old one) or any change to that key file shows "OWNER KEY CHANGED" with both
      fingerprints in every report for 7 days, and nothing is sent until you run `... owner-confirm` with your current
      PIN (this stops mistakes, not an attacker who can write that file: see DEPLOY_TODO 5a). Note: a terminal is not proof that YOU are there (a script can open one); your PIN is the real gate.
      **Required before unattended production use:** until the runner has its own OS user, a CUE or agent session running
      as you can put back an older copy of the ledger, its tip and its seal together and undo your "no" without
      detection. Each daily update and pack list shows every ledger's row number and tip/seal fingerprints: if they ever
      go backwards, stop and check. `install --check` warns (WARNING SHARED_OS_USER) until this is set up.
      Recommended (deploy time, not done by the installer yet): run the hourly tick, the senders, the ledgers and the
      keys under a separate OS user (for example `smm-runner`), so CUE and the agents (your own user) cannot write
      there at all. Until then, tampering by a process of your own user is limited by the signatures, sequence numbers
      and tamper checks, but not removed (DEPLOY_TODO 5a).

### Instagram (ready now)

- [ ] Instagram professional account (Business or Creator), linked to a Facebook Page (needed for "Instagram (Facebook Business)" in Postiz)
- [ ] Meta developer app (D-01 app can be reused) with **Facebook Login for Business**, redirect URI
      `https://postiz.<domain>/integrations/social/instagram` [P6]
- [ ] Permissions requested: `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`,
      `pages_show_list`, `pages_read_engagement`, `business_management` [P6]; for our own data/DM tools also `instagram_manage_messages` (D-18)
- [ ] App Review + Business Verification submitted (**weeks**). Until approved, add the account as an Instagram Tester (App Roles) [P6]
- [ ] App ID + App Secret into Postiz (setup asks for them; by hand: `cd 03_Instagram && ../.venv/bin/python -m smm.postiz_stack set-provider`)
- [ ] Instagram connected inside Postiz ("Add Channel" > Instagram), channel id saved (`postiz_publish.py channels --save instagram=<id>`)
- [ ] Meta Graph token for our data tools (`IG_USER_ID`, `IG_ACCESS_TOKEN`, setup step "meta-graph")
- Alternative without a Facebook Page: "Instagram (Standalone)", Instagram Business Login, `INSTAGRAM_APP_ID/SECRET`, callback
  `/integrations/social/instagram-standalone`; no Reel audio there [P6]

### YouTube (team built, D-28; `04_YouTube/team/tools.json` in this order)

`python3 install.py <a>` runs these for an account with YouTube enabled (`SMM_PLATFORM=youtube python3 -m smm_core.setup_tools --account <a>`
for the YouTube part alone). Each one is a NEED line until it is done; every step is the owner's own (logins, consent screens).

- [ ] **Google Cloud project** (console.cloud.google.com): enable **YouTube Data API v3** and **YouTube Analytics API**;
  OAuth consent screen **External**, add yourself as a test user; once the first sign-in works, **publish the app ("In production")**:
  while it is in "Testing", Google expires refresh tokens after **7 days**.
- [ ] **Desktop OAuth client** (Credentials > Create OAuth client ID > Desktop app), for our collector and the API fallback sender:
  `python3 01_Main_Manager/setup/set_secret.py --account <a> --set YT_CLIENT_ID` and `--set YT_CLIENT_SECRET` (hidden prompts), then in
  **your own terminal** `python3 04_YouTube/tools/yt_oauth.py --account <a>` (Google opens in your browser; the refresh token goes into
  `.env` as `YT_REFRESH_TOKEN`). Check: `python3 04_YouTube/tools/yt_oauth.py --account <a> --check`.
- [ ] **Web OAuth client for Postiz**: redirect URI `<Postiz URL>/integrations/social/youtube` (e.g. `https://postiz.<domain>/integrations/social/youtube`);
  `python3 -m smm.postiz_stack set-provider YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET` (stack.env), then `python3 -m smm.postiz_stack up` [P7].
  Brand accounts need extra Workspace steps [P7].
- [ ] **Connect the channel in Postiz** (Add Channel > YouTube), then
  `python3 04_YouTube/tools/postiz_publish.py --account <a> channels --save youtube=<id>`.
- [ ] **Phone-verify the channel** (youtube.com/verify): needed for videos over 15 minutes (1-hour episodes) and custom thumbnails.
  Setup asks "Channel phone-verified?" and records your yes (`youtube/config.json` `channel_verified`).
- [ ] **YouTube API Services compliance audit form**: start it early (it can take weeks). Until it passes, uploads made through the
  API may be locked to private; our sender reports that as an owner step, it never retries in a loop.
- [ ] **Drive folders**: `INPUT/02_EDITED/youtube` (your model's long cut, Shorts, thumbnails, `.srt` captions) and `INPUT/04_GUESTS/<guest-slug>/`
  (your own files about a guest), set in `accounts/<a>/youtube/config.json` (`video_inbox`, `edited_inbox`, `guest_inbox`).
- [ ] Optional: `YOUTUBE_API_KEY` (competitor outliers, public data only).

Settings Postiz sends: `title` (2-100 chars), `type` public/unlisted/private, `selfDeclaredMadeForKids`, thumbnail and tags [P8]; the post
text is the description. No publishAt, captions or playlists in Postiz: captions and playlists go through the API "extras" after your yes
(D-29); end screens, cards, Test & Compare, paid promotion, pinning and Collabs are Studio steps for you ("To do" in CUE's report).
Quota (Google quota page, updated 3 Dec 2026): an upload is 1 unit in its own 100/day bucket; 10,000 units/day for the rest;
captions.insert 400, thumbnails.set 50 (ledger `youtube/board/yt_quota.json`; `SMM_YT_UPLOAD_COST=1600` restores the old cost).
Guests (D-30): a LinkedIn URL is an identifier only; agents never open it (WebFetch to linkedin.com is denied).

### Facebook Pages (team built, D-34; `05_Facebook/team/tools.json` in this order)

`python3 install.py <a>` runs these for an account with Facebook enabled (`SMM_PLATFORM=facebook python3 -m smm_core.setup_tools --account <a>`
for the Facebook part alone). Each one is a NEED line until it is done; every step is the owner's own.

- [ ] **The same Meta developer app as Instagram** (D-01; developers.facebook.com > My Apps): add **Facebook Login for Business**,
  redirect URI `https://postiz.<domain>/integrations/social/facebook`; the App ID and Secret are the `FACEBOOK_APP_ID/SECRET` Postiz
  already has for Instagram (stack.env; `python3 -m smm.postiz_stack set-provider` if not) [P9].
- [ ] **App Review list (Advanced Access)**: `pages_show_list`, `pages_manage_posts`, `pages_read_engagement`, `pages_manage_engagement`,
  `pages_read_user_content`, `read_insights`, `business_management`; for Messenger replies (FD-04) also `pages_messaging` and
  `pages_manage_metadata`. With a screencast of the flow "the owner approves in chat, then the system sends". **Business Verification**
  (Meta Business Suite > Settings > Security Center). Both take **weeks**: start on day one. Switch the app to **Live** (in Development
  mode API posts are seen only by app roles). Until then: research, planning and drafts run; numbers, replies and the fallback wait.
- [ ] **Connect the Page in Postiz** (Add Channel > Facebook > pick the Page), then
  `python3 05_Facebook/tools/postiz_publish.py --account <a> channels --save facebook=<id>`. Page only: Postiz has no Groups.
- [ ] **The Page token for our data tools** (collector, comments, Messenger, Collab invites, the Graph API fallback): Graph API Explorer
  > your app > a user token with the permissions above > the Access Token Tool's long-lived token > `GET me/accounts` > your Page's id and
  `access_token` (a Page token from a long-lived user token does not expire). In **your own terminal**:
  `python3 01_Main_Manager/setup/set_secret.py --account <a> --set FB_PAGE_ID` and `--set FB_PAGE_ACCESS_TOKEN` (hidden prompts).
  Check: `python3 05_Facebook/tools/fb_token.py --account <a> --check` (lists missing scopes; never prints the token).
- [ ] **Drive folder** `INPUT/02_EDITED/facebook` (your model's Facebook cuts, the full episode with "full" in its name, covers and
  cards), set in `accounts/<a>/facebook/config.json` (`video_inbox`, `edited_inbox`).
- [ ] **Instagram's "Share to Facebook" off** (Instagram > Settings > Accounts Center > Sharing across profiles): Facebook gets its
  own native posts with Facebook captions (FD-02). Setup asks; or answer CUE's question `FQ-autoshare`.
- [ ] Onboarding (`python3 -m smm.onboard --account <a> --platform facebook`): Page name and id, sender (`postiz` default, `api` =
  the Graph API fallback, FD-07), regions for the slot test, ramp (on: 3 / 6 / up to `posts_per_day`, FD-01), competitor Pages.

Settings Postiz sends (FacebookDto, commit 98ecd96): `post_type` (post or story), `title` (videos), `url` (a link card, text posts only),
`text_format_preset_id` (a background, 130 characters), `made_with_ai`; the post text is the caption. Postiz posts text and photos to
`/feed`, video to `/videos` (any length), stories to `/video_stories` and `/photo_stories`; no Groups and no Collab invites (our
`tools/fb_collab.py` sends those, only with the guest's recorded permission). Limits we keep: the Reels API 3-90 s and 30 a day,
scheduling 10 min to **30 days** through the Graph fallback (Meta's docs say 75 or 30; Postiz keeps its own queue), no story scheduling, no Groups API, about 2 external links a month (FD-05), Insights without
impressions (`05_Facebook/rules/PLATFORM_FACTS.md`).

**The owner's decisions are one exact word** (`python3 -m smm.cue done --account <a> <id> <word>`; any other text records
nothing and CUE asks again): a guest's Collab `FQ-...` yes | no; `FQ-autoshare` yes | no; a Facebook post or a YouTube API
upload that got no clear answer and could not be confirmed, `FQ-send-...` / `YQ-send-...` posted | resend | drop; a
YouTube API upload that gave up, `YQ-retry-...` retry | drop; any team's post whose Postiz create got no clear answer and that Postiz does not show, `PQ-send-...` posted | resend | drop. After a lost answer nothing is ever sent again by itself; every send attempt is also written to `accounts/<a>/<platform>/board/send_attempts.csv`, so a lost or cut log means "held for you", never "not sent".

### LinkedIn (team built, D-37; `06_LinkedIn/team/tools.json` in this order)

`python3 install.py <a>` runs these for an account with LinkedIn enabled (`SMM_PLATFORM=linkedin python3 -m smm_core.setup_tools --account <a>`
for the LinkedIn part alone). Each one is a NEED line until it is done; every step is the owner's own (the host signs in for his own
profile). Two authors, never mixed (LD-01): **HOST** = the host's personal profile, **PAGE** = the company Page. **Start the product
requests on day one: LinkedIn's approvals take days to weeks and have no published timeline.**

- [ ] **The LinkedIn developer app** (linkedin.com/developers/apps > Create app; the company Page as the app's Page, the Page super admin
  verifies it): products **Share on LinkedIn** (self-serve, `w_member_social`), **Sign In with LinkedIn using OpenID Connect**, and the
  **Advertising API** request Postiz needs (without it Postiz's tokens do not refresh) [P10]. Auth > redirect URLs:
  `https://postiz.<domain>/integrations/social/linkedin` and `/integrations/social/linkedin-page` (`python3 -m smm.postiz_stack callbacks`).
  The client id and secret go into the Postiz stack (`python3 -m smm.postiz_stack set-provider`) and, for our token check, into
  `accounts/<a>/.env` (`set_secret.py --set LINKEDIN_CLIENT_ID`, `--set LINKEDIN_CLIENT_SECRET`). **Risk:** LinkedIn bans gambling ads "of
  any kind"; the Advertising API request of a gambling-related brand may be refused. Then the host's Postiz connection is renewed by
  hand every 60 days, and Page posts go by hand until the Community Management API is approved (LF-14).
- [ ] **The Community Management API (company Page by API)**: only for a **registered legal organisation**, commercial use; a **NEW app
  with no other product**; the legal name, registered address, website, privacy policy and a **business email** (no personal mail);
  the Page super admin verifies the app. Development tier first (500 calls an app a day), Standard tier with a screencast per use case;
  a rejection means a new app and a new request [LinkedIn: community-management-app-review]. When approved: a token for a Page
  ADMINISTRATOR with `w_organization_social`, `r_organization_social`, `rw_organization_admin`, then in **your own terminal**
  `set_secret.py --account <a> --set LI_ORG_TOKEN` and `--set LI_ORG_URN` (`urn:li:organization:<Page id>`). Until then: Page posts via
  Postiz's `linkedin-page` channel (if the Advertising API was approved) or by hand (profile `platforms.linkedin.page_sender: hand`), and
  Page numbers from your own CSV export.
- [ ] **Connect the host and the Page in Postiz** (Add Channel > LinkedIn as the host; Add Channel > LinkedIn Page as a Page admin), then
  `python3 06_LinkedIn/tools/postiz_publish.py --account <a> channels --save linkedin=<id>` and `--save linkedin-page=<id>`. In each
  channel's settings leave **off**: Auto Repost Posts, Auto plug post, Add comments by a different account, Add Re-posters (pod-like).
- [ ] *(only for the REST fallback, polls by API or HOST replies by API)* **The host's member token**: developer portal > OAuth 2.0
  tools > `openid profile w_member_social` (the host signs in) > `set_secret.py --set LI_MEMBER_TOKEN` and `--set LI_MEMBER_URN`
  (`urn:li:person:<the OpenID sub>`). Member tokens last 60 days; the weekly `token-check` warns.
  Check every token: `python3 06_LinkedIn/tools/li_token.py --account <a> --check --scopes` (never prints a token).
- [ ] **Drive folder** `INPUT/02_EDITED/linkedin` (your model's 4:5 cuts with burned-in captions, covers, quote cards), set in
  `accounts/<a>/linkedin/config.json` (`video_inbox`, `edited_inbox`).
- [ ] **The hand-in folder** (`accounts/<a>/linkedin/inputs/handin`, or `handin_inbox` in that config): what the API cannot give —
  your analytics export, the comments on the host's posts, DMs to tag as leads, peer posts — as CSV
  (`python3 06_LinkedIn/tools/li_handin.py --account <a> template` prints the headers). Put files in with
  `python3 06_LinkedIn/tools/li_handin.py --account <a> add <file.csv>`: the folder is protected, so a file an agent writes there
  is removed (and a file you copy in by hand while an agent runs may be removed too: use `add`). Comments are taken only
  under posts the team knows are ours (its send logs, the Page, your analytics export); a comment under anyone else's post is
  listed for the host to answer himself (`community/LI_comment_yourself.csv`), never drafted or sent.
- [ ] Onboarding (`python3 -m smm.onboard --account <a> --platform linkedin`): the lead profile, the Page name and id, the senders (host
  `postiz` | `api`; Page `postiz` | `api` | `hand`; polls `hand` | `api`), who approves HOST posts (`owner` | `host`, LD-03), the
  newsletter (on: every 2 weeks, published by you by hand), peer voices.
- [ ] *(only when the host is not you, `host_approves: host`)* **The host's PIN**: the host sets their own PIN; if you set it, you hold the host's yes. The host himself runs
  `python3 06_LinkedIn/tools/li_host_yes.py --account <a> set-pin` and types a PIN (10+ characters with a letter and a digit or symbol; a passphrase is best) only he knows. Only a salted verifier and his public signing key are kept, in `accounts/<a>/.env` (never synced); both can be guessed offline by whoever can read that file, so use a long passphrase. If the PIN is ever set again without the old one, CUE's report says "host PIN was reset" and the host sees it at his next answer. 5 wrong PINs lock it for an hour (CUE's To do says so); the first set, every change and every reset are logged in `board/li_host_pin_events.csv`. He then reads
  each waiting HOST item (`list`, `show <id>`) and answers `answer LQ-host-<id> yes|no` with his PIN. You cannot answer these
  for him in CUE's chat (LD-03).

What goes where: one sender per post (LD-04). Postiz posts text, images, one video, a PDF document (`carousel_name`) and one first comment
by the same account; it has **no polls, captions files, thumbnails or newsletters**. The REST fallback (`tools/li_publish_api.py`) uses the
Posts / Images / Videos / Documents APIs with `Linkedin-Version: 202611` and creates a post in the hour before its slot (**the Posts API
has no scheduling**). The newsletter and Collaborative Post invites have **no API**: CUE lists them for you with the exact file
(`LQ-hand-...`: posted | drop). Comments on the host's posts are **not readable by API**: hand them in. Bots, extensions and AI agents on
linkedin.com are banned by LinkedIn: nothing here ever opens the website; the host comments on others' posts himself from the daily
list (`community/LI_engage_<date>.md`). Facts and sources: `06_LinkedIn/rules/PLATFORM_FACTS.md`.

### TikTok, X and others (not planned yet)

Postiz supports them (`TIKTOK_CLIENT_ID/SECRET`, `X_API_KEY/SECRET`, …) [P2]. TikTok pulls media from a public URL, so it needs
the public HTTPS address or R2 (section 7) [P11]. Add a section here when a team is planned.

---

## 4. Step by step

**How to read the commands.** `install.py` makes the virtual environment at the repo root: `social-media-management/.venv`.
Every command below that starts with `python3`/`python` runs **from `03_Instagram/` with that venv active**. Once per terminal:

```
cd ~/social-media-management/03_Instagram      # where you cloned it
source ../.venv/bin/activate                   # now `python3` is the venv's Python (it has pytest and the smm package)
```

Commands that start with `python3 install.py` or `./install.sh` run from the repo root (`cd ..`). Windows: `py` for `python3`,
`..\.venv\Scripts\Activate.ps1` for `source ../.venv/bin/activate`. Commands shown with `03_Instagram/...` in the path
(e.g. `python3 03_Instagram/tools/...`) run from the repo root with the venv active.

### 4.1 MacBook (today)

```
# 1. code
git clone https://github.com/offstage555-lang/social-media-management.git
cd social-media-management

# 2. everything free + Docker + Postiz, then the logins one by one (safe to run again)
./install.sh <account>          # = Python 3.10+ (Homebrew with your typed yes), then python3 install.py <account>
```

`install.py` steps: Python 3.10+ → `.venv` + `pip install -e "03_Instagram[all]" -c 03_Instagram/constraints.txt` (skipped when
nothing changed) → agents and skills into Claude Code → `accounts/<account>/` → `smm.setup_tools` (every tool in
`03_Instagram/team/tools.json`: install the free ones; **Docker Desktop with your yes**; then `smm.postiz_stack up` by itself; then
the logins) → hourly job (`smm.host`: launchd here) → next step.

What `smm.postiz_stack up` does (no manual steps):
1. clones `https://github.com/gitroomhq/postiz-docker-compose` into `~/.smm/postiz/postiz-docker-compose` (outside git) [P2];
2. writes `~/.smm/postiz/stack.env` once (0600): random `JWT_SECRET`, random Postgres password, `POSTIZ_PUBLIC_URL`;
3. writes `docker-compose.override.yml` (0600): our secrets and URLs (`MAIN_URL`, `FRONTEND_URL`, `NEXT_PUBLIC_BACKEND_URL=<url>/api`),
   `DISABLE_REGISTRATION=true`, `API_LIMIT=300`, `STORAGE_PROVIDER=local`, provider keys, port `127.0.0.1:4007` only;
4. `docker compose -f docker-compose.yaml -f docker-compose.override.yml up -d`, then waits until `http://localhost:4007` answers.

Your steps, in this order (setup prints each with the link):
1. **Docker Desktop**: type `y`, enter your Mac password for Docker's helper, open Docker once and accept its terms.
2. **Postiz admin**: open `http://localhost:4007` **in Chrome or Firefox** (Safari can drop Postiz's Secure login cookie on
   plain-http localhost; verify on install), sign up (email + a password you keep in your password manager).
3. **Public HTTPS address** (section 7), then `python3 -m smm.postiz_stack set-url https://postiz.<domain>` and `... up`.
4. **Developer apps** (section 3): `python3 -m smm.postiz_stack callbacks` prints the exact redirect URIs; setup asks for the keys in hidden prompts.
5. **Connect Instagram in Postiz** ("Add Channel"), then setup lists the channels and saves the Instagram id.
6. **Postiz API key**: Postiz > Settings > Public API; setup asks for `POSTIZ_API_URL` (`http://localhost:4007/api/public/v1`) and `POSTIZ_API_KEY`.
7. The rest of the logins (Claude Code, Drive, Meta token, sheet, optional YouTube key, news feeds).

Then:

```
cd 03_Instagram && source ../.venv/bin/activate
python3 -m smm.setup_tools --account <account> --check     # what is still missing
python3 -m smm.setup_tools --account <account> --verify    # live calls: Meta, Postiz, sheet, YouTube, Claude
python3 -m pytest -q                                       # every test passes (pytest is in the venv)
python3 tools/postiz_publish.py --account <account> channels   # Postiz answers with your channels
python3 tools/postiz_publish.py --account <account> health     # one API call: Postiz up and the key good
```

### 4.1a Third-party skills and the skill finder (D-26, installed by the same command)

`smm.setup_tools` also runs, with no questions:

1. **Pinned npm CLIs** into `~/.smm/third_party/node` (outside git, `npm install --save-exact`, telemetry off):
   `skills@1.12.2` (the skill finder, vercel-labs/skills, MIT), `hyperframes@0.10.80` (HTML to MP4/PNG, Apache-2.0; then
   `hyperframes telemetry disable`), `ffmpeg-skill@5.5.2` (formatting only, MIT). Needs Node.js 22+ (NEED NODEJS otherwise).
2. **Pinned skills** from `02_Common_Teams/third_party/skills.lock.json`: `python3 -m smm.skillfinder sync` fetches exactly one
   commit per repo (git sparse fetch into `~/.smm/third_party/src`), checks the licence file and the sha256 of each skill's
   files, and copies them to `.claude/skills/<name>/` (git-ignored) with `_SOURCE.md` (URL, commit, licence, hash) and `_LICENSE`.
   A licence or hash that does not match is not installed (NEED line). Skills: humanizer; ai-seo, seo-audit, copy-editing,
   content-strategy, copywriting, marketing-psychology; skill-creator, frontend-design, canvas-design, theme-factory, pdf,
   pptx, docx, xlsx; diagram-design; hyperframes, hyperframes-cli, hyperframes-registry; lower-thirds, motion-art-direction,
   animation-principles; cover-thumbnail-brief, linkedin-thought-leadership, x-thread-strategy; content-engine, brand-voice,
   market-research, article-writing (affaan-m/everything-claude-code, MIT, only these four folders); prompt-master
   (nidhinjs/prompt-master, MIT); i-have-adhd (ayghri/i-have-adhd, MIT, only when you type `/i-have-adhd`); and our own
   cm-ffmpeg-format. The repos from the "30 Claude Skills" list that were left out, and why (cookies or scrapers, coding
   only, no licence, AGPL, binaries), are in the lock's `not_added`.

3. **Session settings**: every sync merges into `.claude/settings.json` (git-ignored, your other keys stay) the env switches
   `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_NO_UPDATE_CHECK=1`, `DO_NOT_TRACK=1`, `DISABLE_TELEMETRY=1`,
   `HYPERFRAMES_STANDALONE_CLI_VERSION=0.10.80` (the HyperFrames skills' launcher otherwise runs the newest npm version) and
   deny rules for `hyperframes add/share/publish/cloud/lambda/auth/events/feedback`, `npx ffmpeg-skill`, `skills add`.
   Agent runs get the same env switches from the runner. Skills dropped from the lock are removed from `.claude/skills/`.
4. **npm lockfile**: the first install saves `02_Common_Teams/third_party/npm/package-lock.json` (integrity hashes of every
   dependency): commit it; later installs use `npm ci`. If npm publishes a `gitHead` for a CLI that differs from the lock's
   commit, that CLI is not used (NEED line).

Check any time: `python3 -m smm.skillfinder status` (from `03_Instagram/`) or `python3 -m smm.setup_tools --account <account> --check`.

New skills only through the gate (CUE, `01_Main_Manager/skills/mm-skill-finder/SKILL.md`): `search "<job>" --account <a>`
(writes `accounts/<a>/board/skill_candidates.md`) -> the owner's yes -> `approve <name> --words "<his words>"` -> `add <name>`
(pinned commit, installed gated with `disable-model-invocation`) -> the auditor's PASS in
`accounts/<a>/instagram/audits/skill_<name>.md` -> `release <name>`. Agents never install skills; they cannot run these commands.

Open the repo folder in Claude Code and say **"start, account <account>"**.

### 4.2 Linux server (later)

```
See section 0.2 for the exact commands (Docker's own packages via get.docker.com: Ubuntu's `docker.io`/`docker-compose-v2`
can be older than the Compose 2.24 our override needs, and Debian has no `docker-compose-v2`).
On Linux, setup never runs `sudo` or a piped script itself: such steps appear as `NEED` lines with the exact command.
The setup check requires Compose v2.24+ (`docker compose version`).

**Drive on a server (rclone instead of Drive for Desktop):**

```
rclone config                       # new remote "gdrive", type drive, scope drive.readonly
                                    # headless server: run `rclone authorize drive` on the Mac and paste the token
mkdir -p ~/smm-input
rclone copy gdrive:<Brand>/INPUT ~/smm-input --max-age 60d     # test once
```

Every 15 minutes (systemd user timer, or cron):

```
*/15 * * * * rclone copy gdrive:<Brand>/INPUT $HOME/smm-input --max-age 60d >> $HOME/smm-input/rclone.log 2>&1
```

Then point `accounts/<account>/instagram/config.json` at `~/smm-input/01_VIDEO`, `~/smm-input/02_EDITED/instagram`,
`~/smm-input/03_PHOTO` (setup asks). The edited files must be complete before the owner approves: approval stores their sha256.

**Or let the system fetch:** `tools/drive_fetch.py` (job `drive-fetch`) does the same copy with `SMM_RCLONE_REMOTE=gdrive`
and `config.json` `drive_folders` paths, or with the Drive API (section 0.1 step 3), and points the inboxes at its cache.

**Hourly run:** `install.py` calls `smm.host --install`, which writes and enables
`~/.config/systemd/user/smm-<account>.{service,timer}` (minute 2 of every hour; the service reads
`~/.config/smm/claude.env`). Keep user timers running after logout: `sudo loginctl enable-linger $USER`. Cron alternative
(used by itself when there is no user systemd):
`2 * * * * cd ~/social-media-management/03_Instagram && ../.venv/bin/python -m smm.cue tick --account <account> >> ../accounts/<account>/logs/tick.log 2>&1`

**Claude Code on a server:** `claude setup-token` on a logged-in machine, then on the server, from the repo root with the venv active: `python3 01_Main_Manager/setup/set_secret.py --claude-token`.

### 4.3 Adding the next platform (X, others; YouTube, Facebook and LinkedIn are built, D-28, D-34, D-37)

1. Build the team folder (`05_Facebook/` …) from `02_Common_Teams/platform_template/`, with the owner's yes.
2. Enable it in the profile (`python3 -m smm.onboard --account <a> --platform <id>`); setup then covers its tools.json
   (`SMM_PLATFORMS=instagram,youtube,...` overrides the list).
3. Developer app (section 3) → keys via `python3 -m smm.postiz_stack set-provider` → `python3 -m smm.postiz_stack up` (venv
   active, from any team folder) → connect the channel in Postiz → `python3 <team>/tools/postiz_publish.py --account <a> channels --save <id>=<channel id>` → add its `slots` to `accounts/<a>/postiz.json`.
4. Its edited media go to `INPUT/02_EDITED/<platform>`. Update this guide (section 12).

---

## 5. Secrets and settings (names only)

| Where | Names | Set by |
| --- | --- | --- |
| `accounts/<account>/.env` (git-ignored, 0600) | `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_HOST`, `IG_API_VERSION`, `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET`, `POSTIZ_API_URL`, `POSTIZ_API_KEY`, `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`, `OUTPUT_WEBHOOK_URL`, `OUTPUT_WEBHOOK_TOKEN`, `YOUTUBE_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` (YouTube), `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN` (Facebook), `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET`, `LI_MEMBER_TOKEN`, `LI_MEMBER_URN`, `LI_ORG_TOKEN`, `LI_ORG_URN`, optional `LI_API_VERSION` (LinkedIn) | `01_Main_Manager/setup/set_secret.py` (hidden prompt), opened by `smm.setup_tools` |
| `accounts/<account>/postiz.json` (git-ignored; not secret) | `channels.<platform>.id/identifier` (LinkedIn: `channels.linkedin` for the host, `channels.linkedin-page` for the Page), `window.<platform>` (`"10:00-23:00"` account time, D-24), `per_day.<platform>` (max 16), optional `slots.<platform>` (account time `HH:MM` list, kept inside the window), `max_per_tick` | `postiz_publish.py channels --save`, the owner/CUE |
| `accounts/<account>/instagram/config.json` | `video_inbox`, `edited_inbox`, `photo_inbox`, `news_feeds`, `hashtags`, `youtube_queries` | `smm.setup_tools` |
| `accounts/<account>/youtube/config.json` | `video_inbox`, `edited_inbox` (`INPUT/02_EDITED/youtube`), `guest_inbox` (`INPUT/04_GUESTS`), `channel_verified` | `smm.setup_tools` (YouTube) |
| `accounts/<account>/facebook/config.json` | `video_inbox`, `edited_inbox` (`INPUT/02_EDITED/facebook`), `ig_autoshare_off` | `smm.setup_tools` (Facebook), CUE (`FQ-autoshare`) |
| `accounts/<account>/linkedin/config.json` | `video_inbox`, `edited_inbox` (`INPUT/02_EDITED/linkedin`), `handin_inbox`, `li_cadence_start` (written once) | `smm.setup_tools` (LinkedIn), the owner |
| `~/.smm/postiz/stack.env` (0600, outside git) | `JWT_SECRET`, `POSTGRES_PASSWORD`, `POSTIZ_PUBLIC_URL`, `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET`, `INSTAGRAM_APP_ID`, `INSTAGRAM_APP_SECRET`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET`, `TIKTOK_CLIENT_ID`, `TIKTOK_CLIENT_SECRET`, optional `API_LIMIT`, `POSTIZ_BIND`, `STORAGE_PROVIDER`, `CLOUDFLARE_*` | `smm.postiz_stack` (random ones), `set-url`, `set-provider` |
| `~/.config/smm/claude.env` (server only; Windows `%APPDATA%\smm\`; the old `~/.config/aiteam-hive/` is still read) | `CLAUDE_CODE_OAUTH_TOKEN` | `set_secret.py --claude-token` |
| Claude Code cloud task environment | the `.env` names above (optionally `SMM_<ACCOUNT>__<NAME>`), `GOOGLE_SERVICE_ACCOUNT_JSON` | the owner, in the task settings (section 0.1) |

Never in git, chat, the sheet or a report. Agents' environment has no `POSTIZ_*` / Meta keys; `.env` reads are denied to agents.

---

## 6. How scheduling works (D-20)

- Every scheduled post on every platform goes through Postiz via `03_Instagram/tools/postiz_publish.py`, run by the hourly
  `publish-due` job, only for a version with the owner's valid yes (48 h), unchanged text and media, passing the checker and the media spec check.
- Slot: the post's `Publish at: YYYY-MM-DD HH:MM` (account time); else the next free slot inside the posting window (D-24: default
  10:00-23:00 in the account's timezone (profile `posting_window`), 16 a day spread evenly, `postiz.json` `window` / `per_day`, or the owner's `slots` list kept inside the
  window). Postiz's own find-slot (`GET /find-slot/{id}`) [P5] is only a fallback that the window normally never needs. A
  passed `Publish at` is refused (new slot, new yes).
- The tool uploads the file (`POST /upload`, multipart `file`; jpeg/png/gif/webp/avif/bmp/tiff/mp4) [P12], then
  `POST /posts` with `type: schedule`, the UTC `date`, the integration id, the caption and `settings.__type` (`instagram`,
  `post_type: post`; a Reel is a single video with `post_type: post`) [P13][P14]. Auth header: `Authorization: <key>`, no "Bearer" [P5].
- Never twice: `board/postiz_log.csv` (+ `board/published.csv`); before **every** create the tool looks for the same post
  (channel + caption) in Postiz (`GET /posts`, one call), so even a lost log row never sends it again [P15].
- After the slot, `reconcile` reads each post's state (`QUEUE`, `PUBLISHED` with `releaseURL`, `ERROR` with `error`) [P15]:
  live links appear in CUE's report; errors go to **Problems** and are never resent automatically.
- Volume (D-23): ~400-500 shorts a month per platform ≈ 15-17 a day per platform. The caption job writes a daily batch
  (`pack/<week>/<date>/`), `postiz.json` starts with the posting window (16 slots a day per platform), and **bulk approval is
  the policy**: CUE offers a day's (or a week's) pack and the owner answers it in one go (`smm.approve list --pack <date>`,
  `yes --pack <id>`: one ledger row per post, each with its own sha256; single posts can still be rejected or left out). Postiz limits create-post calls per hour
  (`API_LIMIT`; default 90 self-hosted per the docs, the shipped compose sets 30, **we set 300**) [P5][P16]; the runner sends at
  most `max_per_tick` (10) posts per tick per account, so a backlog drains over a few hours. The platforms' own daily publishing
  limits still apply (Instagram's content publishing limit: verify on install in Meta's docs).
- PAUSE: `smm.runner pause` stops sending; posts already waiting in Postiz are listed in `board/postiz_to_cancel.csv`; the owner
  runs `python3 03_Instagram/tools/postiz_publish.py --account <account> cancel` from the repo root (`DELETE /posts/{id}`) [P17].
- The owner says **no** to, or **edits**, a post that is already in Postiz: `smm.approve` deletes the old version from Postiz at
  once (`withdraw`; the hourly tick retries if Postiz is down) and the new version waits until the old one is gone: never two.
- Failures are per post: a post Postiz refuses is final for that version (Problems; a new yes lifts it); other errors retry at most
  3 times. A Postiz-wide outage (not reachable, 5xx, 429) is a wait, not a failure: the job backs off (1, 2, 4 h) and resumes
  by itself; nothing is frozen. A create call with a lost answer is looked up at the next tick by our key (channel + our slot,
  caption compared without HTML): found = recorded, never sent twice; nothing at our slot = sent again (counts in the 3 tries).
- Under `board/PAUSE` every entry point refuses to send (runner and a direct `postiz_publish.py send`).
- Postiz posts from the PC, and Instagram downloads the video from it at the slot, so a post goes out only while the PC is on.
  A slot that passes while it is off is moved to the next free slot inside the window when it wakes (section 0.0, D-24).
- Nobody posts through the Postiz app, its MCP server or its CLI for us; agents have no access.

---

## 7. Ports, firewall and HTTPS

| Port | Service | Bound to | Open to the internet? |
| --- | --- | --- | --- |
| 4007 | Postiz web + API (container port 5000) | 127.0.0.1 (our override) | **No**: only through the HTTPS proxy/tunnel |
| 7233 | Temporal gRPC | 127.0.0.1 (official compose) [P2] | No |
| 8080 | Temporal UI | 127.0.0.1 (official compose) [P2] | No |
| 5432 / 6379 / 9200 | Postgres, Redis, Elasticsearch | Docker network only | No |
| 443 | your reverse proxy (server) | public | Yes (server with Caddy/nginx); none needed with Cloudflare Tunnel |

Why HTTPS: Postiz's login cookie is `Secure`, so plain HTTP works only on localhost [P4]; the platforms send OAuth callbacks to
`<public URL>/integrations/social/<provider>` [P6][P7][P9][P10]; Meta downloads the media from a public URL when it publishes
(Postiz's uploads with local storage are served under `<public URL>/uploads/…`) [P11]. Platforms that pull media cannot reach
localhost [P11]. Webhooks from Postiz also need a public endpoint [P18] (we do not use them; `reconcile` polls instead).

**Option A, free, no domain: Tailscale Funnel** (gives `https://<machine>.<tailnet>.ts.net`; Funnel is on all plans, including the free Personal plan; verify on install).
Steps (verify on install; Tailscale's menus and the `--bg` flag can change: without `--bg`, keep the command running):

```
brew install --cask tailscale              # or the Mac App Store app; open it and sign in (Google/Apple/GitHub)
# admin console (login.tailscale.com/admin): DNS > enable MagicDNS and HTTPS Certificates;
# the first `tailscale funnel` run prints a link to allow Funnel for this machine: open it, approve
tailscale funnel --bg 4007                 # App Store app: /Applications/Tailscale.app/Contents/MacOS/Tailscale funnel --bg 4007
tailscale funnel status                    # shows https://<machine>.<tailnet>.ts.net
cd 03_Instagram && source ../.venv/bin/activate
python3 -m smm.postiz_stack set-url https://<machine>.<tailnet>.ts.net && python3 -m smm.postiz_stack up
```

The address stays the same while the machine name and tailnet stay the same (do not rename the Mac afterwards: every redirect
URI would change). Linux: `curl -fsSL https://tailscale.com/install.sh | sh`, `sudo tailscale up`, `sudo tailscale funnel --bg 4007`.
Funnel has bandwidth limits that Tailscale does not publish exactly; 400-500 short videos a month should fit (verify on install).

**Not for real use: Cloudflare quick tunnel** (`cloudflared tunnel --url http://localhost:4007`): free and instant, but the
`https://<random>.trycloudflare.com` address changes on every restart, which breaks every OAuth redirect URI and the media URLs of
posts already scheduled. Use it only to test.

**Option B, the stable choice: your own domain + Cloudflare Tunnel** (no open port; the domain costs money, the tunnel is free).

```
brew install cloudflared
cloudflared tunnel login                     # browser login to Cloudflare
cloudflared tunnel create postiz
cloudflared tunnel route dns postiz postiz.<domain>
# ~/.cloudflared/config.yml:
#   tunnel: postiz
#   credentials-file: /Users/<you>/.cloudflared/<tunnel id>.json
#   ingress:
#     - hostname: postiz.<domain>
#       service: http://localhost:4007
#     - service: http_status:404
cloudflared service install                  # no sudo: a user LaunchAgent that reads ~/.cloudflared/config.yml
                                             # (with sudo it is a LaunchDaemon that reads /etc/cloudflared/config.yml; verify on install)
cd 03_Instagram && source ../.venv/bin/activate
python3 -m smm.postiz_stack set-url https://postiz.<domain> && python3 -m smm.postiz_stack up
```

**Linux server: Caddy** (automatic certificates) — `/etc/caddy/Caddyfile`:

```
postiz.<domain> {
    reverse_proxy localhost:4007
}
```

Firewall (ufw): `sudo ufw allow 22,80,443/tcp && sudo ufw enable`; nothing else. Large videos: Caddy has no default body limit;
with nginx set `client_max_body_size 1g;` and websocket headers (see Postiz's nginx page) [P19].

**Media without a public Postiz:** set Cloudflare R2 storage instead (`STORAGE_PROVIDER=cloudflare` + `CLOUDFLARE_*` in
`stack.env`, then `up`) [P11]. OAuth callbacks still need HTTPS for Meta outside development mode (verify on install).

---

## 8. Backups

| What | How | How often |
| --- | --- | --- |
| Postiz database + uploads | `cd 03_Instagram && ../.venv/bin/python -m smm.postiz_stack backup` → `~/.smm/postiz/backups/` (pg_dump + uploads tar; keeps the newest 14 of each) | daily (add to cron/launchd) |
| Postiz secrets | copy `~/.smm/postiz/stack.env` to your password manager | after each change |
| Account data | `accounts/<account>/` (ledger, logs, outputs, `.env`, `postiz.json`): Time Machine on the Mac, or the private state repo / an encrypted tar on a server | daily |
| Media | already on Google Drive | — |
| Ledger key, anchors, owner key | `~/.config/smm/ledger/` and `~/.config/smm/owner/` (folders 0700, files 0600): into your password manager or an encrypted backup; without them every decision counts as none (STOP in To do) | after setup and each PIN change |

Restore: `up` on a fresh machine with the same `stack.env`, then `docker exec -i postiz-postgres psql -U postiz-user postiz-db-local < postiz-db-<date>.sql`
and untar uploads into the `postiz-docker-compose_postiz-uploads` volume (volume name: verify on install with `docker volume ls`).

---

## 9. Updating

```
cd ~/social-media-management && git pull
python3 install.py <account>                   # same steps as the first install; safe to run again (pip only when pyproject changed)
cd 03_Instagram && source ../.venv/bin/activate
python3 -m pytest -q
python3 -m smm.postiz_stack backup && python3 -m smm.postiz_stack update     # git pull compose repo, docker compose pull, up -d
python3 -m smm.skillfinder status                                             # pinned skills and CLIs (install.py re-syncs them)
cd ../02_Common_Teams/engine && python3 -m pytest -q                          # the common engine's own tests
```

A new version of a third-party skill or CLI is a change to `02_Common_Teams/third_party/skills.lock.json` (new commit, hash,
licence checked again, the auditor's review) with the owner's yes; `git pull` + `install.py` then installs exactly that.

Before a Postiz major upgrade read the compose repo's warning (older versions needed a Temporal migration) [P2].
Uploads housekeeping: at 500+ videos a month, delete published media older than 30-60 days from Postiz's media library
(or use R2 with a lifecycle rule) — the originals stay on Drive (verify the media-library delete option on install).

---

## 10. Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `NEED DOCKER_RUNNING` | Docker Desktop not started / terms not accepted | open Docker, wait for "Engine running", run setup again |
| Report: "Because the PC was off, N post(s) missed their slot; they moved to the next free slots" | the PC was off or asleep at those slots (D-24) | nothing to do: they moved inside the posting window; to avoid it, keep the PC awake while plugged in (section 0.0) |
| Report: "State repo push failed" (cloud only) | two sessions pushed at once and 3 merges failed | run `state_sync.py --account <a> push` once more; nothing was deleted |
| `Postiz did not answer on http://localhost:4007` | first image download, low RAM, a failed container | `cd 03_Instagram && ../.venv/bin/python -m smm.postiz_stack status`; `docker compose logs postiz` in `~/.smm/postiz/postiz-docker-compose`; give Docker 4 GB+ |
| Login page loops back | HTTP on a non-localhost address (Secure cookie) | use the HTTPS address; `NOT_SECURED` only on a trusted LAN [P4] |
| `NEED POSTIZ` / HTTP 401 | key missing or wrong | new key in Postiz > Settings > Public API; `set_secret.py --account <a> --set POSTIZ_API_KEY` |
| `NEED POSTIZ_CHANNEL` | channel id not saved | `postiz_publish.py --account <a> channels --save instagram=<id>` |
| HTTP 429 in Problems | Postiz hourly `API_LIMIT` reached | retried next tick by itself; raise `API_LIMIT` in `stack.env`, then `up` |
| "Postiz posted at the slot but Instagram refused it" (Postiz ERROR) | permission not approved, media not reachable from the internet, spec problem | check the error text; App Review / tester role [P6]; public HTTPS or R2; fix it, then the owner gives a new yes (a new version) and the publisher sends it (never post from the Postiz app) |
| "Insufficient developer role" | account is not a tester on the app | App Roles > Instagram Tester, accept in Instagram settings [P6] |
| LinkedIn `NotEnoughScopes` | a scope/product missing | add the products of section 3 [P10] |
| Post stays `sending` | the run stopped mid-call | the next tick looks it up in Postiz by our key; never doubled |
| "Postiz is down/broken" in Problems | Postiz down (Mac asleep, Docker stopped) or overloaded | nothing to do if it comes back; else `postiz_stack status`; posts resume by themselves |
| `NEED POSTIZ_PUBLIC_URL` | Postiz gave a localhost media URL | set the public HTTPS address (section 7) or R2 |
| "old version ... still in Postiz" | your no/edit could not delete the old post yet (Postiz down) | the next tick deletes it; the new version waits |
| Runner did not run | Mac asleep / timer off | `launchctl list | grep smm`, `systemctl --user list-timers`, `crontab -l`, `schtasks /Query /TN SMM-<a>`, or the cloud task's run history |
| "put a new value into the cloud task's environment" in To do | the weekly token refresh in the cloud | section 0.1 step 5 |
| `NEED DRIVE_API` / `NEED DRIVE_FOLDERS` | cloud or server without Drive for Desktop | section 0.1 step 3 |

---

## 11. Sources (checked 25 Dec 2026)

- [P1] Postiz system requirements: https://docs.postiz.com/self-host/installation/system-requirements
- [P2] Official compose repo (services, ports, env, Temporal warning): https://github.com/gitroomhq/postiz-docker-compose ; install page https://docs.postiz.com/self-host/installation/docker-compose
- [P3] Postiz app (AGPL-3.0): https://github.com/gitroomhq/postiz-app
- [P4] Configuration reference (`DISABLE_REGISTRATION`, `API_LIMIT`, `NOT_SECURED`, required env): https://docs.postiz.com/self-host/configuration/reference
- [P5] Public API overview (auth header, rate limits, find-slot): https://docs.postiz.com/public-api ; https://docs.postiz.com/public-api/integrations/find-slot
- [P6] Instagram provider setup: https://docs.postiz.com/self-host/providers/instagram
- [P7] YouTube provider setup: https://docs.postiz.com/self-host/providers/youtube
- [P8] YouTube post settings: https://docs.postiz.com/public-api/providers/youtube
- [P9] Facebook provider setup: https://docs.postiz.com/self-host/providers/facebook
- [P10] LinkedIn provider setup: https://docs.postiz.com/self-host/providers/linkedin
- [P11] Uploads and storage (local vs R2, public URLs): https://docs.postiz.com/self-host/configuration/uploads
- [P12] Upload file: https://docs.postiz.com/public-api/uploads/upload-file (and upload limits: https://docs.postiz.com/general/troubleshooting/uploads)
- [P13] Create post: https://docs.postiz.com/public-api/posts/create
- [P14] Instagram post settings: https://docs.postiz.com/public-api/providers/instagram
- [P15] List posts (states, releaseURL, error): https://docs.postiz.com/public-api/posts/list
- [P16] Compose default `API_LIMIT: 30` [P2]; docs default 90 [P5]
- [P17] Delete post: https://docs.postiz.com/public-api/posts/delete
- [P18] Webhooks: https://docs.postiz.com/general/automations/webhooks
- [P19] Reverse proxies: https://docs.postiz.com/self-host/reverse-proxies/nginx , https://docs.postiz.com/self-host/reverse-proxies/caddy
- Cloudflare Tunnel: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/ (quick tunnels: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/)
- Tailscale Funnel (all plans; needs MagicDNS, HTTPS certificates, the `funnel` node attribute; ports 443/8443/10000; URL `https://<device>.<tailnet>.ts.net`; non-configurable bandwidth limits): https://tailscale.com/docs/features/tailscale-funnel , CLI: https://tailscale.com/docs/reference/tailscale-cli/funnel
- Docker Desktop (Homebrew cask `docker-desktop`): https://formulae.brew.sh/cask/docker-desktop
- Third-party skills and CLIs (checked 28 Dec 2026, pinned commits in `02_Common_Teams/third_party/skills.lock.json`): skills CLI https://github.com/vercel-labs/skills (`skills find`, telemetry `DISABLE_TELEMETRY`/`DO_NOT_TRACK`); HyperFrames https://github.com/heygen-com/hyperframes ; ffmpeg-skill https://github.com/kajisho5/ffmpeg-skill ; https://github.com/anthropics/skills ; https://github.com/coreyhaines31/marketingskills ; https://github.com/blader/humanizer ; https://github.com/cathrynlavery/diagram-design ; https://github.com/iart-ai/motion-skills ; https://github.com/Ootto-AI/claude-content-skills ; https://github.com/affaan-m/everything-claude-code ; https://github.com/nidhinjs/prompt-master ; https://github.com/ayghri/i-have-adhd ; Openverse API https://api.openverse.org/v1/ (WordPress/openverse, MIT). Remotion's licence (free only up to 3 people): https://www.remotion.dev/docs/license

---

## 12. Keep this guide updated

When a platform team is added (YouTube, Facebook, LinkedIn, X, …), or Postiz, a developer app or an install step changes:
update sections 0, 3, 4.3, 5 and 10 **in the same change**, add the tool entries to that team's `team/tools.json`, and remove
"verify on install" from every line you confirmed. This guide must always install **every** platform in one go.
