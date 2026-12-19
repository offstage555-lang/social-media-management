# Spike Report — IG-12 — 2026-12-17
<!-- receivers: IG-18, IG-19 -->

<!-- numbers:start sha256=fd35d43e47af9f0b -->
Source: data/IG_metrics.csv (IG-09), S24 on-time rows pulled in the last 26 h, compared with the S24 baseline of the same format (needs 10+ posts). (edited)

| Published | Format | Post | Metric | Value/1k | Baseline/1k | Index | Direction |
|---|---|---|---|---|---|---|---|
| 2026-12-05 | reel | https://www.instagram.com/reel/r3/ | Sends/1k | 30.0 | 10.0 | 3.00 | up |
| 2026-12-14 | reel | https://www.instagram.com/reel/r11/ | Sends/1k | 40.0 | 10.0 | 4.00 | up |

### Account, last days
| Date | Followers | Reach | Profile views |
|---|---|---|---|
| 2026-12-01 | 86 | 100 | 5 |
| 2026-12-02 | 87 | 110 | 5 |
| 2026-12-03 | 88 | 120 | 5 |

### Data gaps (from IG-09, last 2 days)
| When (UTC) | Kind | Item | Reason |
|---|---|---|---|
| 2026-12-17T11:14 | story | https://www.instagram.com/stories/x/s9/ | story expired before the final read: last read 9.0 h before it ended; no run between 22:10 and 07:10 UTC (computer off/asleep) |
<!-- numbers:end -->

## Findings
- Our best reel had the most views and 27.3 sends per 1,000 reach.
- One reel at S24 is far above its baseline on sends (30.0 vs 10.0 per 1,000 reach).

## Why (evidence)
- It was shared into two industry groups the same morning (comments mention the group).

## Data gaps
- One story expired before its final read (computer off 22:10–07:10 UTC): its views are lower than real.

## For IG-18
- Mark this week as an outlier in the trend line.

## For IG-19
- Repeatable only if we seed posts into those groups; test once.

## Counter-point / risk
- Few posts so far; one week can mislead.

## Next step
- Re-check at the next snapshot.
