"""ONE answer to "is this post (or its media) already taken?" for every sender and every check (V3 R7-2).

A row of any sender's log (board/published.csv, postiz_log.csv, *_api_log.csv) is TAKEN when the post is, or may be,
live or waiting on the platform: queued, published, a send in progress, an answer that was lost (unsure, checking,
held, lost), the owner's own "it is there" (owner_posted), a late publish, or YouTube's audit lock. A dry-run row
counts only for a dry run. Used by approval.sent_media (one media file is one post), publisher.taken_slots, the
Facebook ramp (day_used, ramp start) and link allowance, and the runner's report. Never a second list anywhere.
"""
from __future__ import annotations

TAKEN = ("queue", "published", "sending", "audit_locked", "unsure", "checking", "held", "lost", "owner_posted", "late",
         "owner_resend")         # owner_resend: the version he chose to send once more holds its media (V3 R8-L1)
STATUS_TO_MODE = {"sent": "published"}           # the API senders' logs write 'status' instead of 'mode'


def mode_of(row: dict) -> str:
    return row.get("mode") or STATUS_TO_MODE.get(row.get("status", ""), row.get("status", "")) or ""


def taken(row: dict, dry: bool = False) -> bool:
    m = mode_of(row)
    return m in TAKEN or (dry and m == "dry-run")
