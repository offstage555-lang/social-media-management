# LinkedIn schedule (generated from team/jobs.json; times in the account's timezone)

Every job runs from the hourly tick (`python3 -m smm.cue tick --account <a>`, one shared AI budget with Instagram, YouTube and Facebook).

| Job | Kind | Agent | When | Needs | Skills |
| --- | --- | --- | --- | --- | --- |
| collect-facts | py | python | daily 07:05, 19:05 | - | li-29-metrics-collector |
| handin-import | py | python | every 1 h | HANDIN | li-29-metrics-collector, li-26-comment-response, li-28-lead-tagging |
| publish-due | py | python | every 1 h | POSTIZ, POSTIZ_SENDER | li-24-publishing |
| api-publish | py | python | every 1 h | API_SENDER, LI_ANY_TOKEN | li-24-publishing |
| hand-due | py | python | every 1 h | HAND_ROUTE | li-24-publishing, li-18-newsletter |
| community-collect | py | python | every 1 h | LI_ORG | li-26-comment-response |
| community-send | py | python | every 1 h | APPROVED_REPLIES | li-26-comment-response |
| transcribe | py | python | every 1 h | VIDEO_INBOX | li-13-clip-picker |
| cover-frames | py | python | every 3 h | EDITED_INBOX | li-22-cover-brief, li-21-image-doc-briefs |
| token-check | py | python | every 24 h | LI_ANY_TOKEN | - |
| first-audit | ai | li-auditor | first run | - | li-07-profile-page-audit |
| workflow-build | ai | li-manager | first run | - | li-00-team-management |
| audit-90 | ai | li-auditor | every 90 days | - | li-07-profile-page-audit |
| research-weekly | ai | li-researcher | Mon 09:05 + first run | - | li-01-trend-scout, li-03-hook-research, li-05-competitor-research, li-06-audience-questions, li-11-timing |
| keyword-monthly | ai | li-researcher | Mon 10:35 (first Monday) | - | li-04-keyword-search |
| platform-check | ai | li-researcher | Wed 11:05 | - | li-02-news-scout |
| research-brief | ai | li-manager | Mon 14:05 | - | li-00-team-management |
| upskill | ai | li-manager | Mon 15:05 | - | li-00-team-management, li-31-upskill-feedback |
| clips | ai | li-clip-finder | new transcript | - | li-13-clip-picker, li-09-crosspost-plan, li-03-hook-research |
| weekly-plan | ai | li-manager | Sun 10:05 + first run | - | li-08-content-strategy, li-09-crosspost-plan, li-10-content-planning, li-11-timing, li-12-guest-tagging |
| plan-review | ai | li-auditor | Sun 12:05 + first run | - | li-07-profile-page-audit |
| pillars-monthly | ai | li-manager | Sun 14:05 (last Sunday) | - | li-08-content-strategy |
| newsletter | ai | li-writer | Sun/Mon 11:35 | NEWSLETTER_WEEK | li-18-newsletter, li-20-seo-hashtags |
| scripts | ai | li-writer | Tue 10:05 + first run | PLAN_APPROVED | li-14-host-text-posts, li-15-document-carousels, li-17-page-posts, li-19-polls, li-21-image-doc-briefs, li-03-hook-research |
| draft-review | ai | li-auditor | Tue 12:05 + first run | - | li-07-profile-page-audit |
| cover-briefs | ai | li-writer | daily 13:05 | NEW_FRAMES | li-22-cover-brief, li-21-image-doc-briefs |
| packaging | ai | li-writer | daily 14:35 | PACK_INPUT | li-14-host-text-posts, li-15-document-carousels, li-16-video-posts, li-17-page-posts, li-18-newsletter, li-19-polls, li-20-seo-hashtags, li-23-media-format-check |
| pack | ai | li-manager | daily 16:35 | - | li-00-team-management |
| engagement-plan | ai | li-community | daily 09:35 | - | li-27-engagement-plan |
| crisis-check | ai | li-community | every 1 h | CRISIS | li-26-comment-response |
| comments | ai | li-community | daily 11:35, 19:35 | NEW_COMMENTS, TEMPLATES | li-26-comment-response, li-28-lead-tagging, li-06-audience-questions |
| daily-update | ai | li-manager | daily 20:50 | - | li-00-team-management, li-25-post-check |
| growth-weekly | ai | li-analyst | Fri 10:05 | LI_DATA | li-30-growth-weekly, li-11-timing |
| review-28 | ai | li-analyst | every 28 days | LI_DATA | li-30-growth-weekly |
