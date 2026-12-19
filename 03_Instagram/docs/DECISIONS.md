# Owner decisions

Answers the owner gave on 19 December 2026. Agents follow these. A new decision that changes one of these is logged here with the old one kept (and in the sheet's Strategy Log).

| ID | Topic | Decision | What the system does |
| --- | --- | --- | --- |
| D-01 | Meta app and permissions | The Meta app already exists. | During setup, CUE asks the owner to connect it (token entered on the owner's machine through the hidden-input setup script, never in chat or the sheet). |
| D-02 | Video in and out | Owner uploads recordings to a Drive folder; the link is given. | Collector watches the Drive upload folder; a new file starts the pack (transcript with free Whisper, then Clip Finder). |
| D-03 | Editing | Owner edits the long video. Short clips are made by the system in the owner's editor environment folder, shared when needed. | IG Manager asks CUE for the editor folder the first time a clip must be cut; clips are cut from timestamps the Clip Finder gives. |
| D-04 | Leads | Leads are labelled inside Meta Business Suite. Ask each user where else to send them. | Community marks leads; setup asks "leads kahan bhejein?" and stores the answer in the sheet (Account Brief: How an enquiry should reach you). |
| D-05 | Cost | No spending. Free tools only. | "Budget" means the Claude usage limit. The queue sizes work to fit it; paid tools are suggested only with a free alternative. |
| D-06 | Emergency stop | If the owner does not respond, the system stops itself. CUE reaches the owner through a bot. | P1 creates `board/PAUSE` at once: publishing and community sending stop, research continues. Only the owner lifts the pause. Waiting approvals expire after 48 h (nothing posts). |
| D-07 | Owner busy | Nothing posts without approval. Background work keeps running on schedule; 3-4 agents may run at once. | Capacity 4. Research, analysis, audits and drafts continue; finished packs wait in the queue. |
| D-08 | Profile work (bio, highlights, stories, lives) | Recommend tools; one tool gets connected; a manual option always stays, and the user can switch any time. | See `docs/TOOLS.md`. Setting: `profile_mode = tool / manual` per account. |
| D-09 | Brand kit and live status | Everything lives in the Input Master Google Sheet and updates live: every task with its path (Drive link, or PC name + local path). Most files on Drive. | See `docs/INPUT_SHEET.md`. Python writes the rows; agents never type into the sheet directly. |
| D-10 | Guest permission | IG Manager asks CUE; CUE asks the owner. | A guest clip or Collab tag waits until the owner confirms the guest said yes. |
| D-11 | 90-day goal | The user gives it in chat or in the sheet. | If the sheet's "Target for the next 3 months" is empty, CUE asks once, proposes a number, and writes the answer to the sheet. |
| D-12 | Updates | All updates go to the Input Master sheet. | Live Status and Activity Log tabs; CUE also sends the daily summary through the bot when connected. |
| D-14 | Posting | The owner only approves. Buffer schedules and posts; the owner never presses publish (19 Dec 2026, confirms old rule C-43). | Publisher puts the approved version in the Buffer queue; at setup the Buffer queue times are set to the calendar slots (IST). Live, highlights and bio stay manual (no API). |
| D-13 | Time zone | IST everywhere. | All schedules, logs and reports in Asia/Kolkata. |
