# OFFSTAGE Instagram team: tools audit (read-only)

Date: 2026-12-24. Repo: `social-media-management/03_Instagram` (no repo file changed).
Scope: 7 agents (`agents/*.md` frontmatter `tools:`), 33 skills (`skills/ig-00..ig-32`), Python tools (`tools/`, `src/smm/`), jobs (`team/jobs.json`), runner allow-list (`src/smm/runner.py` `AI_TOOLS` + `allowed_tools()`).
Constraints applied: free only (D-05), official APIs only, no scraping or logins (C-21), no post or reply without the owner's yes, headless `claude -p` on the owner's MacBook (D-15).

## How the agents get their tools today

The runner starts `claude -p --agent <agent> --restricted --tools "Read,Glob,Grep,Write,Edit,WebSearch,WebFetch,Bash"`, with `--allowedTools` = Read, Glob, Grep, WebSearch, WebFetch, Write/Edit only inside `accounts/<a>/instagram/**`, and Bash **only** for the 8 read-only checkers (`script_check, research_check, compliance_check, pack_check, plan_check, verdict_check, community_check, analytics_check`). Effective tools = agent frontmatter AND runner list.

| Agent | Frontmatter tools | What it can really use in a run |
|---|---|---|
| ig-manager | Read, Write, Edit, Glob, Grep, Bash, WebSearch, WebFetch, Agent | all except **Agent** (runner does not pass it) |
| researcher | Read, Write, Glob, Grep, WebSearch, WebFetch | same |
| auditor | Read, Write, Glob, Grep, WebFetch | same (no Bash, so it cannot rerun `script_check` as ig-07 step 3 says) |
| analyst | Read, Write, Glob, Grep | same (no Bash, no Python numbers) |
| writer | Read, Write, Glob, Grep | same |
| clip-finder | Read, Write, Glob, Grep | same |
| community | Read, Write, Glob, Grep | same (good: no web, so comment text cannot leak out) |

Python jobs (0 tokens): `sheet-pull` (Apps Script web app), `collect-facts` (`ig_collect.py`, Graph API read), `community-collect`/`community-send` (Graph API), `transcribe` (faster-whisper or `whisper`, optional, not installed by `pip install -e .`), `token-refresh`, `publish-due` (`publisher.py` + `buffer_publish.py`).

## Key findings first (architecture gaps, not installs)

