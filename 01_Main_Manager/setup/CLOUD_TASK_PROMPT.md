# Cloud scheduled task: hourly run with the computer off

Create a scheduled task in Claude, **hourly**. Attach two repositories: this repo (read is enough) and the account's private state repo (push). Store the secrets as the task's credentials (never in the prompt): `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_HOST`, `IG_API_VERSION`, `BUFFER_API_KEY`, `BUFFER_CHANNEL_ID`, `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`. Network allowlist: `graph.facebook.com` or `graph.instagram.com`, `api.buffer.com`, `script.google.com`, `script.googleusercontent.com`, plus the news feed hosts.

Run only one runner per account: turn off any local hourly run when the cloud task is on.

## Prompt (replace <ACCOUNT> and <STATE_REPO>)

```
Hourly run for Instagram account <ACCOUNT>. Use only these commands, in order; stop at the first failure and report it.
1. cd social-media-management/03_Instagram && pip install -e . -q && python3 -m smm.install
2. git clone <STATE_REPO> ../accounts/<ACCOUNT>   (or git -C ../accounts/<ACCOUNT> pull if it exists)
3. Write ../accounts/<ACCOUNT>/.env from this task's credentials. Never print them.
4. python3 -m smm.runner tick --account <ACCOUNT>
5. python3 ../01_Main_Manager/setup/state_sync.py --account <ACCOUNT> push
6. python3 -m smm.runner report --account <ACCOUNT>
Never post, send, reply or publish anything yourself; only the runner's publisher sends, and only approved versions.
Report in 3 lines: jobs done, items waiting for the owner, alerts.
```
