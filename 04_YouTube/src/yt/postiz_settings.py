"""The Postiz YouTube provider's settings (platform.json hook "postiz_settings"; D-20).

Postiz's YoutubeSettingsDto (gitroomhq/postiz-app, providers-settings/youtube.settings.dto.ts, read Dec 2026):
  title (2-100 characters, required), type 'public' | 'private' | 'unlisted' (required),
  selfDeclaredMadeForKids 'yes' | 'no', thumbnail (an uploaded Postiz media {id, path}), tags [{value, label}]
  (500 characters in all, +2 for a label with a space).
Postiz sets no publishAt, captions, playlist, Collabs, end screens or paid-promotion flag: those are the API fallback's
extras (tools/yt_upload.py extras) or owner steps in Studio (team/OWNER_IO.md). The post body (`value[0].content`) is
the video description. Postiz publishes at the slot itself, so the video goes up with `type` at that time.
"""
from __future__ import annotations

from yt import post_check


def extra_media(text: str) -> list[str]:
    """Media names to upload to Postiz besides the video: the thumbnail."""
    f = post_check.youtube_fields(text)
    return [f["thumbnail"]] if f["thumbnail"] else []


def settings(prep: dict, media: list[dict]) -> tuple[dict, list[dict]]:
    """(settings, the video media for value[0].image). media = the uploaded files in order: the video, then the
    thumbnail when the post has one (extra_media)."""
    y = prep.get("platform_fields") or {}
    video, thumb = list(media), None
    if y.get("thumbnail") and len(media) >= 2:
        video, thumb = media[:-1], media[-1]
    tags = [{"value": t, "label": t} for t in y.get("tags", [])]
    while tags and post_check.tags_chars([t["label"] for t in tags]) > post_check.TAGS_MAX_CHARS:
        tags.pop()
    s = {"__type": "youtube", "title": (y.get("title") or "")[:post_check.TITLE_MAX], "type": y.get("privacy") or "private",
         "selfDeclaredMadeForKids": "no", "tags": tags}
    if thumb:
        s["thumbnail"] = {"id": thumb["id"], "path": thumb["path"]}
    return s, [{"id": m["id"], "path": m["path"]} for m in video]


def caption(prep: dict) -> str:
    """The text Postiz sends as the video description."""
    return (prep.get("platform_fields") or {}).get("description") or prep.get("caption", "")


def after_send(ig, prep: dict, now) -> None:
    """Postiz uploads through the owner's Google project too (its Web OAuth client), so each one uses the same daily
    videos.insert bucket: count it in board/yt_quota.json (VERIFY_YT B6). Never refuses: Postiz already took it."""
    from yt import api
    q = api.Quota(ig)
    d = q.load(now)
    d["calls"]["videos.insert"] = d["calls"].get("videos.insert", 0) + 1
    d["calls"]["postiz.videos.insert"] = d["calls"].get("postiz.videos.insert", 0) + 1
    if (prep.get("platform_fields") or {}).get("thumbnail"):
        d["units"] = d.get("units", 0) + api.cost("thumbnails.set")
    q.path.parent.mkdir(parents=True, exist_ok=True)
    q.path.write_text(__import__("json").dumps(d, indent=1), encoding="utf-8")
