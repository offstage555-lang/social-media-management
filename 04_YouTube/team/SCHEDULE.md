# YouTube schedule (generated from team/jobs.json; times in the account's timezone)

Every job runs from the hourly tick (`python3 -m smm.cue tick --account <a>`, one shared AI budget with Instagram).

| Job | Kind | Agent | When | Needs | Skills |
| --- | --- | --- | --- | --- | --- |
| collect-facts | py | python | daily 06:30, 18:30 | YT_OAUTH | yt-11-metrics-collector |
| publish-due | py | python | every 1 h | POSTIZ, POSTIZ_SENDER | yt-29-publishing |
| api-upload | py | python | every 1 h | API_SENDER, YT_OAUTH | yt-29-publishing |
| upload-extras | py | python | every 1 h | YT_OAUTH, EXTRAS_DUE | yt-29-publishing, yt-20-series-playlists |
| transcribe | py | python | every 1 h | VIDEO_INBOX | - |
| thumb-frames | py | python | every 3 h | EDITED_INBOX | yt-24-thumbnail-brief |
| token-check | py | python | every 168 h | YT_OAUTH | - |
| first-audit | ai | yt-auditor | first run | - | yt-07-channel-audit |
| workflow-build | ai | yt-manager | first run | - | yt-00-team-management |
| audit-90 | ai | yt-auditor | every 90 days | - | yt-07-channel-audit |
| research-weekly | ai | yt-researcher | Mon 09:30 + first run | - | yt-01-trend-scout, yt-03-hook-research, yt-05-competitor-research, yt-06-audience-questions |
| keyword-monthly | ai | yt-seo | Mon 11:00 (first Monday) | - | yt-04-keyword-research |
| platform-check | ai | yt-researcher | Mon 11:30 | - | yt-02-news-scout |
| competitor-analysis | ai | yt-analyst | Mon 12:30 | - | yt-16-competitor-outliers |
| research-brief | ai | yt-manager | Mon 14:30 | - | yt-00-team-management |
| upskill | ai | yt-manager | Mon 15:30 | - | yt-00-team-management, yt-33-upskill-feedback |
| guest-research | ai | yt-producer | every 1 h | NEW_GUEST | yt-08-guest-research |
| interview-script | ai | yt-producer | every 1 h | INTERVIEW_TODO | yt-09-interview-script, yt-10-host-prep, yt-03-hook-research |
| interview-review | ai | yt-auditor | every 1 h | INTERVIEW_UNREVIEWED | yt-07-channel-audit |
| clips | ai | yt-producer | new transcript | - | yt-22-moment-finder, yt-03-hook-research |
| weekly-plan | ai | yt-manager | Sun 10:30 + first run | - | yt-19-content-strategy, yt-20-series-playlists, yt-21-content-planning |
| plan-review | ai | yt-auditor | Sun 12:30 + first run | - | yt-07-channel-audit |
| pillars-monthly | ai | yt-manager | Sun 14:30 (last Sunday) | - | yt-19-content-strategy |
| scripts | ai | yt-writer | Tue 10:30 + first run | PLAN_APPROVED | yt-23-shorts-scripts, yt-31-community-posts, yt-03-hook-research |
| draft-review | ai | yt-auditor | Tue 12:30 + first run | - | yt-07-channel-audit |
| thumbnails | ai | yt-seo | daily 13:00 | NEW_FRAMES | yt-24-thumbnail-brief |
| packaging | ai | yt-writer | daily 14:30 | NEW_EDITED_MEDIA | yt-25-title-ab, yt-26-description-chapters, yt-27-video-seo, yt-30-comment-response, yt-32-end-screens-cards |
| pack | ai | yt-manager | daily 16:30 | - | yt-00-team-management |
| channel-seo | ai | yt-seo | Mon 16:00 (first Monday) | - | yt-28-channel-seo, yt-20-series-playlists, yt-32-end-screens-cards |
| comments | ai | yt-writer | daily 11:00, 19:00 | NEW_YT_COMMENTS | yt-30-comment-response |
| daily-update | ai | yt-manager | daily 20:30 | - | yt-00-team-management |
| episode-review | ai | yt-analyst | daily 13:30 | EPISODE_DUE | yt-12-retention-analysis, yt-13-ctr-packaging, yt-15-episode-review |
| shorts-check | ai | yt-analyst | Thu 13:00 | SHORTS_7D | yt-14-shorts-performance |
| analysis-weekly | ai | yt-analyst | Fri 10:30 | YT_DATA | yt-12-retention-analysis, yt-13-ctr-packaging, yt-14-shorts-performance, yt-17-audience-analysis |
| growth-report | ai | yt-analyst | Fri 12:30 | YT_DATA | yt-18-growth-tracking |
| monthly-audience | ai | yt-analyst | Mon 13:00 (first Monday) | YT_DATA | yt-17-audience-analysis |
