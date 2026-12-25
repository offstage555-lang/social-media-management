# Claude Code cloud scheduled task: the main deploy target (D-22)

The hourly run lives in a Claude Code scheduled task. A cloud session is cloned fresh for every run and deleted after it,
so: state goes to the account's **private** state repo, secrets come from the task's **environment variables**, media come
from Google Drive through the Drive API (or rclone), and Postiz runs on a server or VPS and is reached by its https URL.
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
Report in 3 lines: jobs done, items waiting for the owner (with IDs), alerts (the report's Dikkat part).
```

Notes
- The weekly token refresh cannot rewrite this task's environment: the report's "cloud task ke environment mein naya value"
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
- CUE chat sessions in the cloud (the owner's yes/no/edit, pause, cancel): the session starts empty too. First
  `git clone <STATE_REPO> accounts/<ACCOUNT>` (or `state_sync.py ... pull`), then `cd 03_Instagram && python3 -m smm.cloud prepare
  --account <ACCOUNT>` (writes `.env` from the environment and fetches the Drive media, so `smm.approve` can hash the media
  and `postiz_publish.py cancel` has its key), then the owner's commands, then `state_sync.py ... push`. Without the push
  the next hourly session never sees his decision.
