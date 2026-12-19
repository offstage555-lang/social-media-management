# Cloud scheduled task: hourly hive run while the computer is off (C-63, blueprint §18)

Use this when the user wants agents to keep working with the computer off. It needs setup steps S04 (Instagram), S05 (Input sheet) and S09 (state repo).

## How to set it up (CUE guides the user)

1. In Claude, create a **scheduled task**, hourly (the minimum interval is 1 hour).
2. Add two repositories: the kit repo (read-only is enough) and the account's private `<account>-state` repo (push access).
3. In the task's environment, store the secrets as **API credentials**, not plain variables: `IG_ACCESS_TOKEN`, `IG_USER_ID`, `INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`, and `BUFFER_API_KEY` if publishing.
4. Network allowlist: `graph.facebook.com`, `script.google.com`, `script.googleusercontent.com`, `api.buffer.com`, plus the RSS hosts in `research/rss_sources.txt`.
5. Paste the prompt below. Replace `<ACCOUNT>`.
6. Then turn the computer's own scheduler off (`hive_schedule.py remove`), and record it: CUE runs `setup_wizard.py` after setting `"cloud_task": true` in `SETUP_STATE.json`. Two routers on one state repo would clash.

## Prompt (paste as the task's message)

```
Hourly hive run for account <ACCOUNT>. Work only with these commands, in this order; stop at the first failure and report it.
1. Install the kit: python3 01_Main_Manager/setup/install_from_repo.py --project ~/hive --account <ACCOUNT> --no-python
2. Clone the state repo into ~/hive/accounts/<ACCOUNT> (git clone <state repo URL>).
3. Write ~/hive/accounts/<ACCOUNT>/.env from the environment's API credentials (never print them).
4. cd ~/hive && python3 01_Main_Manager/scripts/input_master.py --account <ACCOUNT> launch
5. python3 03_Instagram/tools/hive.py --account <ACCOUNT> tick
6. python3 01_Main_Manager/setup/state_sync.py --account <ACCOUNT> push
Never post, send, reply or publish anything yourself. Report in 3 lines: runs done, items waiting for the owner, alerts.
```
