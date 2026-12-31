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

## 5a. Checks only the owner's machine can do (full 5-layer test, 30 Dec 2026)
The full test ran everything offline with a fake `claude`, fake Postiz and FAKE secrets; these points need his machine:
- [ ] pip and npm reach PyPI and npmjs from his network (the test machine could not: every media package and the three
      pinned npm CLIs were NEED lines). Check: `python3 -m smm.setup_tools --account <a> --check` has no `NEED PIP`,
      `NEED FASTER_WHISPER`, `NEED SKILLS_CLI`, `NEED HYPERFRAMES_CLI`, `NEED FFMPEG_SKILL_CLI`.
- [ ] Commit the npm lockfile the first install writes (`02_Common_Teams/third_party/npm/package-lock.json`, INSTALL_GUIDE
      "npm lockfile"); later installs use `npm ci`.
- [ ] One real headless AI run after `claude` is logged in (the test proved the runner's exact flags parse with Claude Code
      2.1.358 and a not-logged-in CLI becomes `NEED CLAUDE_LOGIN`, but no model ran): `python3 -m smm.cue tick --account <a>`,
      then the first-audit file exists and `logs/runs.csv` shows `first-audit,ai,1`.
- [ ] The scheduler really fires: macOS `launchctl list | grep smm` and a new line in `accounts/<a>/logs/tick.log` at :02;
      Linux `systemctl --user list-timers` (or the cron line); Windows `schtasks /Query /TN SMM-<a>` (statically checked:
      plist parses, systemd units pass `systemd-analyze verify` even under a path with spaces, both XML files parse and the
      pre-sleep XML is UTF-16 as declared).
- [ ] The pre-sleep hook runs once for real (section 2) and caffeinate / systemd-inhibit / SetThreadExecutionState keeps the
      machine awake through the posting window (`sleep_guard status` "supported": true).
- [ ] A real Postiz create for each connected platform (one post each, after his yes), then `postiz_publish.py health`.
- [ ] Code updates: `git pull` while the hourly tick runs is safe (the files that commit changed are never reverted), but
      never edit repo files by hand while a tick runs: an agent run reverts any code change that is not a git command.
