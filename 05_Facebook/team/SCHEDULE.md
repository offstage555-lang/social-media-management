# Facebook schedule (generated from team/jobs.json; times in the account's timezone)

Every job runs from the hourly tick (`python3 -m smm.cue tick --account <a>`, one shared AI budget with Instagram and YouTube).

| Job | Kind | Agent | When | Needs | Skills |
| --- | --- | --- | --- | --- | --- |
| collect-facts | py | python | daily 06:45, 18:45 | FB_TOKEN | fb-27-metrics-collector |
| publish-due | py | python | every 1 h | POSTIZ, POSTIZ_SENDER | fb-22-publishing |
| api-publish | py | python | every 1 h | API_SENDER, FB_TOKEN | fb-22-publishing |
| collab-invite | py | python | every 1 h | FB_TOKEN, COLLAB_DUE | fb-12-collab-partners, fb-22-publishing |
| community-collect | py | python | every 1 h | FB_TOKEN | fb-24-comment-response, fb-25-messenger-response |
| community-send | py | python | every 1 h | FB_TOKEN, APPROVED_REPLIES | fb-24-comment-response, fb-25-messenger-response |
| transcribe | py | python | every 1 h | VIDEO_INBOX | fb-13-clip-picker |
| cover-frames | py | python | every 3 h | EDITED_INBOX | fb-19-cover-brief, fb-18-image-cards |
| token-check | py | python | every 168 h | FB_TOKEN | - |
| first-audit | ai | fb-auditor | first run | - | fb-07-page-audit |
| workflow-build | ai | fb-manager | first run | - | fb-00-team-management |
| audit-90 | ai | fb-auditor | every 90 days | - | fb-07-page-audit |
| research-weekly | ai | fb-researcher | Mon 09:15 + first run | - | fb-01-trend-scout, fb-03-hook-research, fb-05-competitor-research, fb-06-audience-questions, fb-11-timing |
| keyword-monthly | ai | fb-researcher | Mon 10:45 (first Monday) | - | fb-04-keyword-search |
| platform-check | ai | fb-researcher | Mon 11:15 | - | fb-02-news-scout |
| page-health | ai | fb-analyst | Mon 12:15 | FB_DATA | fb-30-page-health |
| research-brief | ai | fb-manager | Mon 14:15 | - | fb-00-team-management |
| upskill | ai | fb-manager | Mon 15:15 | - | fb-00-team-management, fb-31-upskill-feedback |
| clips | ai | fb-clip-finder | new transcript | - | fb-13-clip-picker, fb-09-crosspost-plan, fb-03-hook-research |
| weekly-plan | ai | fb-manager | Sun 10:15 + first run | - | fb-08-content-strategy, fb-09-crosspost-plan, fb-10-content-planning, fb-11-timing |
| plan-review | ai | fb-auditor | Sun 12:15 + first run | - | fb-07-page-audit |
| pillars-monthly | ai | fb-manager | Sun 14:15 (last Sunday) | - | fb-08-content-strategy |
| scripts | ai | fb-writer | Tue 10:15 + first run | PLAN_APPROVED | fb-15-text-posts, fb-18-image-cards, fb-20-stories, fb-03-hook-research |
| draft-review | ai | fb-auditor | Tue 12:15 + first run | - | fb-07-page-audit |
| cover-briefs | ai | fb-writer | daily 13:15 | NEW_FRAMES | fb-19-cover-brief, fb-18-image-cards |
| packaging | ai | fb-writer | daily 14:15 | PACK_INPUT | fb-14-reel-captions, fb-15-text-posts, fb-16-long-video-posts, fb-17-seo-alt-text, fb-20-stories, fb-21-media-format-check |
| pack | ai | fb-manager | daily 16:15 | - | fb-00-team-management |
| crisis-check | ai | fb-community | every 1 h | CRISIS | fb-24-comment-response |
| comments | ai | fb-community | daily 11:15, 19:15 | NEW_COMMENTS, TEMPLATES | fb-24-comment-response, fb-26-lead-tagging, fb-06-audience-questions |
| messenger | ai | fb-community | daily 11:15, 15:15, 19:15 | NEW_DMS, TEMPLATES, MESSENGER | fb-25-messenger-response, fb-26-lead-tagging |
| daily-update | ai | fb-manager | daily 20:45 | - | fb-00-team-management, fb-23-post-check |
| reels-performance | ai | fb-analyst | Thu 13:15 | REELS_7D | fb-28-reels-performance |
| growth-weekly | ai | fb-analyst | Fri 10:15 | FB_DATA | fb-29-growth-weekly |
| review-28 | ai | fb-analyst | every 28 days | FB_DATA | fb-29-growth-weekly, fb-28-reels-performance |
