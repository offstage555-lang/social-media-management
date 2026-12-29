# Changelog (Facebook team)

## 0.1.0 — 29 Dec 2026
- Built from `02_Common_Teams/platform_template/` after the owner's yes to the plan with the recommended defaults (D-34,
  FD-01..FD-07): 7 agents (fb-manager holds all skills, reviews all work, reports only to CUE), 32 skills (FB-00..FB-31),
  34 jobs, tools.json, rules (FC/FP/FF), examples.
- `src/fb`: post_check (line 1 <= 125 characters with the search phrase, words, one question, engagement bait, 0-3 topic
  hashtags, host-name keywords from the profile, gambling and niche tags, the link allowance from the senders' logs, Collab
  consent), media_spec (Reels 3-90 s and vertical, stories 60 s, images), ramp (3 / 6 / up to posts_per_day while views per
  post hold), api (Graph API, Page token, multipart and Reels upload), community (comments and Messenger: FB edges, 24-hour
  window from the last message, one private reply in 7 days), sender (Graph API fallback), collab (invites only with the
  guest's recorded permission), postiz_settings (post_type, title, url, text_format_preset_id, made_with_ai), fb_jobs.
- Tools: fb_collect (Insights without impressions), fb_publish_api, fb_collab, fb_token, community_collect/send,
  transcribe (+ shared clip lists), cover_frames, the checkers, analytics, build_team_docs.
- Engine touches (generic, platform.json-driven): text posts without media, the per-day cap hook and slot offset in the
  publisher, every `*_api_log.csv` in the one-video-one-upload guard, `community_agents`, generic setup probes.