- [ ] Never copy files into `accounts/<a>/<platform>/inputs/` or `media/` by hand while a tick runs: a new file there that no
      owner command signed is moved to `quarantine/` (CUE's To do says so); use `li_handin.py add`, `guest_intake.py` or
      the Drive inbox.
- [ ] The host (when he is not the owner) runs `li_host_yes.py set-pin` himself; every host yes is signed with a key his
      PIN derives. After this update, a PIN set before it must be set once more (CUE's To do says "no signing key").
- [ ] The approval ledger's key is made at the first owner decision in `~/.config/smm/ledger/<account>.key` (0600, outside
      the repo; agents cannot read it. CUE's Claude Code session CAN read it, as can any process of your user, until the
      separate OS user below is in place: that is why every grant also needs the owner's PIN signature). Back up the WHOLE folder `~/.config/smm/ledger/` (the key and
      the `<account>-<id>.<platform>.<ledger>.tip` anchors) with the machine's other secrets. Every signed ledger is a hash
      chain (round 2): a lost key, a deleted anchor, a ledger cut back or put back from an older copy BLOCKS every decision
      of that account (CUE's To do starts with "STOP: owner decisions are BLOCKED") until the owner, in his own terminal:
      checks the file and runs `python3 -m smm.approve --account <a> ledger-confirm` (type CONFIRM), or after a lost key
      with no backup `... ledger-new-key` (type NEW KEY; every earlier decision is then asked again). `ledger-status`
      shows the state. Moving the repo or the account folder to another path or machine needs one `ledger-confirm`.
      Upgrading from the round-1 signed rows: those rows count as no decision; re-approve what is waiting.
      Reseal rows written before round 9 (`notice:<row>:<mac>`) still answer their problem; compaction keeps every row
      up to the last such reseal in place so that reference stays exact (round 10). No step is needed.
- [ ] **REQUIRED before unattended production use (round 6): until the separate OS user below is set up, a CUE or agent
      session running as the owner's user can roll back the FULL state (the ledger, its tip and its high-water seal
      together, to an older genuine copy) and undo the owner's "no" WITHOUT detection.** Local files alone cannot prove
      they are fresh. What is detected meanwhile (owner mode; in migration mode a deleted seal is not detected): a
      missing or foreign seal (STOP until `smm.approve reseal` with the PIN: a seal that fits can be written by any
      process holding the ledger key, so after a recorded seal problem only a reseal row with the owner's signature
      clears the STOP; this stops a process of your user from clearing it, not from putting back a whole older copy),
      a cut-back ledger, a replayed or forged signature, an extra key, a decision appended again after compaction
      archived its item (round 10: a tombstone row and the seal keep the item), a carry row that revives or stretches a
      yes (round 10: a yes ends by its own signed row's limit); and every daily update and pack list shows
      each ledger's row number, tip and seal fingerprints so the owner can see them jump backwards. `install --check`
      and `setup_tools --account <a>` print WARNING SHARED_OS_USER until the check PROVES the separate user (round 7):
      `SMM_RUNNER_USER` names an existing other user, that user owns its `~/.config/smm/ledger/` and every account's
      `board/` folder and ledgers, and the current (CUE) user can write none of them. The variable alone clears nothing.
      On Windows the check cannot read owners: the warning stays; check the scheduled task's account by hand.
- [ ] **Separate OS user for the runner (round 4, the real fix; not built yet, an install-time step):** CUE's Claude Code
      session and the agents run as the owner's own user, so they can rewrite any file that user owns (ledgers, anchors,
      the high-water marks, the owner key file). Create a system user (for example `smm-runner`, no login shell), give it
      the repo checkout's `accounts/` tree, `~smm-runner/.config/smm/` (ledger key, anchors, owner public key) and
      `~smm-runner/.smm/`, and run the scheduler unit (launchd LaunchDaemon with UserName, systemd `User=`, a Windows
      scheduled task under that account) and every sender as that user. The owner's user keeps read-only access to the
      reports; `smm.approve sign` / `owner-pin` / `owner-confirm` run through `sudo -u smm-runner` (his PIN is still
      typed by him). CUE (the owner's user) still has to RECORD the owner's chat words: give it a request spool it can
      write (for example `/var/spool/smm/<account>/requests/`, owner-writable, smm-runner-readable) that the runner
      imports as REQUESTS (never as grants), or one narrow sudo rule for the request commands only
      (`smm.approve ... yes|no|edit|undo|relist`, `smm.cue decide|done`); never a general `sudo -u smm-runner`. Files
      that stay owner-writable: the spool, PROFILE.md, the input folders; everything else is smm-runner's. Until this is done, same-user tampering is LIMITED by the round-3/4 mitigations (owner-signed grants
      with per-item sequence numbers, the newest-'no' rule, high-water marks that hold and report a PARTIAL rollback (not a
      full one: see above), an
      authenticated owner key list, loud OWNER KEY CHANGED / re-anchor lines) but NOT fully removed.
      Also limited, not removed, until then: a process of your user can mint a runner token in-process and pass the
      sender guard (sendguard is defense in depth; in owner mode it still cannot send without an owner-signed yes, and
      every yes is checked against the owner signature whenever it is used, whatever the speed checkpoint, the clock or
      `--now` say (round 8): an unsigned or badly signed row never counts; it is held and reported).
- [ ] **Time overrides are for fake/test mode only (round 8).** `--now` (runner, `smm.cue`, `smm.approve`, questions,
      postiz_publish, YT tools) far from the real clock is refused (exit 2, `clock_override` in Problems) unless
      SMM_OFFLINE=1, a `--fake` tick or SMM_TEST_CLOCK=1 (the test suites); SMM_NOW is ignored outside them. Even there
      no request leaves the machine (only a loopback test server). Limit: a same-user process can set those variables
      and reach a Postiz on localhost; it can then only revive a yes the owner himself signed (an unsigned one never
      counts). The separate OS user removes this too.
- [ ] Note (round 5 C5-7): after a PIN reset, "nothing is sent until owner-confirm" stops MISTAKES, not an attacker: a
      process of your user that writes the key file can add its own reset key and confirm it itself; only the 7-day
      OWNER KEY CHANGED line remains. The separate OS user above is the real fix.
- [ ] The OWNER PIN (round 3/4; 14+ characters, a passphrase): the owner sets it in his own terminal, `python3 -m smm.approve --account <a> owner-pin`, before
      the first real approval. Grants (post/reply/plan yes, resend, guest/Collab permission) then need his signature:
      CUE records his chat words as requests; he confirms them with `python3 -m smm.approve --account <a> sign`
      (or types the PIN when he runs `smm.approve yes ...` himself). Migration: an account with no owner key works as
      before and its To do says "Owner PIN not set"; once set, earlier unsigned yeses no longer count (re-approve what
      waits). Back up `~/.config/smm/owner/` with the ledger folder; a deleted owner key BLOCKS decisions (STOP). A PIN
      changed with the old one keeps the approvals signed before the change valid (guest/Collab grants and resends must
      be signed again: those ledgers accept only the current key); a reset without it is shown in To do for 14 days.
      Upgrading from round 2: ledger rows now sign the ledger's identity too; rows written before count as no decision.
- [ ] The host's PIN (round 2): 10+ characters with a letter and a digit or symbol; new verifiers use scrypt N=2^17. A PIN
      set before this update keeps working; setting it again (`set-pin`, the old PIN asked) upgrades it.
- [ ] Windows: the senders' parent-process check (no sender under a Claude Code process) needs /proc or `ps`; on Windows
      only the environment checks apply. The signed yes in the ledger is still required for every send.
- [ ] Optional cloud task: add `SMM_LEDGER_KEY` (the contents of that key file) and, for
      LinkedIn, `LI_*` / `LINKEDIN_CLIENT_*` / `LI_HOST_PIN_PUBKEY` to the task's environment: without the same ledger key
      the cloud's approvals are unsigned on the PC (no decision). The host's own yes cannot be given in the cloud task.
      The cloud task has no owner-only folder that survives a run, so there a cut-back ledger is only caught within one
      run (replayed, forged and out-of-order rows are still no decision): prefer the owner's PC (D-24).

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
