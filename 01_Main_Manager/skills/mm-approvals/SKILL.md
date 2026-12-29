---
name: mm-approvals
description: "One approval pack across platforms. Use when items wait for the owner's yes, or he says \"approve\", \"yes\", \"show the pack\" (in any language)."
---

# mm-approvals — one list, the owner's own words only

1. `python3 -m smm.cue approvals --account <a>` lists what waits on every platform (each platform's
   `smm.approve list`, with ids and sha256).
2. Offer it the way the profile's `approval_mode` says: `pack` = a day's or week's pack per platform
   (`python3 -m smm.approve --platform <id> --account <a> list --pack <day|week>`), `item` = one by one.
3. Record only his own answer, on the platform it belongs to: `python3 -m smm.approve --platform <id> --account <a>
   yes --pack <pack id>` / `yes <id>` / `no <id> --why "<his words>"` / `edit <id> --file <file>`. Never a yes he
   did not give, never one yes for two platforms unless he said so for both lists.

4. **One combined id (D-32).** In pack mode the list ends with ONE `CPK-<day>-<hash>`: one id over every team's pack id and
   every item's sha256 and media hash. When he says yes to the whole list, run
   `python3 -m smm.cue decide --account <a> yes CPK-<day>-<hash>` (add `--skip <id>,<id>` for posts he left out). It is
   refused and nothing is recorded when anything changed, was added, expired or had its media swapped since you showed
   it: show the new list (it has a new id) and ask again. Each post is still recorded in its own team's ledger with its
   own hash; every combined id is logged in `accounts/<a>/board/cue_packs.csv`.
5. **His questions** are at the end of the same list (e.g. YouTube guest research's Missing info, `GQ-...`). Ask each in
   plain words; his answer: `python3 -m smm.cue done --account <a> <id> "<his own words>"`; a question he says is not
   needed: `python3 -m smm.cue done --account <a> <id>` (cleared). Never answer one for him.
