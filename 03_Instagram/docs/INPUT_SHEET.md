# Input Master sheet

One Google Sheet per account. The owner gives inputs there and sees what is happening. The link is stored only in the account's local `.env` (`INPUT_SHEET_URL`, `INPUT_SHEET_TOKEN`), never in this repository. Approvals of posts, plans and replies do not go through the sheet: the owner answers CUE in chat (D-17).

## Rules

- Never write passwords, tokens, API keys or card numbers in the sheet.
- Never put followers' DMs, phone numbers or other personal data in the sheet (leads stay in Meta Business Suite and `leads.csv` on the machine).
- Rows are never deleted. To drop something, set its Status to `Ignore`.
- Only Python (`01_Main_Manager/scripts/input_master.py activity`, called by `smm.runner`) writes rows. Agents write files; Python copies the summary.
- Times are account time.

## Tabs kept from the current sheet

| Tab | Purpose |
| --- | --- |
| Start Here | How to give inputs (folder, chat, sheet) |
| All Inputs | Every video, audio, photo, link or note, with its Drive link |
| Account Brief | Company, audience, goal, voice, rules, capacity, setup status |
| Strategy / Strategy Log | Current decisions; the log keeps old ones |
| Idea Proposals / References | Ideas the agents bring; only approved ones become references |
| Competitors / Content Sources | Fixed lists |
| AI Questions | Questions from CUE, answered here or in chat |
| Rulebook | The owner's rules in one line each |
| Lists | Dropdown values |

The "System Rules" tab described the old 33-agent kit. It is replaced by a short tab that points to `rules/CONSTITUTION.md` and `rules/PLAYBOOK.md`.

## New tabs

### Live Status (one row per job, updated every run)

| Column | Example |
| --- | --- |
| Job ID | `2026-W52-writer-03` |
| Agent | Writer |
| Priority | 3 (weekly pack) |
| Status | queued / running / done / blocked / waiting on owner / paused |
| Started, finished (account time) | `2026-12-21 10:05` |
| Output | Drive link, or `PC: <machine> · accounts/<a>/...` |
| Blocked because | `token expired` |
| Owner action | `Approve post 3` |

### Activity Log (append only)

Time · agent · action (start, hand-off, done, blocked, approved, rejected, error) · file path or link · note.

### Owner To-do

What only the owner can do, newest first: record video N (with the brief link), approve pack, confirm a guest, connect a tool. A row closes when it is done.

### Brand Kit

Logo, fonts, colours (hex), photo style, intro and outro, caption style, words to use and avoid. Each row has a Drive link.

### Milestones

Milestone, target number, due date, current number, on track / at risk / missed, last checked.

### Decisions

Mirror of `docs/DECISIONS.md` for this account, including the "owner insisted" log (constitution C10) and its result a week later.

## Paths

Files live on Drive first. When something must stay on a computer (leads, editor environment, raw footage too large to upload), the path is written as `PC: <computer name> · <full path>`, so anyone can tell which machine holds it.
