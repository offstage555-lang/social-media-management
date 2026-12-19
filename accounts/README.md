# accounts

Real account data lives here on the owner's machine (or in the account's private state repo), never in git:

```
accounts/<account>/.env            secrets (filled with 01_Main_Manager/setup/set_secret.py)
accounts/<account>/PROFILE.md      account facts (form: 03_Instagram/accounts/_template/PROFILE.md)
accounts/<account>/instagram/      Instagram data, research, drafts, board, reports
accounts/<account>/youtube/        (later) YouTube team data
```

Everything in this folder except this README is ignored by git.
