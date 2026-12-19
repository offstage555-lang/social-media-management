# Stories Report — IG-14 — 2026-12-17
<!-- receivers: IG-25, IG-18 -->

<!-- numbers:start sha256=da5dc6fc95999ac3 -->
Source: data/IG_stories.csv (IG-09 reads live stories every router run). 'Read h before end' shows how close to expiry the last read was; > 2 h means the final numbers are lower than real.

| Posted (UTC) | Story | Reach | Views | Replies | Taps forward | Exits | Exits per 100 views | Read h before end |
|---|---|---|---|---|---|---|---|---|
| 2026-12-16 11:14 | https://www.instagram.com/stories/x/s0/ | 60 | 80 | 0 | 30 | 5 | 6% | 1.0 |
| 2026-12-15 11:14 | https://www.instagram.com/stories/x/s1/ | 70 | 90 | 1 | 29 | 6 | 7% | 1.0 |
| 2026-12-14 11:14 | https://www.instagram.com/stories/x/s2/ | 80 | 100 | 2 | 28 | 7 | 7% | 1.0 |

### Data gaps (from IG-09, last 7 days)
| When (UTC) | Kind | Item | Reason |
|---|---|---|---|
| 2026-12-17T11:14 | story | https://www.instagram.com/stories/x/s9/ | story expired before the final read: last read 9.0 h before it ended; no run between 22:10 and 07:10 UTC (computer off/asleep) |
<!-- numbers:end -->

## Findings
- Our best reel had the most views and 27.3 sends per 1,000 reach.
- Exits per 100 views stay low; replies are rare.
- One story expired before its final read (see data gaps), so its numbers are low.

## Why (evidence)
- The question sticker story got the only replies.

## Data gaps
- One story expired before its final read (computer off 22:10–07:10 UTC): its views are lower than real.

## For IG-25
- Use one question sticker per day.

## For IG-18
- Stories are not yet a growth lever; keep tracking.

## Counter-point / risk
- Few posts so far; one week can mislead.

## Next step
- Re-check at the next snapshot.
