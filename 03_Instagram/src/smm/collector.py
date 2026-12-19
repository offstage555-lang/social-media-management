"""Collector: reads Instagram numbers through the official Graph API, read only (constitution C2).

Roadmap phase 2. Planned:
  - account.csv: followers, reach, profile views (daily)
  - posts.csv: per post at 24 h / 72 h / 7 d: reach, views, saves, shares, follows, avg watch time, skip rate
  - competitors.csv: Business Discovery API for public Business/Creator accounts

Token comes from accounts/<account>/.env (IG_ACCESS_TOKEN), never from chat or git.
Check Meta's current Graph API version and metric names before wiring.
"""

SNAPSHOT_HOURS = (24, 72, 168)


def due_snapshots(hours_since_post: float, done: set[int]) -> list[int]:
    """Which snapshots are due now for a post of this age."""
    return [h for h in SNAPSHOT_HOURS if hours_since_post >= h and h not in done]
