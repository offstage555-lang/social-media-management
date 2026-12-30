# 06_LinkedIn — LinkedIn (platform team)

Status: **built** (owner approved 30 Dec 2026, D-37). 7 agents (li-manager holds all 32 skills LI-00..LI-31, reviews all
work, reports only to CUE), built from `02_Common_Teams/platform_template/` like `05_Facebook/`.

- Two authors (LD-01): the host's personal profile (HOST, the main voice) and the company Page (PAGE, the media hub).
- Cadence (LD-02): host 3 a week, 4 after the first 4 weeks; Page 3 a week; max 1 a day per author; newsletter every 2 weeks.
- One sender per post (LD-04): Postiz `linkedin` / `linkedin-page` (D-20), the REST fallback (`tools/li_publish_api.py`,
  Posts API with the versioned header), or the owner by hand (newsletter, polls without an API sender, Page posts with no
  Page sender). After a lost answer nothing is ever sent again by itself (D-35).
- No browser, no scraping, no automation on linkedin.com (LF-15); the host comments on others' posts himself from a daily list.
- Files: `CLAUDE.md` (CUE's LinkedIn part), `agents/`, `skills/` (generated), `rules/` (LC, LP, LF), `docs/DECISIONS.md`
  (LD), `team/` (jobs.json, roster, tools.json), `src/li/` (engine hooks), `tools/`, `tests/`, `examples/`, `workflows/`.
