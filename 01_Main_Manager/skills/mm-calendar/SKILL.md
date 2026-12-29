---
name: mm-calendar
description: "One calendar across platforms. Use when the owner asks \"when does it post\", \"calendar\", \"what goes out this week\" (in any language)."
---

# mm-calendar — what goes out when

1. `python3 -m smm.cue calendar --account <a> --days 7`: every scheduled post per day and platform, in the
   account's timezone (from the profile).
2. `python3 -m smm.cue budget --account <a>`: AI runs used today per platform and what is left of the shared budget.
3. Tell him in 3-5 lines: today, tomorrow, the rest of the week; flag a day with nothing scheduled.
