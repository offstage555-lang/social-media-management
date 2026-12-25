---
name: mm-inputs
description: Use at the start of every session and whenever the owner gives any input (file, link, reference, fact about the business, preference, or a change of strategy). Keeps every input in the INPUT MASTER SHEET and the INPUT folder in Drive through scripts/input_master.py.
---

# mm-inputs: one home for every owner input

The INPUT MASTER SHEET is the account's single source of truth for what the owner has told us.
Nothing the owner says should live only in a chat. Nothing is compulsory: work with what is there,
and ask only for what a task really needs.

## At the start of a session
1. `python3 01_Main_Manager/scripts/input_master.py --account <a> pull` (reads everything in one call, saves `accounts/<acct>/cache/input_master.json`).
2. Read the cache, not the chat history, for: Account Brief, current Strategy, new inputs, open questions.
3. Mark inputs you have read: `input_master.py --account <a> mark --id <ID> --status "Read by AI" --notes "<one line: what it tells us>"`.

## When the owner gives something in chat
| Owner gives | Command |
|---|---|
| A file (photo, audio, video up to 35 MB) | `add --file PATH --why "<their words>" [--category ... --use-for ...]` |
| A bigger video | ask them to drop it in the INPUT folder; the sync picks it up in 5 minutes |
| A link (post, reel, site, Pinterest) | `add --url URL --why "<their words>"` (category "Idea or inspiration" if they like it). It is NOT a reference yet: see "Ideas and References" below |
| A link they only ask about ("what is this?", "is this useful?") | answer the question; do not save it anywhere unless they say so |
| A fact about the business, audience, goals, style, capacity | `brief --field "<field name from the Account Brief>" --answer "<their words>"` |
| A decision or a change of mind ("no ads" -> "ads are fine now") | `strategy --topic "<topic>" --decision "<new decision>" --reason "<why, in their words>"` (the old decision is logged automatically) |
| A competitor | `competitor --handle @x --link URL --why "..."` |
| A loose note | `add --text "<note>" --title "<short title>"` |

Write the owner's own words. Do not add your interpretation as if they said it; put your reading in `--notes`.

## Rulebook: every owner rule becomes a clause
The Rulebook tab is the owner's law for this account. Read every Active clause after `pull`, before you plan or act.
Whenever the owner states a rule, preference, limit or "it should be like this" in chat:
1. Turn it into one clear clause (one rule per clause, the owner's meaning, plain words).
2. Tell the owner in the same reply, before or as you write it, exactly:
   `Rulebook mein likh raha hoon - C-nn (<Area>): <rule>`
3. Write it in BOTH layers: the one-line pointer with `input_master.py rule --area "<Area>" --rule "<one line>" --why "<owner's intent>"`, and the full clause for agents in `02_Common_Teams/core_rules/OWNER_RULEBOOK.md` (see mm-owner-voice).
4. If it changes an existing clause, write a new clause with `--replaces C-xx` (the old one is marked Replaced, never deleted) and say so: `C-xx badal raha hoon -> C-nn`.
5. If a new rule conflicts with another clause or a platform rule, say so and ask which wins before writing.
Areas used so far: Role, Inputs, Ideas, Growth, Approvals, Cost, Storage, Security, Brand, Rulebook.

## Fixed lists: Competitors and Content Sources
- **Competitors** is a standing list. Once an account is on it, it stays until the owner removes it. Add with `competitor`. Watch them for what works, never copy their words, catchphrases or designs.
- **Content Sources** is the standing list of places where agents look for ideas: accounts, channels, Pinterest boards, LinkedIn pages, sites. Add with `source --source "<name>" --link URL --what "<what we take: format, hooks, topics, design>"`. Agents look here (and at Competitors) first; anything found elsewhere must say where in "Found in".

## Ideas and References (the approval rule)
**References holds only ideas the owner has approved.** Nothing goes there directly: not a link the owner shared, not something an agent liked, not a competitor post.

The only path:
1. An agent finds a post, reel, carousel, design or format (Instagram, Pinterest, LinkedIn, YouTube, anywhere) that we could make our own version of.
2. It proposes it with `propose`. Every proposal must answer three things, in plain words:
   - `--what`  what the original is (format, hook, length, look), and the link.
   - `--how`   how we would make OUR version: topic from our account, our footage or podcast clip, our brand kit, what changes. Never a copy.
   - `--why`   why it should work for our audience and goal, with evidence (its numbers, a pattern seen in several sources, our own past results).
   Also give `--creator`, `--platform`, `--found-in` (Competitor / Content source / Owner input / Trend search) and `--format`.
3. Show it to the owner in chat in the same three parts (what, how we make ours, why), with the link, and wait.
4. Record the answer with `decide --id IDEA-000n --status ...`:
   - "Approved" (yes, kar sakte hain): the sync copies it to References. Only now is it a reference.
   - "Changes asked": note what they want in `--comment`, revise the proposal, ask again.
   - "Rejected": note why in `--comment`, and learn from it (do not propose the same thing again).
   The owner can also change the Status in the sheet; the result is the same.
5. When creating content, take style and format cues only from References (approved), the brand kit and the Account Brief. Pending, rejected or unapproved items are never used as a model.

## When you need something
1. Check the cache first. Never ask for what is already in the sheet.
2. Ask in chat, one question at a time, and log it: `ask --question "..." --why "what it unlocks"`.
3. When answered, save the answer where it belongs (`brief` / `strategy` / `add`) and close it:
   `answer --qid Q-000n --answer "..." --saved-to "Account Brief: <field>"`.
4. If the owner does not know, choose a sensible default yourself, say so, and log it as
   `strategy --topic ... --decision ... --by "AI (approved)"` only after the owner agrees.

## Rules
- Never write passwords, tokens, API keys, card numbers or followers' personal data (DMs, phone numbers) to the sheet or the folder.
- Never delete rows. To drop an input set its status to `Ignore`.
- Strategy rows always change through `strategy` (or the owner editing the sheet), so the Strategy Log stays complete.
- The current Strategy tab overrides older chat instructions. If the two conflict, follow the sheet and mention it.
