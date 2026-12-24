# Cloud scheduled task: OPTIONAL fallback (the default is the MacBook, D-15)

The hourly run lives on the owner's MacBook (`DEPLOY.md` step 8). Use this only if the owner asks for runs while the Mac is off,
and turn the Mac's launchd job off first (one runner per account). Caveats:
- **Token:** the task rewrites `.env` from its fixed credentials every hour, so a refreshed Meta token is lost and the token dies
  after about 60 days; update the task's credential by hand after each refresh (CUE's report warns 7 days before).
- **Media:** there is no Drive for Desktop in the cloud, so the video inbox, transcription and the edited inbox do not work there;
  the cloud run is research, drafts and approved replies only.

Create a scheduled task in Claude, **hourly**. Attach two repositories: this repo (read is enough) and the account's private state repo (push). Store the secrets as the task's credentials (never in the prompt): `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_HOST`, `IG_API_VERSION`, `POSTIZ_API_URL`, `POSTIZ_API_KEY`, `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`. Network allowlist: `graph.facebook.com` or `graph.instagram.com`, your Postiz public HTTPS host (D-20; the cloud task can only reach Postiz through its public address, and `accounts/<ACCOUNT>/postiz.json` must be in the state repo), `script.google.com`, `script.googleusercontent.com`, plus the news feed hosts.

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
