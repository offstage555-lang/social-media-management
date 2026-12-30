"""The Postiz LinkedIn providers' settings (platform.json hook "postiz_settings"; D-20, D-37, LD-01).

Two Postiz providers, one team (postiz.providers in platform.json): `linkedin` posts as the host's personal profile
(member author) and `linkedin-page` as the company Page (organization author). channel_key() picks the post's own
channel from its 'Author:' line: a HOST post never goes to the Page channel and a PAGE post never to the host's; a
missing channel is a NEED, never a fallback (accounts/<a>/postiz.json channels.linkedin / channels.linkedin-page).

Postiz's LinkedinDto (gitroomhq/postiz-app libraries/nestjs-libraries/src/dtos/posts/providers-settings/linkedin.dto.ts,
commit 98ecd96, read 29 Dec 2026): post_as_images_carousel (boolean: Postiz turns the images into a PDF carousel) and
carousel_name (that document's title). The providers (linkedin.provider.ts / linkedin.page.provider.ts, same commit) post
with Linkedin-Version 202611: text, one image or several, one video, one PDF document, a link card; the value list's
second item is a comment by the SAME account (our one optional first comment). They have no polls, no captions file, no
video thumbnail and no newsletter: those never reach Postiz (post_check.route sends them by the API fallback or by
hand). Postiz extras we never use (pod-like, LC-06): "Auto Repost Posts", "Auto plug post", "Add comments by a different
account", "Add Re-posters": nothing in our settings turns them on, and LF-14 tells the owner to leave them off in Postiz.
"""
from __future__ import annotations

BLOCKED_SETTINGS = ("autoRepost", "auto_repost", "autoPlug", "auto_plug", "repost", "reposters", "comments_other_account")


def channel_key(prep: dict) -> str:
    a = ((prep.get("platform_fields") or {}).get("author") or "").lower()
    if a == "page":
        return "linkedin-page"
    if a == "host":
        return "linkedin"
    return "linkedin-unknown-author"         # never a real channel: the sender stops with NEED (fail closed)


def extra_media(text: str) -> list[str]:
    return []


def settings(prep: dict, media: list[dict]) -> tuple[dict, list[dict]]:
    y = prep.get("platform_fields") or {}
    s: dict = {"__type": channel_key(prep), "post_as_images_carousel": False}
    if y.get("kind") == "document" and y.get("title"):
        s["carousel_name"] = y["title"][:100]
    for k in BLOCKED_SETTINGS:
        s.pop(k, None)
    return s, [{"id": m["id"], "path": m["path"]} for m in media]


def caption(prep: dict) -> str:
    return (prep.get("platform_fields") or {}).get("description", "")


def thread(prep: dict) -> list[str]:
    """The one optional first comment, by the same author (LP-13); never a link (post_check)."""
    fc = (prep.get("platform_fields") or {}).get("first_comment", "")
    return [fc] if fc else []


def after_send(li, prep: dict, now) -> None:
    return None
