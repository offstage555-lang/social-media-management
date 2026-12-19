# Learning and weekly self-refresh (v1.0, 13 Dec 2026)

How the system "trains" itself for one account (C-03, C-15, master prompt part 10). Learning means **saved
knowledge files that every run reads**, not changes inside the AI model. A lesson exists only once it is saved.

## 1. The knowledge base (per account: `accounts/<acct>/instagram/knowledge/`, templates in `03_Instagram/templates/knowledge/`)
| File | What it holds | Who writes | Who reads |
|---|---|---|---|
| `PLAYBOOK.md` | current way of working for this account: pillars, formats, cadence, hooks that work, do/don't | IG-19 proposes, MM-00 approves; new version each change (`PLAYBOOK_vN.md` kept) | every planning and creative run |
| `SCORECARD.md` | what is good / bad for each key number, per stage, with the reason and date | IG-18 + IG-19, weekly | analysts, Manager |
| `AI_RULEBOOK.md` | rules the system wrote for itself from evidence (not owner rules) | IG-19 / MM-00 | all |
| `EXPERIMENTS.md` | every test: hypothesis, variable, posts, dates, result, decision | IG-19 opens, IG-18 closes | strategist, Manager |
| `LEARNINGS.md` | dated lessons with confidence and evidence | anyone, after a measured result | all |
| `AUDIENCE_NOTES.md` | who watches, what they ask, language, questions from comments (no personal data) | IG-13, IG-18 | creative, strategy |
| `PLATFORM_FACTS.md` (team rules) | Instagram facts with source and date | weekly refresh | all |

## 2. Experiment rules (the system manages these itself)
- One variable per test (hook style, length, time, format, cover, CTA). Everything else as similar as possible.
- Minimum 3 posts per side, or 2 weeks, whichever comes first; read at 24h, 72h and 7d.
- Main number chosen BEFORE the test (e.g. 3-second hold, shares per reach, follows per 1,000 reach).
- Winner only if the difference is larger than the account's normal post-to-post swing (from SCORECARD);
  otherwise "no clear difference", record it, move on (D31). A test is repeated at most twice.
- Every winning change goes into the Playbook as a new version with the experiment ID.

## 3. After every measured post
1. Collect 24h/72h/7d numbers (script, no AI).
2. Compare with the prediction written in the post plan.
3. If far off (better or worse), write one line in LEARNINGS with a possible cause and confidence.
4. Feed open experiments.

## 4. Weekly refresh (every week, owner clause C-15)
Runs once a week as a job; budget-capped; each step stops when it adds nothing new (value of information).
1. **Platform watch:** check Instagram/Meta official announcements and trusted sources for changes (algorithm,
   limits, features, policy). Each change goes to PLATFORM_FACTS with source and date.
2. **Trend and competitor scan:** formats, audio, topics rising in the niche; competitors' recent public posts and
   numbers (Business Discovery). No scraping; no copying.
3. **Own results:** week's posts vs Scorecard; open experiments; learnings.
4. **Rewrite:** propose changes to Playbook, Scorecard, AI_RULEBOOK and `ig-expert-playbook` facts. Small changes
   apply; big ones (pillars, cadence, positioning) go to the owner in plain words for a yes.
5. **Waste check:** blocked/failed runs, repeated work, unused reports (TOKEN_ECONOMY §6).
6. **Report** to the owner: what changed in the world, what we learned, what we change next week, current stage and target.
If numbers fall after a change beyond normal swing, roll back to the previous Playbook version (D32).

## 5. New account (cold start)
Week 1-2 "Niche bootcamp": read the Input Master; study competitors and content sources; list audience questions;
draft pillars, tone, formats and a first Scorecard from benchmarks; run the first small tests. The Playbook v1 is
ready after the bootcamp; the owner approves it once.
