---
name: mm-approvals
description: "One approval pack across platforms. Use when items wait for the owner's yes, or he says \"approve\", \"haan\", \"pack dikhao\"."
---

# mm-approvals — one list, the owner's own words only

1. `python3 -m smm.cue approvals --account <a>` lists what waits on every platform (each platform's
   `smm.approve list`, with ids and sha256).
2. Offer it the way the profile's `approval_mode` says: `pack` = a day's or week's pack per platform
   (`python3 -m smm.approve --platform <id> --account <a> list --pack <day|week>`), `item` = one by one.
3. Record only his own answer, on the platform it belongs to: `python3 -m smm.approve --platform <id> --account <a>
   yes --pack <pack id>` / `yes <id>` / `no <id> --why "<his words>"` / `edit <id> --file <file>`. Never a yes he
   did not give, never one yes for two platforms unless he said so for both lists.

4. Packs stay per platform on purpose (each platform has its own ledger and sha256s; D-27): show every platform's pack id together and record one `yes --pack` per platform the owner said yes to.