1. **Analyst numbers are not wired.** `tools/analytics.py` builds the hash-locked "numbers blocks" (owner clause C-67), but nothing in `runner.py` calls it, and the analyst jobs (`reel-check`, `analysis-weekly`, `monthly-audience`, `growth-report`...) have **no `check`** in `jobs.json`. The analyst (haiku/sonnet, no Bash) has to compute medians and per-1,000 ratios by reading CSVs, which is exactly what C-67 forbids. Fix: runner writes the block before the model call (`perf_block`, `retention_block`, `spike_block`, `stories_block`, `comp_block`, `audience_block`, `growth_block`) and sets `"check": "analytics_check"` on those jobs. No install needed.
2. **Audience data is never collected.** `audience_block()` cites `follower_demographics` / `online_followers`, but `ig_collect.py` only reads followers, reach, profile_views, accounts_engaged. ig-17 and ig-28 have no input. Meta still lists `follower_demographics` and `engaged_audience_demographics` (100+ followers, `timeframe` this_month / this_week, top 45 only); `online_followers` is only mentioned in the limits section (last 30 days, 100+ followers), so treat it as "try, mark gap if refused". [Meta: IG User Insights](https://developers.facebook.com/docs/instagram-platform/api-reference/instagram-user/insights)
3. **Nobody can see a video or an image.** ig-07 step 1 "watches every post in full", ig-11 step 4 "opens the reel at each drop", ig-24 step 1 "picks a frame with a clear face", ig-19 "the second viewers left" all need frames. No tool fetches our own `media_url`, extracts frames, or transcribes published reels. Claude's Read tool can look at JPG/PNG, so the cheapest fix is a Python job that writes frames + a transcript per own reel into `accounts/<a>/instagram/media/<id>/` (inside the sandbox).
4. **Retention screenshots cannot reach the analyst.** The owner drops them in Drive `INPUT/03_PHOTO`, but there is no `photo_inbox` in config or any job that copies them, and `--restricted` confines Read to the repo. Fix: a Python job like `transcribe` that copies new images into `accounts/<a>/instagram/inputs/photos/`.
5. **`tools/collectors.py` is orphaned.** RSS (`rss()`), `profile()`, `own_media()`, `comments()`, `questions()` exist but no job or tool imports them. ig-02 news and ig-07 profile fields run on WebSearch/WebFetch only.
6. **Hashtag search is not built.** ig-01/03/05 "collect reels for niche keywords", "post count of each hashtag", "is the hashtag active" have no tool. Meta's Hashtag Search (`ig_hashtag_search` -> `top_media` / `recent_media`) needs App Review and allows 30 unique hashtags per rolling 7 days; it runs on the Facebook Login host (graph.facebook.com), which `ig_collect.py` already defaults to. From 16 Feb 2027 `top_media` is capped at 200 results, re-ranked hourly and includes reels. [Meta: Hashtag Search](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/hashtag-search), [bir.ch change note](https://bir.ch/ad-api-changes/deadlines/meta-ads-instagram-hashtag-top-media-changes/)
7. **Some skill steps ask for data no official API gives.** Per-second retention curve (only avg watch time, total watch time, 3-second skip rate exist), carousel slide-by-slide drop, reel-level profile visits/follows (Meta lists those for feed and story media, not reels; `ig_collect` already records "unsupported" and moves on), trending audio, Instagram search suggestions, hashtag post counts. These need a skill wording change ("owner screenshot" / "not available" / "estimate"), not a tool. [Meta: Media Insights](https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/)
8. **Frontmatter vs runner mismatch.** `ig-manager` lists `Agent`, the runner never passes it (fine, but misleading; ig-00 step 3 "give each job to the agent" is the runner's job). Skills tell writer, auditor and analyst "Code (must pass): python3 ..." but they have no Bash; the runner runs the checker after the job anyway, so either add `Bash` to auditor and writer frontmatter (the allow-list still limits it to the 8 checkers) or reword those lines as "the runner runs".

## 1) Summary per agent

Counts are capabilities the agent's skill steps need (table 2). HAVE = Claude tool + Python tool + runner allows it. PARTIAL = works but weaker than the step says, or one link missing. MISSING = no way today.

| Agent | Skills | Have | Partial | Missing | Biggest gap |
|---|---|---|---|---|---|
| researcher | ig-01..06, ig-08 | 6 | 5 | 4 | hashtag search, audio trends, competitor first-3-second hooks (no frames/transcripts of their reels), RSS collector unwired |
| analyst | ig-10..18, ig-28 | 4 | 5 | 4 | Python numbers not wired, demographics not collected, screenshots unreachable, no timing block |
| auditor | ig-07 (+ reviews ig-19..22) | 3 | 2 | 2 | cannot watch our posts; cannot rerun script_check |
| writer | ig-03, 05, 22..27 | 5 | 2 | 4 | no PNG render for posts/covers/stories, no frame pick, no grid mock-up, no contrast/safe-zone check |
| clip-finder | ig-03 | 2 | 1 | 0 (2 out of scope) | segment-level timestamps only (no word ends, G7) |
| community | ig-08, 30, 31, 32 | 6 | 2 | 0 | DM read/send needs Meta messaging permission approved; "hide" is only a flag |
| ig-manager | runs ig-00, 18..21; reviews all 33 | 6 | 3 | 1 | same blind spot on media as the auditor; reviews numbers the analyst computed by hand |
| Python publisher (ig-29) | ig-29 | 5 | 1 | 0 | spec check is duration only (no ratio, size, loudness, cover) |
| Python collector (ig-09) | ig-09 | 5 | 1 | 0 | no audience demographics, no own `media_url` for frames |

## 2) Per skill

Legend: Must = blocks a skill step or a constitution rule today. Should = clear quality gain. Nice = later.

| Skill | Capability its steps need | Status | Gap | Recommended free tool | Priority |
|---|---|---|---|---|---|
| ig-00 Team mgmt (ig-manager) | read all 33 skills, run checkers, read runner state | HAVE | - | - | - |
| ig-00 | hand jobs to agents | HAVE (runner) | `Agent` in frontmatter is dead | remove `Agent` from frontmatter | Should |
| ig-00 | review visual work (covers, reels) | MISSING | cannot see media | frames job (see ig-07) | Must |
| ig-01 Trend scout | web research, dated sources | HAVE | - | WebSearch/WebFetch | - |
| ig-01 | competitor reels with views (breakout = 2x own median) | PARTIAL | Business Discovery: max 10 accounts x 25 media, likes/comments/view_count only | keep; add `recent_media` hashtag discovery | Should |
| ig-01 | niche keyword reels beyond the listed accounts | MISSING | no hashtag search | Meta Hashtag Search (App Review, 30 tags / 7 days) | Should |
| ig-01 | Google search interest | PARTIAL | WebFetch of Trends pages is unreliable; pytrends archived Apr 2025 | Google Trends API (alpha, apply for access); else owner check, mark "estimate" | Nice |
| ig-02 News scout | trusted feeds last 24 h, verify in 2 sources | PARTIAL | `collectors.rss()` not wired | add a `news-pull` Python job calling `collectors.rss()` (stdlib, already in repo) | Should |
| ig-03 Hook research | exact spoken line + on-screen text of first 3 s, visual opener | PARTIAL | competitor reels: caption only; own reels: no transcript/frames | own reels: frames + faster-whisper; competitor reels: owner adds links, agent judges from caption + permalink only (no download) | Should |
| ig-03 | hook bank, dedupe, 60-day expiry | HAVE | - | - | - |
| ig-04 Audio scout | audio used in niche reels, use counts, availability for business accounts | MISSING | no official API exposes reel audio | none official; owner screenshot of Professional dashboard trending audio into Drive, or reword skill to "own podcast audio by default" | Should (process) |
| ig-05 Keyword/hashtag | IG search suggestions | MISSING | no API | WebSearch only; reword step | Nice |
| ig-05 | hashtag post counts, active/banned check | MISSING | no API returns counts (Hashtag node returns id/name; verify) | Hashtag Search to see if recent_media is non-empty = active | Should |
| ig-05 | hashtags that brought reach last month | PARTIAL | caption hashtags + IG_metrics.csv exist; no join | analytics.py block: reach per hashtag used | Nice |
| ig-06 Competitor research | competitor post log (date, type, caption) | HAVE | Business Discovery weekly | - | - |
| ig-06 | bio, link, highlights, pinned changes | PARTIAL | BD gives followers/media only; highlights not in API | owner note in Input sheet; skip highlights | Nice |
| ig-07 Own audit (auditor) | watch every post (hook, light, framing, audio, pacing) | MISSING | no own media fetch, no frames, no transcript of published reels | Python job: Graph API `media_url` (own media, official) -> ffmpeg keyframes 0/1/2/3 s + PySceneDetect cuts -> JPGs; faster-whisper transcript; auditor Reads images | Must |
| ig-07 | rerun script_check in draft review | PARTIAL | no Bash | add `Bash` to auditor frontmatter (allow-list keeps it to checkers) | Must |
| ig-07 | audio clarity score | MISSING | no loudness measure | ffmpeg `loudnorm` print or pyloudnorm (target about -14 LUFS) written into the frames job report | Should |
| ig-07 | profile fields | PARTIAL | `collectors.profile()` unwired | call it from `ig_collect --facts` | Should |
| ig-08 Audience questions | read comments/DMs text | HAVE | community CSVs | - | - |
| ig-08 | question extraction | PARTIAL | `collectors.questions()` unwired | wire it (stdlib) | Nice |
| ig-09 Metrics collector (Python) | Graph insights per media, stories, account daily, BD, publish limit, gaps | HAVE | metric list matches Meta's current reel/story metrics; unsupported ones remembered | - | - |
| ig-09 | follower_demographics, engaged_audience_demographics, online_followers | MISSING | not collected | add to `ig_collect` monthly (100+ followers) | Must |
| ig-09 | own `media_url` / thumbnail for frames | MISSING | fields not requested | add `media_url,thumbnail_url` to `media_list` | Must |
| ig-10 Reels performance | baseline median, index, per-1,000 ratios | PARTIAL | `metrics_calc.py`/`analytics.py` exist but not run for the analyst | wire `perf_block` + `analytics_check` in runner | Must |
| ig-10 | reach source split (non-followers) per reel | PARTIAL | follow_type breakdown documented for account reach, not per media | account-level only; mark "not available per reel" | Nice |
| ig-10 | compare winners/losers on hook, cover, length | PARTIAL | no frames/covers to look at | frames job | Should |
| ig-11 Retention | avg watch, skip rate | HAVE (data) / PARTIAL (no Python block wired) | wire `retention_block` | Must |
| ig-11 | retention graph drop second | MISSING | API has no curve; screenshot cannot reach the sandbox | `photo-inbox` copy job (like `transcribe`); Claude Read reads the image; Tesseract OCR optional for the axis labels | Must |
| ig-11 | what is on screen at the drop second | MISSING | no frames | ffmpeg `-ss <t>` frame grab | Should |
| ig-12 Spike | normal range + flags | HAVE | `ig_collect.spikes()` | wire `spike_block` | Should |
| ig-12 | trigger (reach source, news) | PARTIAL | WebSearch not in analyst tools | leave to researcher hand-off; fine | Nice |
| ig-13 Posts/carousels | saves/shares per 1,000 reach, separate baselines | PARTIAL | numbers not wired | `perf_block(formats=[post,carousel])` | Must |
| ig-13 | slide-by-slide drop | MISSING | not in API | reword: "not available" | - |
| ig-14 Stories | completion, taps forward/back, exits | HAVE (data) | navigation breakdown collected; stories_block not wired | wire block | Should |
| ig-14 | sticker reply/vote rates | PARTIAL | only `replies`; poll/quiz results not in API | reword | - |
| ig-15 Competitor reels | median of last 20, 2x/0.5x | PARTIAL | BD gives 25 media; `comp_breakouts()` exists; block not wired | wire `comp_block` | Must |
| ig-15/16 | comment themes of breakouts | MISSING | BD cannot read other accounts' comments | reword: caption + owner notes only | - |
| ig-16 Competitor posts | likes+comments median | PARTIAL | same as ig-15 | same | Must |
| ig-17 Audience | split vs target, active hours by time zone | MISSING | demographics not collected; `audience_block` never called | collect (ig-09) + wire block; zoneinfo is stdlib | Must |
| ig-18 Growth | goal pace, projection | PARTIAL | `growth_block` exists, unwired | wire block | Must |
| ig-18 | trend chart for the owner | MISSING | no chart tool | matplotlib PNG (optional; report is text) | Nice |
| ig-19 Content strategy (ig-manager) | pillar results, verdict per reel incl. drop second | PARTIAL | relies on analyst numbers + screenshots | fixes above | Should |
| ig-20 Differentiation | sameness map from competitor posts | PARTIAL | captions only, no visuals | frames of competitor reels are not allowed (no download); use permalinks for the owner | Nice |
| ig-21 Planning | slots, deadlines, IG-28 times | HAVE | `plan_check.py` | - | - |
| ig-22 Script writing | scripts, hook bank, checker | HAVE | runner runs `script_check` | - | - |
| ig-22 | self-check before hand-off | PARTIAL | writer has no Bash | add `Bash` to writer (checker-only allow-list) | Should |
| ig-23 Post design | 1080x1350 slides, brand kit, PNG export | MISSING | writer only writes a brief | Playwright HTML->PNG (brand template in HTML/CSS) or Pillow; run as a Python job, not by the agent | Should |
| ig-24 Reel cover | frame with clear face, 1080x1920, centre crop safe, 2 options, 9-post grid mock-up | MISSING | no frame pick, no render | ffmpeg frames + MediaPipe Face Detector (or OpenCV) to pick a face frame; Pillow for text + 3x3 grid mock-up; G9 contrast/safe-zone check in Pillow | Should |
| ig-25 Story design | 1080x1920 frames, safe zones | MISSING | brief only | same Playwright/Pillow renderer | Nice |
| ig-26 Caption | first line, keyword, CTA, glossary | HAVE | pack_check/compliance_check | - | - |
| ig-27 SEO | keyword, hashtags <= 5, alt text | HAVE | checkers | - | - |
| ig-27 | hashtag not banned/broken | MISSING | same as ig-05 | Hashtag Search | Nice |
| ig-28 Timing | median reach by day/hour/format, first 2 h | PARTIAL | S1 snapshot exists; no Python timing block; analyst has no Bash | add `timing_block` to analytics.py (stdlib) | Should |
| ig-28 | active hours fallback | MISSING | online_followers not collected | ig-09 fix | Should |
| ig-29 Publishing (Python) | approval sha256, checker, PAUSE, publish limit, Buffer queue | HAVE | Buffer API works on the Free plan | - | - |
| ig-29 | file specs: ratio, size, cover attached | PARTIAL | only duration via ffprobe | ffprobe width/height/size + cover presence in `compliance_check`; loudness warn | Should |
| ig-30 Comments | collect, draft, check, send after yes | HAVE | Graph `/replies` | - | - |
| ig-30 | hide spam | PARTIAL | flag only | keep manual (safer) | - |
| ig-31 DMs | read DMs, 24 h window, send after yes | PARTIAL | needs Meta messaging permission granted for the app; private replies: one message within 7 days of the comment | finish App Review / permission in setup | Should |
| ig-32 Lead tagging | score + log | HAVE | - | - | - |
| clip-finder (ig-03 via CLIP_RULES) | transcript with timestamps | HAVE once installed | `transcribe.py` needs faster-whisper | `pip install faster-whisper` | Must |
| clip-finder | in/out on word ends (G7) | PARTIAL | segment timestamps only | faster-whisper `word_timestamps=True` in `transcribe.py` | Should |
| (not in any step today) | cut 9:16, reframe on face, burn captions, cut silence | out of scope | owner/editor edits; edited reel comes from Drive (decision) | later: ffmpeg + MediaPipe + auto-editor as draft cuts for the editor | Nice |

## Recommended free tools (details)

| Tool | Licence / free tier | What it does for which skill | Install (MacBook) | Risk / limits | Priority |
|---|---|---|---|---|---|
| Wire `tools/analytics.py` blocks + `analytics_check` into analyst jobs | in repo, stdlib | ig-10..18, ig-28 numbers by Python (C-67) | none | code change only | Must |
| Extend `ig_collect.py`: demographics, `online_followers`, own `media_url`/`thumbnail_url`, `collectors.profile()` | Meta Graph API, free | ig-07, ig-17, ig-28, frames job | none | demographics need 100+ followers; top 45 rows; up to 48 h delay | Must |
| faster-whisper 1.2.1 | MIT, local | transcribe episodes (clip-finder), own reels (auditor) | `pip install faster-whisper` | first run downloads a model (turbo or large-v3); CPU on Mac is slower, use `small`/`turbo` int8. [PyPI](https://pypi.org/project/faster-whisper) | Must |
| FFmpeg / ffprobe | LGPL/GPL, local | frames for audit/covers, spec check (ratio, size, duration), loudness measure (`loudnorm`) | `brew install ffmpeg` | none for local use | Must |
| Photo inbox copy job (new, stdlib) | in repo | ig-11 screenshots into the sandbox | none | owner must still drop screenshots | Must |
| Bash for auditor and writer (checker-only) | Claude Code | ig-07 step 3, ig-22 self-check | frontmatter edit | allow-list already limits Bash to 8 read-only checkers | Must (auditor) / Should (writer) |
| PySceneDetect | BSD-3, local | cut points for audit frames, cover frame candidates | `pip install "scenedetect[opencv-headless]"` | needs OpenCV | Should |
| MediaPipe Face Detector (Tasks API) or OpenCV | Apache-2.0 | ig-24 pick a frame with a clear face; later 9:16 reframe | `pip install mediapipe` (or `opencv-python-headless`) | wheel size; use the Tasks API, not old `mp.solutions` code samples (status not verified here). [Google](https://developers.google.com/edge/mediapipe/solutions/vision/face_detector) | Should |
| Pillow | MIT-CMU | covers, story frames, 3x3 grid mock-up, contrast check (G9) | `pip install pillow` | fonts must be installed locally | Should |
| Playwright (Python) | Apache-2.0 | HTML/CSS brand templates to 1080x1350 / 1080x1920 PNG (ig-23/25) | `pip install playwright && playwright install chromium` | about 150 MB browser; run as a Python job, not by an agent | Should |
| pyloudnorm 0.2.0 | MIT | ig-07 audio clarity, ig-29 loudness warn (about -14 LUFS integrated) | `pip install pyloudnorm` | needs decoded audio (ffmpeg); [PyPI](https://pypi.org/project/pyloudnorm) | Should |
| Meta Hashtag Search | free, official | ig-01/03/05/27 discovery and active check | none (App Review for the feature) | 30 unique hashtags / 7 days; stories excluded; top_media cap 200 from Feb 2027 | Should |
| `collectors.rss()` news job | in repo, stdlib | ig-02 feeds | none | feeds must be listed by the owner | Should |
| Buffer API (already used) | free plan includes API; 5 personal keys; Free = 1,000 requests per channel per 30 days (max 3,000) | ig-29 | none | engagement and post-metrics queries are marked experimental; do not use Buffer for metrics. [Buffer help](https://support.buffer.com/articles/using-buffers-api-GtIYIQilz5.md), [developer docs](https://developers.buffer.com/index.md) | HAVE |
| Meta private replies / messaging | free, official | ig-30/31 sends | none | private reply: 1 message within 7 days of the comment, more only after the person answers (24 h). [Meta](https://developers.facebook.com/docs/instagram-platform/private-replies) | HAVE / finish permission |
| Meta content publishing limit | free | ig-29 check | already in `ig_collect --publish-limit` | Meta's page says 100 posts per 24 h in one place and 50 in another; the live endpoint wins. [Meta](https://developers.facebook.com/docs/instagram-platform/content-publishing) | HAVE |
| Tesseract OCR (+ pytesseract) | Apache-2.0 | read numbers/axis labels from retention screenshots as a Python cross-check | `brew install tesseract && pip install pytesseract` | weak on charts; Claude's image reading is the main path, mark values "(estimate)" | Nice |
| matplotlib | PSF-style | growth/timing charts for CUE's report | `pip install matplotlib` | optional | Nice |
| Google Trends API (alpha) | free, limited access | ig-01 second signal | apply to Google | access not guaranteed. [Google blog](https://developers.google.com/search/blog/2025/07/trends-api) | Nice |
| YouTube Data API v3 | free quota (default about 10,000 units/day; search costs more units; verify in console) | ig-01/03 cross-platform hook research, later YouTube team | `pip install google-api-python-client` | quota; API key in .env | Nice |
| auto-editor 31.13.0 | Unlicense | silence cuts for draft clips (future) | `pip install auto-editor` | not needed while the editor cuts. [PyPI](https://pypi.org/project/auto-editor) | Nice |
| Claude skills: Anthropic `skill-creator` (G10), marketing `brand-review` (G3), humanizer rules (G4) | Apache-2.0 / MIT | skill tests, brand voice review, AI-sounding text check | copy as skills (G1 folder support) | already on the approved list Part B | Should |

## 3) Install list for the MacBook (one block)

```bash
# system tools (Homebrew)
brew install ffmpeg            # must: frames, ffprobe specs, loudnorm
brew install tesseract         # nice: OCR cross-check of screenshots

# Python (same python that has smm installed: `which python3` after `pip install -e .`)
cd ~/social-media-management/03_Instagram
pip install -e ".[dev]"
pip install faster-whisper                     # must: transcribe.py
pip install "scenedetect[opencv-headless]"     # should: scene cuts / frame picks
pip install mediapipe                          # should: face detection for covers
pip install pillow pyloudnorm                  # should: covers, grid mock-up, loudness
pip install playwright && playwright install chromium   # should: HTML -> PNG slides
pip install pytesseract matplotlib             # nice
pip install google-api-python-client           # nice: YouTube Data API research
# pip install auto-editor                      # later, only if draft cuts are wanted
python3 -m smm.install
```

Suggestion: put these in a `[project.optional-dependencies] media = [...]` group so the core stays standard-library only, and have each tool exit with `NEED <TOOL>` and the install line when a library is missing (as `transcribe.py` already does).

## 4) Not to use

| Tool | Why not |
|---|---|
| instagrapi, instaloader, any "Instagram private API" client | password login, private API, ban risk, breaks C-21 |
| yt-dlp / downloading other accounts' reels | bypasses the official player; copying risk (F3) |
| youtube-transcript-api | not an official API |
| pytrends | archived April 2025, no longer reliable ([dev.to](https://dev.to/esteban_ortega/pytrends-is-dead-heres-how-to-get-google-trends-data-in-2026-1a18)) |
| Calling Google Trends' internal web endpoints, Apify / ScrapeCreators / HasData scrapers | scraping and/or paid (D-05) |
| WebFetch on instagram.com / Instagram profile or reel pages | login wall, counts as scraping; use Business Discovery |
| Postiz, Mixpost (self-hosted schedulers) | AGPL, extra server; Buffer already covers publishing |
| Instagram MCP servers that can publish (I1-I3 in candidates.md) | a second publish path that skips the approval ledger; reference only (G11) |
| AI image generators for covers | G9 requires a real frame; AI media needs a label (F15) |
| Deprecated metrics: `impressions`, `plays`, `clips_replays_count`, `ig_reels_aggregated_all_plays_count`, `video_views` | removed in Graph API v22+ (April 2025); use `views` |
| Buffer post-metrics queries | marked experimental by Buffer; numbers come only from Graph API (ig-09) |

## Least privilege notes

- **ig-manager `Agent`**: listed but never available in runs; remove from frontmatter or note "interactive only".
- **auditor `WebFetch`**: the only use in ig-07 would be opening Instagram pages (login wall, scraping). Remove, or restrict to named domains (`WebFetch(domain:...)`) in the runner allow-list. It needs **Bash** (checker-only) instead.
- **researcher and ig-manager WebFetch/WebSearch**: needed; they read untrusted pages, so keep them without Bash beyond the checker allow-list (already so) and keep Write confined to the account folder (already so).
- **community**: correctly has no web and no Bash; replies only leave through `community_send.py` after the owner's yes. Keep it that way.
- **Runner `--tools` passes Edit, Bash, WebSearch, WebFetch to every agent**; safety rests on each agent's frontmatter. Suggest building `--tools` per agent from its frontmatter, so a frontmatter edit cannot quietly widen a run.
- `Read` is allowed on the whole repo root (except `.env`); fine for a public repo, but keep `board/token.json` free of secrets (today it only holds the expiry date).
- No agent should get `Bash(python3 ...)` for `buffer_publish.py`, `community_send.py`, `refresh_token.py` or `ig_collect.py`; today none does (G10 guard holds).

## Sources

- Meta, IG User Insights: https://developers.facebook.com/docs/instagram-platform/api-reference/instagram-user/insights
- Meta, IG Media Insights: https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/
- Meta, Business Discovery: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/business-discovery
- Meta, Hashtag Search: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/hashtag-search
- top_media change (Feb 2027): https://bir.ch/ad-api-changes/deadlines/meta-ads-instagram-hashtag-top-media-changes/
- Meta, Content Publishing: https://developers.facebook.com/docs/instagram-platform/content-publishing
- Meta, Private Replies: https://developers.facebook.com/docs/instagram-platform/private-replies
- Buffer API help: https://support.buffer.com/articles/using-buffers-api-GtIYIQilz5.md ; docs: https://developers.buffer.com/index.md
- faster-whisper: https://pypi.org/project/faster-whisper ; auto-editor: https://pypi.org/project/auto-editor ; pyloudnorm: https://pypi.org/project/pyloudnorm
- MediaPipe Face Detector: https://developers.google.com/edge/mediapipe/solutions/vision/face_detector (page not read this session)
- Google Trends API alpha: https://developers.google.com/search/blog/2025/07/trends-api (body not readable this session)
- pytrends status: https://dev.to/esteban_ortega/pytrends-is-dead-heres-how-to-get-google-trends-data-in-2026-1a18
- Repo research reused: `02_Common_Teams/knowledge/research/github/candidates.md`, `claude_skills.md`, Part B G1-G12.

Not verified this session (no network from the shell; GitHub API blocked): current versions of PySceneDetect, MediaPipe, Playwright, Pillow, Tesseract; YouTube quota numbers; whether the IG Hashtag node still returns any count.
