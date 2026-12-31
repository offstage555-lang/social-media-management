# Changelog

## Unreleased — 30 Dec 2026 (full 5-layer test of v0.18: static, unit, contracts, integration, security)

- Engine: a damaged `runner_state.json` is restored from its `.bak` (kept with every save, protected), the damaged copy kept
  and CUE's report says so; the day's AI count never drops below `logs/runs.csv` (a reset passed the cap, 22 of 20); late
  pack reviews (like the daily update) keep their slot's date after midnight; a person's `git pull` during an agent run is
  never reverted (moved HEAD/index), a hand edit still is; new files an agent drops into `media/` or `inputs/` are quarantined;
  agent runs get no stdin; `install --check` is read-only (the YT/FB/LI tools.json check used to install and always pass);
  systemd units and the macOS/Linux pre-sleep hooks quote paths with spaces; the Windows pre-sleep XML is written as UTF-16;
  checker `brand_problems`: a post naming an example account's brand fails (all four teams' gates); news feeds on logged-in
  sites are refused; CUE's own session is denied the senders and the ledgers (`.claude/settings.json`).
- Shims `smm/`, `smm_core/` (repo root) and `03_Instagram/smm_core/`: every documented `python3 -m smm.*` / `smm_core.*`
  command works in a fresh clone from the repo root or 03_Instagram.
- YouTube: SMM_OFFLINE means no network; Google's `invalid_grant` is `token_expired` (was a retry loop). Instagram: no network
  for collect-facts is a wait (was BLOCKED -> loop). LinkedIn: packaging counts free cadence days (packed every day against 3 a
  week: half the yeses expired); the host's PIN `answer` needs his own terminal (like `set-pin`); dead `cadence.week_plan`,
  `now_local` removed.
