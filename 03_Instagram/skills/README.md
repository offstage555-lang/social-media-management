# Skills: the 33 Instagram jobs

<!-- Generated from team/roster.json. -->

Every one of the 33 jobs (IG-00 to IG-32), carried by 7 agents, has a full spec here: who runs it, when (account time), inputs from the system and from the owner, steps, output, quality checks, approvals, escalation, learning and hand-offs. Seven lean agents carry these jobs (Option 2); the IG Manager can give any job its own agent when the load grows.

Team documents built from the same roster: `team/DELIVERABLES.md`, `team/SCHEDULE.md`, `team/APPROVALS.md`, `team/OWNER_IO.md`, `team/ESCALATION.md`.

Install turns each `skills/<name>.md` into `.claude/skills/<name>/SKILL.md` (`python -m smm.install`).

## How an agent uses a skill

1. The IG Manager queues a job with the skill name, e.g. `ig-22-script-writing`.
2. The lean agent that owns the skill is started for the job.
3. It reads the skill, its lessons file and only the inputs the skill lists.
4. It follows the steps, writes the output where the skill says and runs the quality checks.
5. The IG Manager checks the output again; rejections become lessons, and a mistake repeated twice becomes a checker rule.

## Map

| ID | Skill | Job | Run by | When (account time) | Deliverables |
| --- | --- | --- | --- | --- | --- |
| IG-00 | `ig-00-team-management` | Instagram Manager | ig-manager | Hourly tick (Python only, not an AI run, 0 tokens): Every hour (:02); Daily update: 20:00; Research brief (GD-01): Monday 14:00; Upskill (proposals only): Monday 15:00; Workflow, milestones, roadmap: on event; Pack review (GD-03): Daily 16:00; Weekly plan (runs ig-19, ig-20, ig-21): Sunday 10:00 | GD-01, GD-02, GD-10 |
| IG-01 | `ig-01-trend-scout` | Trend Scout | researcher | Full scan: Monday 09:00 (job research-weekly); Refresh: Thursday 09:00 | GD-01, GD-02, GD-03 |
| IG-02 | `ig-02-news-scout` | Trending News Scout | researcher | News round: 08:00, 12:00, 16:00; Daily brief: 20:00; Platform check: Monday 11:00 | GD-01, GD-02 |
| IG-03 | `ig-03-hook-research` | Hook Researcher | researcher (bank); clip-finder and writer read it | Hook bank update: Monday 09:00 (job research-weekly); On request: any | GD-01, GD-03 |
| IG-04 | `ig-04-audio-scout` | Audio Scout | researcher | Audio watch: Monday 09:00 (job research-weekly); Recheck: Thursday 09:00 | GD-01 |
| IG-05 | `ig-05-keyword-hashtag` | Keyword and Hashtag Researcher | researcher; writer reads it | Weekly update: Monday 09:00 (job research-weekly); Full refresh: Monday 10:30 | GD-01, GD-03, GD-09 |
| IG-06 | `ig-06-competitor-research` | Competitor Content Researcher | researcher | Competitor log: Monday 09:00 (job research-weekly) | GD-01, GD-02 |
| IG-07 | `ig-07-own-content-audit` | Own Content Quality Auditor | auditor | Weekly post audit: Monday 10:00; Full account audit: on event; Draft review: Tuesday 12:00; Plan review: Sunday 12:00 | GD-09, GD-07 |
| IG-08 | `ig-08-audience-questions` | Audience Question Researcher | researcher (with community input) | Question scan: Monday 09:00 (job research-weekly) | GD-01, GD-02 |
| IG-09 | `ig-09-metrics-collector` | Metrics Collector (Python) | collector (Python, no AI) | Facts and snapshots: 06:00, 12:00, 18:00, 23:00; Post snapshots: as due; Account daily: Daily 06:00; Competitors: Monday 06:00; Comments and DMs: Every hour | GD-11 |
| IG-10 | `ig-10-reels-performance` | Own Reels Performance Analyst | analyst | Quick check: 13:00; Weekly section: Friday 10:00 | GD-07, GD-08 |
| IG-11 | `ig-11-retention` | Retention Analyst | analyst | Per reel: 13:00; Weekly section: Friday 10:00 | GD-07 |
| IG-12 | `ig-12-spike-analysis` | Spike Analyst | analyst | Spike check: 09:00 | GD-07 |
| IG-13 | `ig-13-posts-carousels` | Own Posts and Carousel Analyst | analyst | Weekly section: Friday 10:00 | GD-07 |
| IG-14 | `ig-14-stories` | Own Stories Analyst | analyst | Weekly section: Friday 10:00 | GD-07 |
| IG-15 | `ig-15-competitor-reels` | Competitor Reels Analyst | analyst | Outlier analysis: Monday 12:00 | GD-01 |
| IG-16 | `ig-16-competitor-posts` | Competitor Posts Analyst | analyst | Outlier analysis: Monday 12:00 | GD-01 |
| IG-17 | `ig-17-audience-analysis` | Audience Analyst | analyst | Monthly audience: Monday 12:30 | GD-07 |
| IG-18 | `ig-18-growth-tracking` | Growth Tracker | analyst; ig-manager reads it | Weekly growth: Friday 12:00; Month end: 12:00 | GD-07 |
| IG-19 | `ig-19-content-strategy` | Content Strategist | ig-manager | Weekly plan: Sunday 10:00; Monthly pillars: Sunday 14:00; First strategy: on event | GD-02, GD-08 |
| IG-20 | `ig-20-differentiation` | Differentiation Strategist | ig-manager | Angle check: Sunday 10:00; New series check: on event | GD-02 |
| IG-21 | `ig-21-content-planning` | Content Planner | ig-manager | Calendar: Sunday 10:00; Re-plan: on event | GD-02, GD-05 |
| IG-22 | `ig-22-script-writing` | Script Writer | writer | Clip scripts: Tuesday 10:00; Carousel text: Tuesday 10:00; Recording brief: Tuesday 10:00 | GD-03, GD-04 |
| IG-23 | `ig-23-post-design` | Post and Carousel Designer | writer (writes brief.json; the render job, Python, makes the PNGs) | Carousel design brief: Wednesday 16:00 | GD-03 |
| IG-24 | `ig-24-reel-cover` | Reel Cover Designer | writer (writes brief.json; the render job makes cover_a/cover_b for review) | Cover brief: Wednesday 16:00 | GD-03 |
| IG-25 | `ig-25-story-design` | Story Designer | writer (writes brief.json; the render job makes the frames; the owner posts stories) | Story brief: Wednesday 16:00; Highlight covers: on event | GD-03, GD-09 |
| IG-26 | `ig-26-caption-writing` | Caption Writer | writer | Caption (post pack): Daily 14:00 | GD-03 |
| IG-27 | `ig-27-seo-optimization` | SEO Optimizer | writer | SEO (post pack): Daily 14:00 | GD-03, GD-09 |
| IG-28 | `ig-28-timing` | Timing Analyst | analyst | Timing review: Monday 12:30 | GD-05 |
| IG-29 | `ig-29-publishing` | Publisher (Python) | publisher (Python); ig-manager starts it | Publish: Every hour | GD-05 |
| IG-30 | `ig-30-comment-response` | Comment Responder | community | Daily round: 10:00 and 18:00; Crisis check: Every hour; New post round: as due | GD-06 |
| IG-31 | `ig-31-dm-response` | DM Responder | community | DM round: 10:00, 14:00, 18:00, 22:00 | GD-06 |
| IG-32 | `ig-32-lead-tagging` | Lead Tagger | community | Lead pass: 10:00 and 18:00 | GD-06 |

## Lean agents and their jobs

| Agent | Jobs |
| --- | --- |
| analyst | IG-10, IG-11, IG-12, IG-13, IG-14, IG-15, IG-16, IG-17, IG-18, IG-28 |
| auditor | IG-07 |
| collector | IG-09 |
| community | IG-30, IG-31, IG-32 |
| ig-manager | IG-00, IG-19, IG-20, IG-21 |
| publisher | IG-29 |
| researcher | IG-01, IG-02, IG-03, IG-04, IG-05, IG-06, IG-08 |
| writer | IG-22, IG-23, IG-24, IG-25, IG-26, IG-27 |
