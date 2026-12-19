# Skills: the 33 Instagram jobs

Every job of the old 33-agent team (IG-00 to IG-32) is kept here as a **skill**. The lean team has fewer agents, and each agent loads the skills of the jobs it covers. So nothing from the 33 agents is lost; the jobs are just carried by fewer workers, and the IG Manager can add a dedicated agent for any skill when the work grows (see `agents/ig-manager.md`, section 2).

Each skill is one file here (`skills/<name>.md`). Install turns each into `.claude/skills/<name>/SKILL.md`, the folder format Claude Code loads (`python -m smm.install`).

## How an agent uses a skill

1. The IG Manager puts a job in the queue with the skill name, e.g. `ig-22-script-writing`.
2. The agent that owns that skill (column "Used by") is started for the job.
3. The agent reads the skill file, its lessons file and the inputs the skill lists, and nothing else.
4. It follows the steps, writes the output where the skill says, and runs the quality checks itself.
5. The IG Manager checks the output against the same quality checks (plus the Python checker for posts). Rejections become lessons; a mistake repeated twice becomes a checker rule.

## Map

| Old ID | Skill | Job | Used by | When |
| --- | --- | --- | --- | --- |
| IG-00 | `ig-00-team-management` | IG Manager - team management | ig-manager | Every cloud run (hourly) and whenever CUE hands over Instagram work. |
| IG-01 | `ig-01-trend-scout` | Trend Scout | researcher | Monday 09:00 IST, weekly scan. |
| IG-02 | `ig-02-news-scout` | Trending News Scout | researcher | News rounds 08:00, 12:00, 16:00 IST (new items only); 20:00 daily brief; Monday 11:00 platform check. |
| IG-03 | `ig-03-hook-research` | Hook Researcher | researcher, clip-finder, writer | Monday 09:00 IST; also loaded by clip-finder and writer for every script. |
| IG-04 | `ig-04-audio-scout` | Audio Scout | researcher | Monday 09:30 IST. |
| IG-05 | `ig-05-keyword-hashtag` | Keyword and Hashtag Researcher | researcher, writer | Monday 10:30 IST (full refresh first Monday of the month). |
| IG-06 | `ig-06-competitor-research` | Competitor Content Researcher | researcher | Monday 09:30 IST. |
| IG-07 | `ig-07-own-content-audit` | Own Content Quality Auditor | auditor | Monday 10:00 IST if we posted that week; full audit for every new account and every 90 days. |
| IG-08 | `ig-08-audience-questions` | Audience Question Researcher | researcher, community | Monday 10:00 IST. |
| IG-09 | `ig-09-metrics-collector` | Metrics Collector (Python) | collector (Python); analyst reads its output | Every 6 hours for facts; post snapshots at 24 h, 72 h, 7 days. |
| IG-10 | `ig-10-reels-performance` | Own Reels Performance Analyst | analyst | Friday, only if new numbers exist. |
| IG-11 | `ig-11-retention` | Retention Analyst | analyst | Friday. |
| IG-12 | `ig-12-spike-analysis` | Spike Analyst | analyst | Daily check, runs only when a post is 2x above or below its expected reach. |
| IG-13 | `ig-13-posts-carousels` | Own Posts and Carousel Analyst | analyst | Friday. |
| IG-14 | `ig-14-stories` | Own Stories Analyst | analyst | Weekly, only if stories were posted. |
| IG-15 | `ig-15-competitor-reels` | Competitor Reels Analyst | analyst, researcher | Weekly after IG-06. |
| IG-16 | `ig-16-competitor-posts` | Competitor Posts Analyst | analyst, researcher | Weekly after IG-06. |
| IG-17 | `ig-17-audience-analysis` | Audience Analyst | analyst | Monthly; sleeps until the account has 100 followers. |
| IG-18 | `ig-18-growth-tracking` | Growth Tracker | analyst, ig-manager | Friday and Sunday. |
| IG-19 | `ig-19-content-strategy` | Content Strategist | ig-manager | After the first audit; monthly pillars; Sunday weekly plan. |
| IG-20 | `ig-20-differentiation` | Differentiation Strategist | ig-manager | With every weekly plan. |
| IG-21 | `ig-21-content-planning` | Content Planner | ig-manager | After the plan is approved; Sunday 18:00 IST safety run if no calendar exists. |
| IG-22 | `ig-22-script-writing` | Script Writer | writer | After clip-finder, or for a planned post. |
| IG-23 | `ig-23-post-design` | Post and Carousel Designer | designer (added when a brand kit exists); until then writer writes a design brief | For each planned carousel or image post. |
| IG-24 | `ig-24-reel-cover` | Reel Cover Designer | designer, or writer as a brief | For each reel. |
| IG-25 | `ig-25-story-design` | Story Designer | designer, or writer as a brief | When the plan includes stories; highlight covers once per account. |
| IG-26 | `ig-26-caption-writing` | Caption Writer | writer | With every post. |
| IG-27 | `ig-27-seo-optimization` | SEO Optimizer | writer | With every post, after the caption. |
| IG-28 | `ig-28-timing` | Timing Analyst | analyst | Monthly; sleeps until the account has 100 followers. |
| IG-29 | `ig-29-publishing` | Publisher (Python) | publisher (Python); ig-manager runs it | After the owner approves a post. |
| IG-30 | `ig-30-comment-response` | Comment Responder | community | Daily, when new comments exist. |
| IG-31 | `ig-31-dm-response` | DM Responder | community | Several times a day when new DMs exist; the 24-hour window comes first. |
| IG-32 | `ig-32-lead-tagging` | Lead Tagger | community | When a comment or DM looks like a lead. |

## Agents and their skills

| Agent | Skills |
| --- | --- |
| ig-manager | 00, 18, 19, 20, 21 (and runs 29) |
| researcher | 01, 02, 03, 04, 05, 06, 08, 15, 16 |
| clip-finder | 03 |
| writer | 03, 05, 22, 26, 27 (and briefs for 23, 24, 25 until a designer exists) |
| analyst | 09 (reads), 10, 11, 12, 13, 14, 15, 16, 17, 18, 28 |
| community | 08, 30, 31, 32 |
| auditor | 07 |
| Python | 09 collector, 29 publisher |
