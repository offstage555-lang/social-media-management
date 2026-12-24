# Porting from the old kit (harsh-ai-social-media-management-agents, v2.2.0)

Approved by the owner on 19 December 2026. Files are brought over only when they close a known gap; each is adapted to this repo's layout and keeps its tests.

## Brought over (step 1)

| From (old repo) | To | Closes gap | Tests |
| --- | --- | --- | --- |
| `03_Instagram/install/scripts/ig_collect.py` | `03_Instagram/tools/` | Instagram numbers (read-only Graph API) | `tests/tools/test_collect.py` |
| `metrics_calc.py`, `agentkit/analytics.py`, `analytics_check.py` | `03_Instagram/tools/` | Data formats and metric definitions | `tests/tools/test_analytics.py` |
| `buffer_publish.py` | removed (D-20) | Replaced by `tools/postiz_publish.py` (Postiz, self-hosted); last Buffer version in git history (v0.9.0) | replaced |
| `compliance_check.py`, `rules/COMPLIANCE_BLOCKLIST.json` | `03_Instagram/tools/`, `rules/` | Compliance gate (runs next to `smm.checker`) | `tests/tools/test_compliance.py` |
| `research_check.py`, `script_check.py` | `03_Instagram/tools/` | Checkers for research and scripts | `tests/tools/test_research_check.py`, `test_script_check.py` |
| `agentkit/needs.py`, `agentkit/collectors.py` | `03_Instagram/tools/` | NEED parking (missing setup does not fail a job), RSS and API collectors | with the runner |
| `agents/*/examples/` | `03_Instagram/examples/` | Good and bad outputs per agent (dry-run and tests) | used by the checker tests |
| `rules/METRICS_DICTIONARY.md`, `PLATFORM_FACTS.md`, `GROWTH_STAGES.md` | `03_Instagram/rules/` | Definitions and platform facts | — |
| `workflows/*.md` | `03_Instagram/workflows/` | Daily, weekly, first 30 days, incident, post lifecycle | — |
| `00_CORE/knowledge_templates/` | `03_Instagram/templates/knowledge/` | Learning loop files | — |
| `00_CORE/rules/*.md` | `02_Common_Teams/core_rules/` | Owner rulebook C-01..C-68, cognition, deadlocks, errors, learning, token economy, master standard | — |
| `00_SETUP/set_secret.py`, `state_sync.py`, `setup_wizard.py`, `CLOUD_TASK_PROMPT.md` | `01_Main_Manager/setup/` | Secrets, cloud state, setup steps, hourly cloud task | smoke-tested |
| `01_Main_Manager/scripts/input_master.py`, `input_master/*`, `skills/mm-*` | `01_Main_Manager/` | Input Master sheet link and CUE's skills | — |
| `tools/new_team.py` | `01_Main_Manager/tools/` | New platform team template | to update |
| `skills/ig-slide-render/SKILL.md` | `03_Instagram/docs/SLIDE_RENDER.md` | Carousel and cover rendering | — |

Account data now lives at the repo root in `accounts/<account>/instagram/` (git-ignored), as the old scripts expect.

## Step 2 (done in 0.6.0): the runner

`smm.runner` replaces the old `hive.py` tick, engine, watchdog and fake-model run; the sheet's activity log goes through `input_master.py activity`. Still from the old kit and not rewired: `mm.py` (CUE's evidence toolbox), `setup_wizard.py` (CUE uses `smm.runner start` and DEPLOY.md instead), `slots.py`/`post_pack.py` (the IG Manager's pack job covers them).

## Originally planned for step 2

Rewritten, not copied, because the old router was built for 33 agents with fixed routes (honeycomb), and we run 7 agents (Option 2):

- `smm.runner`: tick, `claude -p --agent <name> --permission-prompts none`, timeouts, run caps (3 a tick, 40 a day), NEED parking, watchdog, fake-model dry run (from `hive.py` + `agentkit/engine.py`).
- Activity log and live sheet rows (from `outbox.py`), slot ledger and post pack (from `slots.py`, `post_pack.py`), wired to `smm.approval` and `smm.publisher`.
- `mm.py` (CUE's brief, needs, evidence) and the setup wizard, updated to the runner.
- Every reference to `hive.py` in the ported files is replaced at that point.

## Left behind

Honeycomb routes (`hive/routes.json`, `HONEYCOMB.md`), vendored third-party skills, SVG diagrams, platform-fact copies for unbuilt teams.

## Still open (not in the old kit either)

Phone pause button, bot channel for CUE, Meta token refresh (about 60 days), Whisper transcript script, video editing team (`02_Common_Teams`).

## Check before going live

Postiz install and channel connection for new users (`INSTALL_GUIDE.md`), current Graph API version and metric names, and a read-only or draft-only test on the real account.
