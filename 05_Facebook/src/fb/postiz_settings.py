"""The Postiz Facebook provider's settings (platform.json hook "postiz_settings"; D-20, FD-02).

Postiz's FacebookDto (gitroomhq/postiz-app libraries/nestjs-libraries/src/dtos/posts/providers-settings/facebook.dto.ts,
commit 98ecd96, read 29 Dec 2026):
  url (a link preview card, text posts without media only), post_type 'post' | 'story', text_format_preset_id
  (a background for a text-only post of 130 characters or fewer), title (video posts only), made_with_ai (boolean).
The provider (facebook.provider.ts, same commit) posts to the Page only: text and photos through /feed (photos
uploaded unpublished, then attached_media), video through /videos (published at the slot; any length), stories
through /video_stories and /photo_stories. No Groups, no Collab invites, no scheduling inside Facebook: Postiz itself
fires at the slot, so a post is handed over just in time (D-24a) like on the other platforms.
The post body (value[0].content) is the caption with its hashtags (post_check.sender_fields).
"""
from __future__ import annotations


def extra_media(text: str) -> list[str]:
    """Nothing besides the post's own media: a cover is the owner's review copy (Postiz has no Facebook cover field)."""
    return []


def settings(prep: dict, media: list[dict]) -> tuple[dict, list[dict]]:
    y = prep.get("platform_fields") or {}
    s: dict = {"__type": "facebook", "post_type": y.get("post_type") or "post", "made_with_ai": bool(y.get("made_with_ai"))}
    if y.get("kind") == "video" and y.get("title"):
        s["title"] = y["title"][:100]
    if y.get("kind") == "text":
        s["url"] = y.get("link") or ""                     # "" = no card even when the org turned automatic cards on
        if y.get("background"):
            s["text_format_preset_id"] = y["background"]
    return s, [{"id": m["id"], "path": m["path"]} for m in media]


def caption(prep: dict) -> str:
    y = prep.get("platform_fields") or {}
    return y.get("description", "") if y.get("kind") != "story" else ""


def after_send(fb, prep: dict, now) -> None:
    """Nothing to count: Postiz uses the Page token inside Postiz (the Reels API's 30 a day does not apply to /videos)."""
    return None
