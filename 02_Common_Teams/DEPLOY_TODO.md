# DEPLOY_TODO — what only the install / deploy on the owner's machine can do

Everything else is in the repository and tested with fakes. These steps need the owner's own machine, his logins or
his typed yes; the deploy prompt walks them one at a time (CUE, `01_Main_Manager/CLAUDE.md` "Start"). Secrets only
through `01_Main_Manager/setup/set_secret.py` (hidden prompt) in his own terminal, never in chat. Each step names the
check that proves it worked.

## 1. Machine and install
- [ ] Clone the repo on the owner's PC (MacBook first; Windows/Linux also supported, D-24). Python 3.10+.
- [ ] `python3 install.py <account>` in his own terminal (venv, free tools, agents and skills into `.claude/`, account folder,
      hourly job). Check: `python3 -m smm.setup_tools --account <a> --check` (every team: `--platform youtube`).
- [ ] Homebrew packages need his typed yes in his terminal (macOS); `sudo`/installer commands are shown as his own one-liners
      (Linux/Windows). Node.js 22+ for the pinned npm CLIs (`skills`, `hyperframes`, `ffmpeg-skill`); check `npm --version`.
- [ ] Docker Desktop installed and started, its terms accepted by him (Postiz runs in Docker). Check: `NEED DOCKER_RUNNING` gone.
- [ ] The hourly job loaded: launchd (macOS), systemd user timer or cron (Linux, `sudo loginctl enable-linger $USER`), Task
      Scheduler (Windows). `python3 -m smm.host --install <a>`; check `launchctl list | grep smm` / `systemctl --user list-timers`
      / `schtasks /Query /TN SMM-<a>`. Its log: `accounts/<a>/logs/tick.log`.

## 2. Sleep guard (D-31)
- [ ] Keep-awake tool present: macOS `caffeinate` (built in), Linux `systemd-inhibit` (systemd), Windows nothing to install.
      Check: `python3 -m smm_core.sleep_guard status --account <a>` shows `"supported": true` after the first tick in the window.
- [ ] Pre-sleep hook, written by `python3 -m smm_core.sleep_guard hooks --account <a>` into `accounts/<a>/host/`, turned on:
  - macOS: `brew install sleepwatcher`, `brew services start sleepwatcher`, copy `host/sleep.sh` to `~/.sleep`, `chmod +x ~/.sleep`.
  - Linux: `sudo cp host/smm-presleep-<a>.service /etc/systemd/system/ && sudo systemctl enable smm-presleep-<a>`.
  - Windows: `schtasks /Create /TN SMM-presleep-<a> /XML host\smm_presleep_<a>.xml`.
  Check: put the PC to sleep once with a post queued in Postiz; `accounts/<a>/board/pre_sleep.json` shows it held, and the next
  tick hands it over again.
- [ ] macOS laptop lid: the guard keeps the system awake while plugged in; on battery with the lid closed macOS can still sleep
      (the pre-sleep hold covers that). Suggest (never force) "Prevent automatic sleeping on power adapter" (INSTALL_GUIDE 0.0).

## 3. Logins (one at a time, `team/tools.json` login steps)
- [ ] Claude Code: `claude` in his terminal, sign in (Pro/Max). Check: no `NEED CLAUDE_LOGIN` in the report.
- [ ] Google Drive for Desktop signed in, INPUT folders in Stream/Mirror mode; setup finds `INPUT/01_VIDEO`,
      `INPUT/02_EDITED/instagram`, `INPUT/02_EDITED/youtube`, `INPUT/03_PHOTO`, `INPUT/04_GUESTS` (or the Drive API / rclone on a server).
- [ ] Meta: the Meta app (D-01), the Instagram token and IG_USER_ID (`set_secret.py`), App Review for hashtag search, DMs and
      comment replies, Business Verification (weeks: start on day one).
- [ ] Postiz: `python3 -m smm.postiz_stack up`; the admin sign-up in Postiz (his password, only there); the public HTTPS address
      (Tailscale Funnel or Cloudflare Tunnel; `postiz_stack set-url`); the Meta developer app keys and the Google Web OAuth client
      in Postiz's stack.env (hidden prompt); Instagram and YouTube connected in Postiz; the Postiz API key (`set_secret.py`);
      channel ids saved (`postiz_publish.py channels --save instagram=<id>`, `04_YouTube/tools/postiz_publish.py ... --save youtube=<id>`).
- [ ] Google Cloud project for YouTube: Data API v3 + Analytics API enabled, consent screen published "In production", the
      Desktop OAuth client (YT_CLIENT_ID / YT_CLIENT_SECRET), then `python3 04_YouTube/tools/yt_oauth.py --account <a>` in his
      terminal (his Google sign-in). Check: `yt_oauth.py --check`.
- [ ] YouTube channel phone verification (youtube.com/verify), Intermediate features on; the API compliance audit form (weeks;
      until then API uploads may be locked private).
