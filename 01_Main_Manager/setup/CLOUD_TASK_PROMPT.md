# Claude Code cloud scheduled task: OPTIONAL (D-24; was the main target under D-22)

**Since D-24 (25 Dec 2026) the main deploy target is the owner's own PC** (`INSTALL_GUIDE.md` section 0.0): no 24-hour
server; the hourly run, Postiz (Docker) and the Tailscale Funnel run on the PC while it is on. This cloud task is kept as an
option. It **also needs the PC on**: Postiz lives on the PC and is reached through its Funnel https URL; with the PC off the
task's sends wait (a Postiz outage is a wait, never a failure) and nothing posts.

When used: a Claude Code scheduled task runs the hourly tick. A cloud session is cloned fresh for every run and deleted after
it, so: state goes to the account's **private** state repo, secrets come from the task's **environment variables**, media come
from Google Drive through the Drive API (or rclone), and Postiz is reached by its https URL (the PC's Funnel address).
Full steps (Postiz server, state repo, Drive service account, environment variables, network allowlist):
`INSTALL_GUIDE.md`, section 0.1. Run only one runner per account: turn off any local timer
(`cd 03_Instagram && python3 -m smm.host --remove <ACCOUNT>`) when the cloud task is on.

Create the task: hourly at minute 2; repositories: this repo (read) and `<STATE_REPO>` (push); environment: the secrets
listed in INSTALL_GUIDE.md section 5 (names only there; values only in the task settings, never in this prompt).

## Prompt (replace <ACCOUNT> and <STATE_REPO>)

```
Hourly run for account <ACCOUNT>. Run only these commands, in order, from the repo root; stop at the first failure and
report it. Never print an environment variable's value.
1. git clone <STATE_REPO> accounts/<ACCOUNT>   (first, before the install creates the folder; if
   accounts/<ACCOUNT>/.git exists instead: python3 01_Main_Manager/setup/state_sync.py --account <ACCOUNT> pull)
2. python3 install.py <ACCOUNT> --yes --no-timer --extras youtube
   (Drive API + YouTube only, fast; add ",media" for transcripts, frames and loudness in the cloud: about 1-2 GB a session)
3. cd 03_Instagram && ../.venv/bin/python -m smm.runner tick --account <ACCOUNT>
   (the runner writes accounts/<ACCOUNT>/.env from this task's environment itself, and fetches Drive media with drive-fetch)
4. cd .. && python3 01_Main_Manager/setup/state_sync.py --account <ACCOUNT> push
5. cd 03_Instagram && ../.venv/bin/python -m smm.runner report --account <ACCOUNT>
Never post, send, reply or publish anything yourself; only the runner's publisher sends, and only approved versions.
Report in 3 lines: jobs done, items waiting for the owner (with IDs), alerts (the report's Problems part).
```

Notes
- The weekly token refresh cannot rewrite this task's environment: the report's "put a new value into the cloud task's environment"
  line tells the owner to copy the new token (`set_secret.py --account <ACCOUNT> --show-cloud-update`). A Page or Business
  System User token never expires and avoids that.
- Comment/DM drafts and the collected text are personal data and are not pushed to the state repo unless the owner sets
  `SMM_STATE_SYNC_COMMUNITY=1` in the task's environment (private repo only). Without it, comment and DM replies do not
  work on the cloud target (the drafts are not kept between runs); posting, research, plans and reports do.
- Transcription in the cloud downloads the Whisper model each session; a server or the Mac does it once. If episodes are
  transcribed elsewhere, leave `media` out.
- `pip` downloads need `pypi.org` and `files.pythonhosted.org` in the network allowlist (first run of each session).
- Media in the cloud: every session starts empty, so `drive-fetch` downloads the INPUT files changed in the last 14 days
  again each hour (job `drive-fetch`, `--max-age-days 14`). Keep only current media in `02_EDITED` (move published files to an
  archive folder), or use a server for heavy video volume: a session that downloads several GB an hour is slow.
- Two writers at once (this task and a CUE chat session) do not lose rows: `state_sync.py` keeps a `.gitattributes`
  (`*.csv merge=union`, `*.json merge=smm-json`, a key-wise merge), retries a refused push 3 times, and on a final failure
  exits 1 and writes `board/sync_conflict.json` (a Problems line in the report). Before every Postiz create the sender also
  looks for the same post in Postiz, so a lost log row never sends a post twice (H1, H2).
- The cloud session installs only what its extras ask for (`--extras youtube`): the media tools of `team/tools.json`
  (Whisper, OpenCV, Playwright ...) show as `n/a` there unless `media` is in `--extras` (M1).
- Inbox paths in `config.json` are stored relative to the account (`cache/drive/edited_inbox`), so every new checkout path
  finds them (M4).
- CUE chat sessions in the cloud (the owner's yes/no/edit, pause, cancel): the session starts empty too. First
  `git clone <STATE_REPO> accounts/<ACCOUNT>` (or `state_sync.py ... pull`), then `cd 03_Instagram && python3 -m smm.cloud prepare
  --account <ACCOUNT>` (writes `.env` from the environment and fetches the Drive media, so `smm.approve` can hash the media
  and `postiz_publish.py cancel` has its key), then the owner's commands, then `state_sync.py ... push`. Without the push
  the next hourly session never sees his decision.
