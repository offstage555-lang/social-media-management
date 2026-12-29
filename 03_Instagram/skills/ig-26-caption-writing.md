---
name: ig-26-caption-writing
description: "IG-26 Caption Writer. Write the caption and call to action for every post so the first line earns the tap on 'more' and the CTA is clear. Runs: Caption (post pack) Daily 14:00 (account time)."
---

# IG-26 Caption Writer

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (for you, 1 minute)

| | |
| --- | --- |
| **What it does** | The caption of every post: the search keyword + hook in the first line, one CTA, and a question at the end. |
| **What you give** | Once: 3 words for the brand voice, and words never to use (Account Brief). |
| **What you get** | Every post's caption in the pack, exactly as it will be posted. |
| **Your approval** | The caption is approved with the final post; change one word and it needs a new yes. |
| **When you hear** | In the daily pack (from 16:30). |

## 1. Job and growth deliverable

- **Job:** write the caption and call to action for every post so the first line earns the tap on 'more' and the CTA is clear.
- **Feeds deliverables:** GD-03 Weekly post pack (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** Captions passing the IG Manager's caption check first time (target 90%+); comments per reach.

## 2. Who runs it

- Lean team agent: **writer**, model **sonnet**.
- Appointed by: IG Manager, through the queue, priority 3 (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

| Run | Trigger | Time (account time) | Max |
| --- | --- | --- | --- |
| Caption (post pack) | Research and this week's plan are done (job captions: the day's batch, one post per new edited media file from the owner's model, D-21; it never waits for the script draft review, H3; one rewrite after a pack REJECT) | Daily 14:00 | per post, 15-17 a day at volume |

- Skip rule: -
- Limits: 1 rewrite.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Script | accounts/<a>/instagram/scripts/ | Yes |
| Keyword | accounts/<a>/instagram/research/IG_keywords_*.md | Yes |
| Voice and banned words | PROFILE.md | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/platforms/INSTAGRAM.md` | What is different on Instagram, verified vs claimed |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Hook patterns HK-xx with when they backfire |
| `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | What the owner likes and rejects |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Voice words, banned words | Account Brief | Once |

## 6. Steps

1. Writes a first line that works on its own before the 'more' cut (about 125 characters).
2. Puts the main keyword naturally in the first or second line for search.
3. Adds context or value the video or slides do not already show.
4. Ends with one clear CTA (save, share, comment a word, follow).
5. Matches length to format: short for reels, longer for carousels that teach.
6. Checks every name and term against the glossary.
7. When a host from the profile hosts or appears in the post (the default when the profile's host_on_screen_default is true; not when the header says 'Host on screen: no' or 'Talent: guest'), puts the host's name keywords from the profile (`hosts`) in the caption naturally (PLAYBOOK §6a), so the host's profiles and the channel rank for that name.

## 7. Output

Files: `accounts/<a>/instagram/pack/{week}/{date}/post_*.md (captions) — always the exact path the job prompt gives`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
Caption (first line = keyword + hook; 2-5 lines; one CTA; ends with a question)
Collab: @guest (if guest)
Hashtags: 0-2 (from IG-27)
Host name keywords (profile `hosts`) in the caption when the host is in the post (PLAYBOOK §6a)
```

## 8. Quality checks

Code: tools/pack_check.py (smm.checker + compliance_check) on every pack file; a missing 'Media:' or 'AI media:' line fails

IG Manager review (work is rejected if any is false):
- Caption, alternative first line and CTA are saved and checked against the glossary.
- Line 1 readable before '…more' and includes the topic.
- One CTA matching the brief's goal.
- Voice checked against PROFILE.md; banned words absent.
- Facts match the script and their sources.
- Host in the post: one of the host's full names from the profile is in the caption; pack_check gives no host-name WARN.

Common mistakes this role avoids:
- First lines that say nothing ('New episode!'): line 1 must say what it is and why it matters (F5).
- Several CTAs: one CTA that fits the post's goal.
- Voice drift from PROFILE.md.
- Hashtag walls: at most 4 hashtags: 0-2 topic tags + the host's 2 name tags (from the profile, `hosts`) (PLAYBOOK §6a), chosen by IG-27.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Caption | With the final post |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Claim without a source | Removed, IG Manager told | In the run |

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

- Owner caption edits go to OWNER_TASTE.md and are read every run.
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

- No claims that are not in the content.
- No emoji spam.
- No copying competitors' captions.
- No asking for likes in a spammy way.
- Not its job: Add hashtags, alt text or location (IG-27), write scripts, or reply to comments.
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

| To | What |
| --- | --- |
| IG-27 | Caption for SEO |
| Post pack | Final caption |

## 15. Sources

Old kit IG-26 manual; PLAYBOOK section 4.