- [ ] Playlists: after the YouTube sign-in, `python3 04_YouTube/tools/yt_upload.py --account <a> playlists` reads the channel's
      playlists by name (or he gave ids at onboarding, question `yt_playlists`).
- [ ] Facebook (D-34): the same Meta app as Instagram with Facebook Login for Business (redirect `/integrations/social/facebook`),
      the App Review list of INSTALL_GUIDE (Facebook) and Business Verification (weeks: start on day one), the app Live; the Page
      connected in Postiz and saved (`05_Facebook/tools/postiz_publish.py --account <a> channels --save facebook=<id>`); the Page
      token (`set_secret.py --set FB_PAGE_ID`, `--set FB_PAGE_ACCESS_TOKEN`). Check: `python3 05_Facebook/tools/fb_token.py --account <a> --check`
      shows no missing scopes.
- [ ] Facebook: Drive `INPUT/02_EDITED/facebook`; Instagram's "Share to Facebook" off (FD-02, setup asks or `FQ-autoshare`).
- [ ] LinkedIn (D-37; `INSTALL_GUIDE.md` LinkedIn): the developer app (Share on LinkedIn, OpenID Connect, the Advertising API
      request for Postiz; it may be refused for a gambling-related brand: then by hand), its redirect URLs `/integrations/social/linkedin`
      and `/linkedin-page`, `LINKEDIN_CLIENT_ID/SECRET` in the Postiz stack and `.env`; **day one: the Community Management API request
      on a NEW app** (registered company, business email, the Page super admin verifies). Connect the host and the Page in Postiz
      (`06_LinkedIn/tools/postiz_publish.py --account <a> channels --save linkedin=<id>` and `--save linkedin-page=<id>`; leave the
      Auto Repost / Auto plug / other-account comments / Re-posters extras off). Optional: `LI_MEMBER_TOKEN/URN` (REST fallback, polls,
      HOST replies), `LI_ORG_TOKEN/URN` after the approval. Check: `06_LinkedIn/tools/li_token.py --account <a> --check --scopes`.
- [ ] LinkedIn: Drive `INPUT/02_EDITED/linkedin` (4:5 cuts); the hand-in folder `accounts/<a>/linkedin/inputs/handin`
      (`li_handin.py --account <a> template`).
- [ ] Optional: the public YouTube API key, news RSS feeds.

## 4. Input Master sheet
- [ ] Copy the sheet, paste `01_Main_Manager/input_master/InputMaster.gs` (Extensions > Apps Script), deploy it as a web app
      (Execute as: Me, Who has access: Anyone), allow his Google login, paste the /exec URL into `set_secret.py` (INPUT_SHEET_URL);
      `input_master.py init` (token). Check: `input_master.py pull` prints the summary.
- [ ] Until then (or offline): a sheet export works the same: `input_master.py import --file <export.csv|json>` or
      `python3 -m smm.onboard --account <a> --sheet-file <export>`.
- [ ] Onboarding answers he did not give in the sheet: `python3 -m smm.onboard --account <a> --next` in chat with CUE.

## 5. First real run
- [ ] `python3 -m smm.cue tick --account <a>` once by hand; the report (`smm.cue report`) has no NEED lines left except the ones
      waiting for Meta/Google reviews.
- [ ] The first weekly plan approved by him; the first combined pack (`CPK-...`) answered by him; the first post seen live.
- [ ] Optional cloud task (`01_Main_Manager/setup/CLOUD_TASK_PROMPT.md`): the private state repo and the task's environment
      secrets; only one runner per account (never the PC job and the cloud task together).

## 6. What stays with the owner after deploy (not deploy steps)
- Every approval (weekly plan, combined packs, replies, `no` with his reason), his answers to the teams' questions
  (`smm.cue done <id>`), recording the episodes and his model's cuts into `INPUT/02_EDITED/<platform>`.
- The guest's tag / Collab permission (D-10): the person in the profile's `guest_permission_by` confirms the guest said yes
  before a post tags the guest or a Collab invite goes out; the team never assumes it.
- Facebook-only steps: Page settings (category, about, action button, pinned post), posting in his Groups by hand (no API),
  the guest's Page accepting a Collab, his answers to the Collab permission questions (`FQ-...`), any boost (not planned).
- LinkedIn-only steps (LD-04..LD-08): publishing the newsletter and every post CUE lists "by hand" (answer `LQ-hand-...` posted |
  drop), pasting hand replies, person tags and Collaborative Post invites (only with the guest's `LQ-guest` yes), the daily comments
  on others' posts from `community/LI_engage_<date>.md` (the host, by hand, never automated), profile and Page edits (headline, About,
  Featured with the episode link), Live and Events, connection requests and DMs, the analytics export and the host's comments as CSV.
- Studio-only YouTube steps (thumbnail via "Get suggestions" with the faces rechecked, end screen, cards, Test & Compare, paid
  promotion, pinned comment, Collab invite, making an audit-locked upload public); Friday retention screenshots (Instagram).
- Pause / resume, `postiz_publish.py cancel` during a pause, `runner clear` of a frozen job, applying upskill proposals.