- Docs: CUE's Start steps 2 (install) and 3 (logins) restored (lost in v0.16); cue.md names all four managers; dead
  references in core_rules fixed; DEPLOY_TODO 5a (checks only the owner's machine can do).
- V3 final checks: every host yes is signed (Schnorr over RFC 3526 group 14, private key derived from the PIN with scrypt,
  never stored; unsigned/bad rows never count, logged, in CUE's To do); approval ledger rows, guest/Collab permissions and
  the owner's resend carry an HMAC under `SMM_LEDGER_KEY` (.env): a row no owner command wrote is no decision; senders
  refuse in-process from CUE's Claude session or an agent run (`smm_core.sendguard`); small text files in inputs/ and
  media/ are restored after an agent edit; quarantine is reported; brand check folds case, spacing, punctuation,
  look-alikes; feed redirects are checked at every hop; git-pull exemption only for the files the commit changed; cloud
  mode gets the LinkedIn keys and the ledger key.
- V3 final check B: a post's yes lasts until its planned slot + 1 h (shown as `slot:` in the list; a slot moved later
  still needs a new yes), so LinkedIn's 3-a-week slots no longer expire unsent; a daily update / pack stays due for 30 h
  after its slot, is reserved first at a wake and reported while open or when it never ran; the ledger key moved to
  `~/.config/smm/ledger/<account>.key` (never in the account tree, denied to agents and CUE); damage times in account time.
- Tests: `test_job_contracts.py` in every team (each job through the real runner with a fake `claude`: tools/denies, outputs,
  checkers, no secret in an agent's env, protected-file and quarantine checks) and `test_full_layers.py` regressions.
- Full system round 2: every signed ledger (approvals, guest and Collab permissions, the owner's resend and the sender's
  take-back in the attempt ledger, the host's yes, the host's PIN events) is a hash chain (`smm_core.chain`: seq, prev,
  HMAC over a length-safe JSON encoding; the host's Schnorr signature covers seq/prev too): an old signed row appended
  again after a "no", a duplicate or out-of-order row is no decision and reported; the last seq/mac is anchored in
  `~/.config/smm/ledger/`, so a ledger cut back, put back or deleted (and a lost key) BLOCKS decisions with a "STOP"
  line until the owner's `smm.approve ledger-confirm` / `ledger-new-key` in his own terminal (refused in CUE's session);
  first-key race closed (O_EXCL); senders also refuse when a Claude Code process is among their parents unless a runner
  holding a genuine token sits below it; media up to 25 MB that an agent overwrites or deletes are restored from a
  content store; host PIN 10+ characters with a letter and a non-letter, scrypt N=2^17, public key checked to be in the
  prime-order subgroup; every PIN set/change of the last 14 days in To do; CUE's shell is denied writes to the ledgers;
  posts missed while the PC was off get their new slots in the order of their old ones (test_fix17's exact assert back).
- Full system round 2, check B: every runner path that starts a sender passes `sendguard.runner_env()` (SMM_RUNNER_PY and
  the runner's token), so a tick run under Claude Code (CUE's chat, headless, cloud: CLAUDECODE set) sends again; a
  sender reached through the runner is allowed whatever CLAUDECODE says, one an agent or a chat shell starts is still
  refused; a refused send is never silent (`board/send_refused.json`, Problems, a "Sends REFUSED" To do line). A slot the
  SYSTEM moves later keeps the same version's yes (a signed `system-move` row carries it to the new slot + 1 h, up to 14
  days after the owner's yes; this supersedes check B's "a slot moved later needs a new yes"); past that the post is
  asked again in the next pack before the yes runs out. New test: a wake after 38 h / 55 h.

## Unreleased — 30 Dec 2026 (LinkedIn team, D-37; /tmp/LI_BUILD.md)

- LinkedIn independent check round 1 (06_LinkedIn/CHANGELOG 0.1.1): replies by API only under our own posts; every
  company Page mention not ours needs its own yes (LQ-org); the hand-in folder protected; the host's yes only with his PIN
  (tools/li_host_yes.py). Engine: `sandbox` also watches a protected folder that does not exist yet (so an agent's file in
  a not-yet-made protected inbox under the GUARD `inputs/` tree is removed).
- `06_LinkedIn/` built (owner's yes, the plan's defaults LD-01..LD-08): 7 agents, 32 skills LI-00..LI-31, 34 jobs at
  :05/:35 (daily-update 20:50), rules LC/LP/LF, two authors HOST and PAGE in every item, the cadence (host 3 then 4 a week,
  Page 3, 1 a day per author, one slot per author on the :45 lane), Postiz `linkedin` / `linkedin-page`, the REST API fallback
  (Posts API, Linkedin-Version 202611, fail closed after a lost answer), posts by hand (newsletter, polls, Page without a sender),
  the host's own yes (LQ-host), guest tags only with the guest's yes (LQ-guest), Page comments by API and host comments by hand-in,
  the host's daily comment list (never automated), numbers by API or the owner's export; CUE's combined list, report, calendar and
  budget cover Instagram + YouTube + Facebook + LinkedIn with ONE `CPK-` id.
- Engine (generic, platform.json-driven): post_check hooks `route`, `send_gate`, `group_times`, `extra_media_types`; Postiz
  `channel_key` and `thread`; several Postiz providers per team; `designs/<f>/carousel.pdf`; a slot planned in a tick for another
  group no longer counts against this group's day; LinkedIn onboarding questions, profile schema and Input Master rows; setup probes.

## Unreleased — 29 Dec 2026 (Facebook team, D-34; /tmp/FB_BUILD.md)

- `05_Facebook/` built (owner's yes, recommended defaults FD-01..FD-07): 7 agents, 32 skills FB-00..FB-31, 34 jobs at
  :15/:45, rules FC/FP/FF, Facebook checks, Postiz Facebook settings, Graph API fallback, Insights collector, comments and
  Messenger (24 h window), Collab invites only with the guest's recorded permission, the posts-a-day ramp; CUE's combined
  list, report, calendar and budget cover Instagram + YouTube + Facebook with ONE `CPK-` id.
- Engine (generic, platform.json-driven): text posts without media; `publisher.day_cap` (a platform's ramp) and
  `slot_offset_min`; `*_api_log.csv` in the one-video-one-upload guard; `community_agents`; setup probes
  `postiz-channel-<id>`, `drive-folders-<id>`, `owner-said-<key>`, `fb-page-token`, `fb-app-review`; profile, schema,
  onboarding (fb_page_id, fb_sender, fb_regions, fb_ramp, fb_competitors), sheet rows, messages, cloud secrets.
- CUE tick: a fair share of the tick's AI runs per team and the first team rotates every hour (E2E: with three teams the
  last one got no AI run all day).
- Knowledge: Page post scheduling is 10 min to 75 days (FACEBOOK.md; the older 30 days is superseded).

## Unreleased — 29 Dec 2026 (fix-all pass: D-31..D-33; /tmp/FIX_ALL.md)

- Sleep guard (D-31): keep-awake through the posting window and every queued slot (caffeinate / systemd-inhibit /
  SetThreadExecutionState), hand-off held where the PC cannot be kept awake, `postiz_publish.py hold` and
  `smm_core.sleep_guard pre-sleep` before sleep, OS hook files for deploy; profile `sleep_guard`, onboarding question.
- CUE: ONE combined approval id `CPK-<day>-<hash>` over every team's pack and media (D-32, `board/cue_packs.csv`);
  `smm.cue questions` / `smm.cue done <id> [answer]` for the teams' questions (D-33).
- The dry-run reviewer can fail (`smm_core.fake_review`, `SMM_FAKE_BAD`): a bad script or caption is rejected and redone.
- Onboarding from a sheet export (`--sheet-file`, `input_master.py import`); a later change in the sheet is an update.
- English everywhere in prompts and owner boxes (IG roster, tools.json login steps, CUE skills, core rules); owner lines
  through the messages catalogue; the good reel's hook is 7 words; fixture posts carry the host's name tags.
- Architecture: a review job lists only its own third-party skills; an agent left by a killed tick is stopped; a rewrite
  identical to a refused version is reported; dead code removed; the hourly job's log is account level
  (`accounts/<a>/logs/`); Main Manager scripts import smm_core directly; Postiz provider and media pull from platform.json;
  the platform template has the YouTube team's layout and `new_team.py` copies it; `02_Common_Teams/DEPLOY_TODO.md`.

## Unreleased — 29 Dec 2026 (YouTube team built, D-28..D-30; combined CUE -> IG + YT E2E)

- Engine (shared with YouTube): platform prefix in approval file names; the platform's `post_check` hook in the checker;
  the publisher's platform fields, extra media (YouTube thumbnail) and `media_spec.check_post`; Postiz settings hook and
  `--platform` default = the active platform; the runner passes `--platform` to the Postiz sender; WebFetch to linkedin.com
  denied for every agent (D-30); `owner_todo` hook in "Karna hai"; PROFILE.md answers counted across teams; caption files
  hashed into the yes. Setup/cloud/install are platform-neutral (Ctx data folder, enabled platforms from the profile,
  YouTube probes, YouTube secrets, per-team secret notes). Onboarding: YouTube sender/slot/privacy/channel id, the 90-day goal.
- CUE: `smm.cue decide` routes the owner's words to the team whose ledger has the id; `smm.cue approvals` ends with ONE yes
  for every pack across platforms; one team that hangs no longer stops the tick; account-level to-dos shown once.
- Tests: the hourly job ticks `smm.cue` once two teams are built (host tests follow it).

## Unreleased — 29 Dec 2026 (full headless E2E: CUE -> IG Manager -> every agent, 14 simulated days)

- Runner: `claude -p --restricted` ignores `.claude/agents/` (the real CLI answered "--agent 'writer' not found", so no AI job could run headless): the agent now comes in through `--agents <temp file outside the repo>` and setup's `.claude/settings.json` through `--settings`. A `claude -p` that is not logged in or hit its usage limit (exit 0, `is_error`) is a NEED (`CLAUDE_LOGIN`), never a loop, and does not use the AI budget.
- Runner: the prompt names the pinned third-party skills of the job (`.claude/skills/<name>/SKILL.md`, from tools.json `used_by` x the lock; other platforms' skills left out). Checker WARN lines (e.g. host name tags, PLAYBOOK §6a) appear in the job's note.
- An owner `no` with a reason sends the post back to the writer once (`owner said no`, his words in the prompt, a new file). No false "draft review failed twice" before the rewrite is reviewed.
- `smm.runner tick --now` is the clock of the Python jobs it starts (`SMM_NOW`, `fileio.utcnow`: collectors, analytics, community), restored after the call. A killed tick that is a zombie no longer holds `board/tick.lock`.
- `pack_check.py` reads the account profile (`checker.activate_for`): the host-name WARN fired for no real account before.
- CUE: a broken or half-built team folder (`platform.json` invalid, or `built: true` without team files) is skipped and reported, never a crash for the other teams; platforms enabled in the profile without a team are named (report, approvals, `platforms`); `approvals` passes `--now` and lists one pack id per day in pack mode; `tick` shows each team's FAIL lines.
- Onboarding asks `hosts` and `niche_pack` (both were optional: a host-led iGaming show ended onboarding with no name tags and the default rules pack).
- Examples: IG-27 good SEO (2 topic tags + the host's 2 name tags, no market-only tag), IG-26 good caption and IG-22 good reel carry the host name keywords.

## 0.13.0 — 28 Dec 2026 (a general repository, D-27)

- Common engine `02_Common_Teams/engine/smm_core` (runner core, queue, registry, approval ledger, publisher, the one Postiz sender, setup_tools, install, host adapters, fileio, skill finder, cloud, checker framework) with platform plug-ins (`platform.json`, `smm_core.platforms`, hooks for community / graph / media_spec). `src/smm/<module>.py` are shims (same module objects), so `python3 -m smm.*` and `tools/postiz_publish.py` keep working.
- Account profile `accounts/<a>/config.json` (`smm_core.profile`): brand, hosts with name keywords/hashtags (D-25 now from the profile), niche pack, audience regions, language, timezone (replaces fixed IST: profile -> SMM_TZ -> machine), posting window and posts a day, approval mode, episode link, guest permission, leading LinkedIn profile, handles, competitors.
- Niche packs `02_Common_Teams/niche_packs/` (`igaming`: was checker.IGAMING_BLOCKED, COMPLIANCE_BLOCKLIST regulated_niches, script_check B2B/consumer hook words, C7; `default`: none). Checkers read the active pack.
- Onboarding `python3 -m smm.onboard` with one question bank (`02_Common_Teams/onboarding/questions.json`), sheet first (Account Brief rows `PROFILE_FIELDS` in InputMaster.gs, which also takes the account's timezone).
- CUE in `01_Main_Manager/` (`CLAUDE.md`, `agents/cue.md`, skills mm-report / mm-approvals / mm-calendar, `python3 -m smm.cue report | approvals | calendar | tick | budget`): one report, approval list and calendar across platforms; each platform's tick with one shared AI-run budget (`SMM_AI_BUDGET_LEFT`). `--platform <id>` on `smm.runner` and `smm.approve`.
- Neutral machine names (`com.smm.<a>`, `smm-<a>`, `SMM-<a>`, `~/.smm`, `~/.config/smm`); the old-named job is removed on install and old folders are kept. Platform template `02_Common_Teams/platform_template/`; `new_team.py` writes `platform.json`. Examples: `examples/accounts/offstage` and `greenleaf`.

## Unreleased — 28 Dec 2026 (third-party skills and the skill finder, D-26)

- Reel list "30 Claude Skills in 2027" reviewed (owner's yes, 28 Dec). Added: docx, xlsx (anthropics/skills), copywriting, marketing-psychology (marketingskills), content-engine, brand-voice, market-research, article-writing (everything-claude-code, only these folders), prompt-master, i-have-adhd (owner-invoked). Review: the added SKILL.md files and short references read; larger references and scripts pattern-scanned for network, exec, install and posting calls (notes per group in the lock). The other repos are in the lock's `not_added` with the reason. `smm.skillfinder`: a skill at a repo's top level copies only its `include` paths; a group can name its `licence_file`.
- `smm.skillfinder`: `sync` installs the pinned skills of `02_Common_Teams/third_party/skills.lock.json` (one sparse git fetch per commit into `~/.offstage/third_party`, licence file and sha256 checked, copied to `.claude/skills/` with `_SOURCE.md` and `_LICENSE`); `npm <tool>` installs the pinned CLIs (skills 1.12.2, hyperframes 0.10.80, ffmpeg-skill 5.5.2) with telemetry off; `search` (skills CLI `find`) writes `accounts/<a>/board/skill_candidates.md`; `approve` (owner's words, 48 h) -> `add` (pinned, gated with `disable-model-invocation`) -> auditor PASS -> `release`; refused inside agent runs.
- `team/tools.json`: git, nodejs, skills-cli, hyperframes-cli, ffmpeg-skill-cli and 8 skill groups (humanizer, marketing, Anthropic, diagram-design, HyperFrames, motion, Ootto text, our cm-ffmpeg-format) with `used_by` and `teams`; job `openverse-search` (`tools/openverse_search.py`, CC0/PDM/CC BY with credit lines). `setup_tools` probes lock entries; `--list` names the pinned skills.
- CUE skill `mm-skill-finder`; auditor: third-party skill review; IG Manager: `Skill gap` line. D-26 in `docs/DECISIONS.md`, INSTALL_GUIDE 4.1a.

## 0.10.0 — 25 Dec 2026 (Postiz for every platform, D-20; clips from the owner's model, D-21)

- `tools/postiz_publish.py` is the one sender of posts (replaces `buffer_publish.py`, removed): uploads the approved media file from the edited inbox to the self-hosted Postiz, schedules at the slot (post's `Publish at:`, else `accounts/<a>/postiz.json` slots, else Postiz find-slot), never twice (`board/postiz_log.csv`, media uploaded once: `board/postiz_media.csv`), `--dry-run`, `channels [--save]`, `reconcile` (published link / platform error back into `board/published.csv`), `cancel` (owner, on PAUSE). Refused inside agent runs.
- Runner `publish-due`: Postiz sender, max `max_per_tick` (10) a tick, a lost Postiz answer is looked up before any resend, platform errors go to Dikkat and are never resent; NEED `POSTIZ` replaces `BUFFER` and `MEDIA_URL` (no public link needed).
- `smm.postiz_stack`: clones gitroomhq/postiz-docker-compose into `~/.offstage/postiz` (outside git), random JWT secret and DB password (`stack.env`, 0600), override (public URL, registration closed after the admin, API_LIMIT 300, port on 127.0.0.1), `docker compose up -d`, health check; `set-url`, `set-provider`, `callbacks`, `update`, `backup`, `status`, `down`.
- `team/tools.json`: docker, postiz-stack, postiz-api, postiz-public-url, postiz-meta-app, postiz-channel-instagram, postiz developer apps for YouTube/Facebook/LinkedIn (listed as "later"), rclone (Linux); per-OS install commands (sudo/pipe commands are owner NEED lines), `os` and `platforms` fields. `setup_tools --timer` (systemd user timer on Linux); install.sh uses it.
- Agents: deny Postiz CLI/MCP, docker and the sender; no POSTIZ_/BUFFER_ keys in their environment; `--strict-mcp-config`.
- Verifier round 2 fixes: per-post failures (Postiz 4xx = final for that version, other errors max 3 tries; a Postiz-wide outage
  or 429 is a wait with backoff 1/2/4 h under Dikkat, never a loop freeze, resumes by itself); owner `no`/`edit` after
  scheduling deletes the old version from Postiz (`withdraw`, board/postiz_withdraw.csv; the new version waits: never two);
  PAUSE refused in `prepare` (every entry point); media must be a regular non-symlink mp4/mov/m4v/jpg/png inside the inbox,
  strict spec check before upload, uploaded bytes must match the yes's sha256, Instagram refuses a localhost media URL (NEED);
  idempotency key = channel + our slot (caption compared without HTML); a lost answer is looked up by
  that key and sent again only when nothing is at our slot; `health` command; streamed uploads; `Cover frame:` (thumbnailTimestamp), cover image not sent (warning);
  agents: Read only inside the repo and denied ~/.offstage, stack.env, the compose override, cloudflared, rclone, ssh;
  stack: `$` escaped, broken clone message, backups keep 14. Guide: venv/cd commands, free Tailscale Funnel HTTPS option.
- Rulebook: D-20, D-21; CONSTITUTION C1/C16, PLAYBOOK §10, ig-29 (roster), APPROVALS, SCHEDULE, DEPLOY.md, OWNER_RULEBOOK C-62/C-66, CUE's CLAUDE.md, workflows. `INSTALL_GUIDE.md` at the repo root: the one guide for the final installation of every platform.

## 0.9.0 — 24 Dec 2026 (tools for every skill, one-command install, D-19)

- `team/tools.json`: the one list of tools (27) and Python tool jobs (11) with purpose, skills/agents, licence, macOS install, check, login steps, priority, limits. Skills' section 4 and every agent file list their tools from it; `build_team_docs.py --check` cross-checks ids, files, skills, agents, and that the IG Manager has every tool any agent has.
- `python3 -m smm.setup_tools` (+ `01_Main_Manager/setup/bootstrap.py`, `./install.sh`): check, auto-install the free tools, Homebrew only with a typed yes, logins one at a time through `set_secret.py`'s hidden prompt with live verification, `board/tools_status.json/.md`, launchd job; `--check`, `--yes`, `--verify`, `--list`.
- New Python jobs: `media-frames` (own reels via official media_url and edited reels: first-3-second frames, shot frames, drop-second frames, face-based cover candidates, transcript, loudness), `photo-inbox` (INPUT/03_PHOTO into the sandbox, OCR estimate, retention_screenshots.csv), `hashtag-search` (ig_hashtag_search, 30/7-day budget), `news-pull` (RSS), `youtube-search` (Data API), `render` (brief.json to PNG with checks, grid mock-up).
- Analyst jobs get Python's hash-locked numbers block before the model runs and `analytics_check` after (C-67); new `timing_block`, audience data from `ig_collect` (demographics, online followers), profile fields, own media URLs; follower chart (matplotlib).
- Publisher: media spec check (length, size, ratio refuse; crop, cover size, loudness warn). Transcripts keep word end times.
- Least privilege: runner passes `--tools` per agent from its frontmatter; `Agent` removed from ig-manager, `WebFetch` from auditor; checker-only Bash for auditor and writer; Edit for analyst.

## 0.8.1 (24 December 2026)

Fixes from the independent verification (/tmp/VERIFY_REPORT.md, 12 bugs):
- B1 owner writes during an AI run are kept (signed owner journal, `src/smm/journal.py`); `clear` during a tick is queued and applied at its end.
- B2 scripts need the yes for THIS week's plan file; a plan yes lasts until the next Sunday 10:00 IST.
- B3 a failed Buffer call / reply send is logged `failed` and retried next tick (Dikkat shows it); a send stopped midway is never resent and is reported.
- B4 sandbox also covers `.claude/`, `.git/hooks|config|info`, `*.egg-info`, sensitive `$HOME` files and the Drive inboxes (detect only); the CLI runs with `--restricted --tools ...`; `metrics_calc` removed from the agents' Bash list.
- B5 approved posts that did not reach Buffer (with the reason) and yeses that expired unsent show in the report.
- B6 reply recipient and received time come from the collected item (`community/items_seen.csv`), shown in `smm.approve list/show`; a draft naming another target is refused.
- B7-B9 report wording: closed window = unsendable; one-time blocked jobs need `clear`; a second draft-review FAIL escalates and says "don't record".
- B10 media names must be plain file names. B11 `yes` needs a review PASS (an owner `edit` does not). B12 lock heartbeat (2 h) and race-free stale takeover.
- Tests: 182.


Fixes from the architecture review (35 items) and the 14-day E2E run (18 bugs), all approved by the owner, plus decisions D-15 to D-18.
- **Approvals (D-17):** one ledger `board/approvals.csv` (relative paths, full sha256, media sha256, expiry) and one command `python3 -m smm.approve list/show/yes/no/edit/relist`; publisher, `buffer_publish.py` and the reply sender all use it. Post and reply yes valid 48 h, unanswered items expire after 48 h, the Sunday plan yes is a 7-day pass and scripts wait for it. Telegram hook: `approval.pending()` / `approval.decide()`.
- **Media (D-16):** post packs name their media (`Media:`, `Cover:`, `AI media:`); edited files come from Drive `INPUT/02_EDITED` (`edited_inbox`); public URL from `media_url_template` / `media_urls`, else a clear NEED; changed media needs a new yes.
- **Comments and DMs (D-18):** `tools/community_collect.py` (hourly), drafts in `## item` blocks checked by `tools/community_check.py`, `tools/community_send.py` sends only approved text, once, inside Meta's windows; send log without text. Constitution C20, PLAYBOOK §11, F16, ig-30/31/32 and community.md updated.
- **Runner:** Python jobs no longer use the AI cap; per-tick lock; retry once with the failure note, then blocked, 3 in 7 days = frozen until `smm.runner clear`; first-run jobs stop retrying; a failed slot job re-runs once in its window; NEED never uses up a slot; `--fake` refuses real secrets and logs to `*_dryrun.csv`; sandbox reverts any AI change outside `accounts/<a>/instagram` (and to the ledger, logs, data) and fails the run; CLI tools limited by path; prompt-injection rule (C19) in the prompt, the constitution and every agent; registry uses `--now`; `.env` quotes stripped; sheet rows carry only job id and status; pause stops only sending jobs, lists Buffer posts to cancel and follows the sheet Mode.
- **Jobs:** plan-review (auditor), workflow-build, audit-90, weekly-audit, keyword-monthly, platform-check, competitor-analysis, monthly-audience, spike-check, reel-check, crisis-check, news-brief, designs, trend-refresh, pillars-monthly, growth-month, community-collect, community-send. Checkers on plan, reviews, pack and drafts; a draft-review FAIL blocks captions and gives one rewrite; a pack REJECT gives one rewrite; one file per post `pack/<week>/post_<n>.md`. jobs.json is the one schedule; SCHEDULE.md, the skills and workflows match it (test).
- **Report:** every pending approval with its ID under Karna hai, plan reminder, recording to-do, media to drop, re-approve lines, Buffer pause, token warning; stuck chains and loops in Hinglish under Dikkat; always ends with "Agli video ki script doon?".
- **Setup (D-15):** hourly launchd job on the MacBook (DEPLOY step 8); dry run on a separate test account; cloud task only an optional fallback with its token caveat. `install.py` removes only its own items and installs CUE's mm-* skills. `board/capacity.json` removed (cap = 3 AI runs a tick).
- Tests: 163 (was 99).

## 0.7.0 (24 December 2026)

Fixes from the Instagram sample test run (30 items, owner approved all).
- One script format (ig-22 section 7) and one script checker (`tools/script_check.py`); `smm.checker` checks the post pack only and hands `scripts/*.md` files to `script_check.py`. One recording-brief format (host/owner lines only; guests get questions).
- Rules aligned across skills, agents, PLAYBOOK and the shared knowledge: main payoff after 30% and before the last 2-3 s (RR-68, old 70% rule removed); reel length 30-60 s default, 45-60 s target (RR-87, CL-55); loop line or one ask, never both (RR-72); no links in captions/comments, no "link in bio" (RR-75, CL-69); out-point about 0.3 s after the last word (CL-27).
- Checker: new header fields (Job, Lane, Guest, Last line, End type, Self-score), HK-ID hook source, guest lower third by 0:05, topic word in spoken line 1, "payout" allowed, en-dash times.
- HOOK_BANK: archetype to HK-ID table; one hook results file (`knowledge/hook_results.csv`).
- New job `draft-review` (auditor, ig-07) between scripts and captions; PREDICTED verdicts for drafts in DIAGNOSIS Part C.
- Dead rule IDs (R77-R82, G4, TEAM_RULES, install/scripts) replaced with real ones.

## 0.6.0 (19 December 2026)

- Runner (`smm.runner`): start, hourly tick, status, CUE report (Ho gaya / Karna hai / Kaise hoga / Dikkat / Agli video), pause and resume. Jobs in `team/jobs.json` (IST), dependencies, NEED parking, priority and capacity, 3 runs a tick and 40 a day, watchdog, heartbeat, dry run (`--fake`). Agents run with `claude -p --agent <name> --permission-prompts none --permission-mode acceptEdits` and a fixed tool list; a job is done only when its output file exists.
- Publishing job: approved version only, into the Buffer queue (D-14).
- Input Master sheet: hourly pull and one Live Activity line per job.
- New tools: `transcribe.py` (free Whisper, video inbox from Drive), `refresh_token.py` (weekly token refresh).
- CUE start flow in `CLAUDE.md`; `01_Main_Manager/setup/DEPLOY.md`; new cloud task prompt.
- 10 dry-run tests for the runner (73 in total).

## 0.5.0 (19 December 2026)

- All 33 jobs (IG-00 to IG-32) have full specs in `skills/`: owner box (Hinglish), deliverables, KPI, lean agent and model, schedule (IST), inputs from the system and the owner, steps, output format, quality checks, approvals, escalation, errors, learning, never, hand-offs, sources. IG-01, IG-22, IG-30 hand-written (approved samples); 30 generated.
- One source: `team/roster.json`; `tools/build_team_docs.py` builds the specs and `team/DELIVERABLES.md`, `SCHEDULE.md`, `APPROVALS.md`, `OWNER_IO.md`, `ESCALATION.md`, and `skills/README.md`, and cross-checks them (`--check`).
- 11 growth deliverables (GD-01 to GD-11); analyst thresholds aligned with `rules/METRICS_DICTIONARY.md`.

## 0.4.0 (19 December 2026)

- Ported from the old kit (approved): collector, metrics, analytics, compliance, research and script checkers, Buffer publisher, NEED registry, collectors, agent examples, metrics dictionary, platform facts, growth stages, workflows, knowledge templates; core rules into `02_Common_Teams/core_rules/`; setup scripts, Input Master and CUE skills into `01_Main_Manager/`. See `docs/PORTING.md`.
- Account data moves to the repo root: `accounts/<account>/instagram/` (git-ignored).
- 32 ported tests run with the 28 existing ones (60 total).

## 0.3.1 (19 December 2026)

- Master repo layout: everything Instagram moved into `03_Instagram/`; other platform and team folders added at the root.
- `smm.install` writes `.claude/` at the repo root when run inside the master repo.

## 0.3.0 (19 December 2026)

- 33 skills in `skills/` (one file each), one per job of the old IG-00 to IG-32 team, each with who uses it, when, inputs, steps, output, quality checks, limits and hand-off. Index and agent-to-skill map in `skills/README.md`.
- Agents moved to `agents/`; `python -m smm.install` copies agents and skills into `.claude/` for Claude Code.
- README install steps.

## 0.2.0 (19 December 2026)

- IG Manager (IG-00): appoints agents, audits new accounts, writes tailored workflow, milestones and roadmap, quality-checks every output (captions included), keeps lessons per agent, handles errors and loops, weekly upskill, reports to CUE.
- New agents: community (comments, DMs, follow suggestions; drafts only), auditor (new-account audit).
- Python: error and loop registry (retry, blocked, loop, escalate); job queue with priorities 1-6, capacity limit, skip-unchanged and pause.
- docs/OPERATING_MODEL.md: owner's job, update rhythm, open decisions.
- Owner decisions D-01 to D-13 (docs/DECISIONS.md); Input Master sheet spec with Live Status, Activity Log, Owner To-do, Brand Kit, Milestones tabs; tools list.
- Capacity 4 agents; P1 auto-pause; approvals expire after 48 h; constitution C11-C15 carried from the old rulebook.

## 0.1.0 (19 December 2026)

First structure of the lean rebuild.

- Constitution C1-C10 and the growth playbook (research and creator videos, December 2026).
- Four AI roles as Claude Code subagents: researcher, clip-finder, writer, analyst. CUE runs as the main session.
- Python: post checker (hooks, on-screen text, hashtags, caption, alt text, iGaming blocks), approval ledger (sha256 of the approved version), publisher guards (Buffer call not wired yet), collector snapshot timing.
- Account template; real account folders are ignored by git.
- Tests for the checker, approval guard and .gitignore.
