"""Build the Instagram team's agent specs and team documents from one source: team/roster.json.

    python3 03_Instagram/tools/build_team_docs.py           write skills/ig-*.md (not the hand-written ones) and team/*.md
    python3 03_Instagram/tools/build_team_docs.py --check   change nothing; fail if a file is out of date or the roster disagrees with itself

Hand-written specs (roster "hand": true) are never overwritten; their data still feeds the team documents.
Standard library only.
"""
from __future__ import annotations

import functools
import json
import re
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]          # 03_Instagram
ROSTER = TEAM / "team" / "roster.json"
TOOLS = TEAM / "team" / "tools.json"
T_START = "<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->"
T_END = "<!-- tools:end -->"
ACC = "accounts/<a>/instagram/"
AGENT_FILES = {"ig-manager", "researcher", "clip-finder", "writer", "analyst", "community", "auditor"}


def p(s: str) -> str:
    return s.replace("@/", ACC)


def table(head: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(p(str(c)).replace("|", "/") for c in r) + " |" for r in rows]
    return "\n".join(out)


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {p(i)}" for i in items) if items else "- None."


def knowledge(a: dict) -> str:
    rows = a.get("knowledge") or []
    if not rows:
        return ""
    body = table(["Knowledge it must read (repo root paths)", "Used for"], [[f"`{f}`", u] for f, u in rows])
    return f"""
Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

{body}
"""


@functools.lru_cache(maxsize=1)
def _tools_doc() -> dict:
    return json.loads(TOOLS.read_text(encoding="utf-8"))           # parsed once a build, not once per skill and agent


def tool_rows(skill: str | None = None, agent: str | None = None) -> list[dict]:
    d = _tools_doc()
    out = []
    for t in d["tools"] + d.get("jobs", []):
        u = t.get("used_by", {})
        if (skill and skill in u.get("skills", [])) or (agent and agent in u.get("agents", [])):
            out.append(t)
    return out


def tools_block(skill: str | None = None, agent: str | None = None) -> str:
    rows = tool_rows(skill, agent)
    who = "this skill" if skill else "this agent"
    lines = [T_START, f"Tools {who} uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; "
             "jobs are Python runs whose output files the agent reads):", ""]
    if not rows:
        lines.append("- None beyond the Claude Code tools in the agent's frontmatter.")
    for t in rows:
        kind = t.get("kind", "job")
        lines.append(f"- `{t['id']}` ({kind}{', ' + t['priority'] if t.get('priority') else ''}): {t['name']} — {t.get('purpose') or t.get('writes', '')}")
    lines.append(T_END)
    return "\n".join(lines)


def inject(text: str, block: str, before: str | None = None, after_para: str | None = None) -> str:
    """Replace the tools block, or insert it before a heading / after the paragraph that starts with `after_para`."""
    if T_START in text:
        a, rest = text.split(T_START, 1)
        return a + block + rest.split(T_END, 1)[1]
    if before and before in text:
        i = text.index(before)
        return text[:i].rstrip("\n") + "\n\n" + block + "\n" + text[i:]
    if after_para and after_para in text:
        i = text.index(after_para)
        j = text.find("\n\n", i)
        j = len(text) if j < 0 else j
        return text[:j] + "\n\n" + block + text[j:]
    return text.rstrip("\n") + "\n\n" + block + "\n"


def spec(a: dict, gd_names: dict) -> str:
    b = a["box"]
    gds = ", ".join(f"{g} {gd_names[g]}" for g in a["gd"])
    out_fmt = "\n".join(a.get("out_format", []))
    never = [s.strip() for s in re.split(r"(?<=\.)\s+", a.get("never", "")) if s.strip()]
    desc = f"{a['id']} {a['name']}. {a['why'][:1].upper() + a['why'][1:]}." if a.get("why") else f"{a['id']} {a['name']}."
    when = "; ".join(f"{r[0]} {r[2]}" for r in a["runs"])
    desc = f"{desc} Runs: {when} (account time)."[:1000]
    return f"""---
name: {a['skill']}
description: {json.dumps(desc, ensure_ascii=False)}
---

# {a['id']} {a['name']}

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (for you, 1 minute)

| | |
| --- | --- |
| **What it does** | {b['does']} |
| **What you give** | {b['give']} |
| **What you get** | {b['get']} |
| **Your approval** | {b['approval']} |
| **When you hear** | {b['tell']} |

## 1. Job and growth deliverable

- **Job:** {a['why']}.
- **Feeds deliverables:** {gds} (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** {a['kpi']}

## 2. Who runs it

- Lean team agent: **{a['agent']}**, model **{a['model']}**.
- Appointed by: IG Manager, through the queue, priority {a['prio']} (see `agents/ig-manager.md` section 2).

## 3. When and how often (account time)

{table(["Run", "Trigger", "Time (account time)", "Max"], a["runs"])}

- Skip rule: {a.get('skip', '-')}
- Limits: {a.get('limits', '-')}

## 4. Inputs from the system

{table(["Input", "Where", "Needed?"], a["sys_in"])}
{knowledge(a)}
{tools_block(skill=a['skill'])}

Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

{table(["What", "Where", "When"], a["own_in"])}

## 6. Steps

{chr(10).join(f"{i}. {p(s)}" for i, s in enumerate(a["steps"], 1))}

## 7. Output

Files: `{p(a['out_path'])}`. Outputs stay in `accounts/<a>/instagram/` on the owner's MacBook (never in git); the runner logs one Activity Log row per job in the Input Master sheet (job id and status only, no contents).

```
{p(out_fmt)}
```

## 8. Quality checks

Code: {p(a.get('code_check', '-'))}

IG Manager review (work is rejected if any is false):
{bullets(a['done'])}

Common mistakes this role avoids:
{bullets(a['mistakes'])}

## 9. Approvals

{table(["Item", "Approval"], a["approvals"])}

## 10. Reporting and escalation

{table(["Situation", "Who is told", "When"], a["escal"])}

## 11. Errors and recovery

- First failure: one retry within the same slot, with the failure note in the prompt. A second failure: blocked until the next slot (a first-run job stops retrying). The same failure 3 times in 7 days: loop, the job is frozen until the IG Manager or the owner clears it (`smm.runner clear`), and CUE reports it (`smm.registry`, constitution C9).
- A platform limit is not an error: stop, report, change the plan (C14).
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

{bullets(a['learning'])}
- Rejections are logged in `board/lessons/<agent>.md` and read before every job; the same mistake twice becomes a checker rule.

## 13. Never

{bullets(never)}
- Not its job: {'; '.join(a['not_do']) if a['not_do'] else '-'}
- Post, send, reply, follow or delete anything (only the publisher sends, after the owner's yes).

## 14. Hand-offs

{table(["To", "What"], a["handoffs"])}

## 15. Sources

{p(a['sources'])}
"""


def deliverables(gd: list, agents: dict) -> str:
    rows = [[g[0], g[1], g[2], g[3], f"{g[4]} {agents[g[4]]['name']}", ", ".join(g[5]) or "-", g[6], g[7]] for g in gd]
    by = {}
    for a in agents.values():
        for g in a["gd"]:
            by.setdefault(g, []).append(a["id"])
    rows2 = [[g[0], ", ".join(sorted(by.get(g[0], [])))] for g in gd]
    return f"""# Growth deliverables

<!-- Generated from team/roster.json. -->

What the Instagram team delivers, when (account time), who is accountable, and what the owner does with it.

{table(["ID", "Deliverable", "What it contains", "When (account time)", "Accountable", "Contributors", "Owner does", "Where it shows"], rows)}

## Agents feeding each deliverable

{table(["Deliverable", "Agents"], rows2)}
"""


def schedule(agents: dict) -> str:
    rows = [[a["id"], a["name"], a["agent"], r[0], r[1], r[2], r[3]] for a in agents.values() for r in a["runs"]]
    return f"""# Schedule (account time)

<!-- Generated from team/roster.json. -->

## Week at a glance

| Day | What happens | Owner |
| --- | --- | --- |
| Daily | 14:00 the day's caption batch (one post pack per new edited media file, D-23); 16:00 pack review (IG Manager), then the day's posts are in CUE's report (approve one by one or the whole day's pack); every hour: comments and DMs collected, approved posts queued, approved replies sent, new design briefs rendered, new screenshots copied; every 6 h frames of new reels; 07:00 hashtag search; 07:30/11:30/15:30/19:30 news feeds; 06:00/12:00/18:00/23:00 numbers; 08:00/12:00/16:00 news; 09:00 spike check (if a spike); 10:00 and 18:00 comment drafts; DMs 10/14/18/22; 13:00 72-hour reel check (if any); 20:00 news brief and daily update | Approve replies in chat (2 min), read update |
| Monday | 06:00 competitors pulled; 07:00 YouTube search (if set up); 09:00 weekly research (trends, hooks, audio, keywords, competitors, questions); 10:00 post audit (if we posted); 11:00 platform check; 12:00 competitor outliers; 14:00 research brief; 15:00 upskill proposals | Read brief (optional) |
| Tuesday | 10:00 scripts and one recording brief per reel that needs new footage (after the plan yes; again whenever new clips land); 12:00 draft review (auditor); Clip Finder on every new transcript | Record from the briefs once the draft review passed |
| Wednesday | 16:00 design and cover briefs; 20:00 recording deadline | Upload recordings; the clip model drops edited reels in INPUT/02_EDITED/instagram |
| Thursday | 09:00 trend and audio refresh (only if a trend is early or rising) | - |
| Friday | 10:00 reels, retention, posts, stories; 12:00 growth report | Retention screenshots, Account Status check, read report |
| Saturday | Collection and community only | Approve replies |
| Sunday | 10:00 weekly plan with angles and calendar (IG Manager); 12:00 plan review (auditor); then the plan is in CUE's report | Approve the plan in chat (7-day pass) |
| Monthly | First Monday 10:30 keyword refresh, 12:30 audience and timing (from 100 followers); last Sunday 14:00 pillars; last day 12:00 month-end growth; every 90 days: full audit, then a new workflow | Approve profile changes and pillars |

Each day's posts publish at their slots: every scheduled post goes through Postiz via `tools/postiz_publish.py` (slot = the post's `Publish at:` line, else `accounts/<a>/postiz.json` slots, else Postiz's own time table; `team/APPROVALS.md`, D-14, D-20). Volume: about 400-500 short videos a month per platform plus 6-7 main videos; the hourly `publish-due` job schedules at most `max_per_tick` (default 10) posts per tick, so Postiz's hourly create-post limit (`API_LIMIT`, our stack sets 300) is never hit, and finished clips come from the owner's own model through Drive `INPUT/02_EDITED/<platform>` (D-21).

## Every run, by agent

{table(["ID", "Agent", "Runs in", "Run", "Trigger", "Time (account time)", "Max"], rows)}

Times come from `team/jobs.json` (the runner's schedule; a test keeps this table equal to it). A run whose inputs did not change is skipped (0 tokens). The runner starts at most 3 AI runs a tick (one per agent) and 40 a day; Python jobs are not counted.
"""


def approvals(agents: dict) -> str:
    rows = [[a["id"], a["name"], r[0], r[1]] for a in agents.values() for r in a["approvals"]]
    return f"""# Approvals

<!-- Generated from team/roster.json. -->

## What needs the owner's yes

| Item | How often | Where | If no answer |
| --- | --- | --- | --- |
| Weekly plan and calendar | Every Sunday (a yes is a 7-day pass for work inside the plan) | Chat with CUE (`smm.approve`) | Scripts wait; reminder in CUE's report from Monday 12:00; research continues |
| Each final post (script, caption, media, cover, SEO as one version) | Each post | Chat with CUE (`smm.approve`) | Expires after 48 h unanswered (relist); a yes is valid 48 h; nothing posts |
| Each comment reply, DM reply, message to a lead | Each time | Chat with CUE (`smm.approve`); the system then sends that exact text through the Meta API (D-18) | Expires after 48 h, or when Meta's window closes (DM 24 h, private reply 7 days) |
| Profile changes (name field, bio, highlights) | Each time | AI Questions tab | Nothing changes |
| New agent, workflow change over 20%, constitution change | Each time | CUE | Nothing changes |

Never asked, because never done: spending money, boosting posts, following or unfollowing, deleting posts, hiding comments (not built: the owner hides spam in the app).

At volume (D-23): `python3 -m smm.approve --account <a> list --pack <YYYY-MM-DD>` shows a day's ready posts with one pack id; the owner's one yes for exactly that list is recorded with `yes --pack <id>` as one ledger row per post (each with its own sha256; refused if anything changed since the list; `--skip <id>` leaves posts for their own answer).

Any change after approval (even one word, or a new cut of the video) needs a new approval: the publisher checks the exact file version and its media (sha256). All answers go to one ledger, `accounts/<a>/instagram/board/approvals.csv`, written only by `python3 -m smm.approve` (CUE, after the owner's words in chat; a Telegram bot later) — D-17.

After the yes the owner does nothing more (D-14): every scheduled post goes through Postiz via `tools/postiz_publish.py` (D-20), which only takes a version that `smm.publisher` finds approved, unchanged and unsent. Agents never get Postiz (API, MCP or CLI); nobody posts from the Postiz app or MCP for us.

## By agent

{table(["ID", "Agent", "Item", "Approval"], rows)}
"""


def owner_io(agents: dict) -> str:
    rows = [[a["id"], a["name"], r[0], r[1], r[2]] for a in agents.values() for r in a["own_in"] if r[0] not in ("None", "-")]
    gets = [[a["id"], a["name"], a["box"]["get"]] for a in agents.values()]
    return f"""# Owner: what you give, what you get

<!-- Generated from team/roster.json. -->

## What you give

**Once (at setup):** the Account Brief, 3-10 competitors, Content Sources, the 90-day goal, brand voice and banned words, the brand kit, a yes on the reply/DM templates and FAQ, where leads go, the Meta token and the Postiz API key (in your own terminal, `01_Main_Manager/setup/set_secret.py`), the Drive folders.

**Every week:** the episode video (Drive `INPUT/01_VIDEO`), a recording from each recording brief (by the brief's own date, after the Tuesday 12:00 draft review), the edited reels from your clip model (Drive `INPUT/02_EDITED/instagram`), a yes in chat on the Sunday plan (from 12:30), a yes in chat on the daily posts (one by one or the whole day's pack), on Friday the retention-graph screenshots of the best and worst reel + the Account Status check.

**Daily:** a yes in chat with CUE on the reply and DM drafts (2-5 minutes; after your yes the system sends exactly that text), reading the 20:00 update.

**Token:** the Meta token refreshes itself every week; you act only when a refresh fails (CUE tells you 7 days ahead; a Page/System User token never expires).

{table(["ID", "Agent", "What", "Where", "When"], rows)}

## What you get

| When (account time) | What |
| --- | --- |
| Daily 20:00 | 5-line update |
| Daily 10:00, 18:00 | Comment drafts to approve in chat (DMs 4 times) |
| Monday 14:00 | Research brief (optional read) |
| Tuesday 10:00 | Recording briefs, one per reel that needs footage (record after the 12:00 draft review) |
| Daily 16:30 | The day's posts to approve in chat (one by one or the whole pack) |
| Friday 12:00 | Growth report with milestones |
| Sunday 12:30 | Next week's plan to approve in chat (after the plan review) |
| Any time | P1 alert (same hour), P2 alert (same day) |

{table(["ID", "Agent", "What you get"], gets)}
"""


def escalation(agents: dict) -> str:
    rows = [[a["id"], a["name"], r[0], r[1], r[2]] for a in agents.values() for r in a["escal"] if r[0] != "-"]
    return f"""# Escalation

<!-- Generated from team/roster.json. -->

Path: **agent -> IG Manager -> CUE -> owner.** An agent never talks to the owner directly.

| Level | Examples | Who acts | When the owner hears |
| --- | --- | --- | --- |
| P1 safety | Crisis or legal comment, account warning, token leak, compliance hit | the agent writes `board/requests/pause_<date>.md` with `P1: PAUSE <reason>`; the runner creates `board/PAUSE` right after that run (publishing and sending stop, research continues) | Same hour; only the owner lifts the pause |
| P2 blocked | Publish failed, a deadline today is missed, a platform rule changed, a trend expiring | IG Manager fixes or re-plans | Same day |
| Loop | Same error 3 times in 7 days (`smm.registry`) | Job frozen | Same day, with what was tried and what is needed |
| NEED | Missing setup (token, brand kit, templates, permission) | Job parked, wakes by itself when fixed | In the next daily update, with the setup step |
| Normal | Everything else | IG Manager | Daily 20:00 update |

Report format to the owner (CUE): **what happened - what it means - what we do next - what we need from you.**

## By agent

{table(["ID", "Agent", "Situation", "Who is told", "When"], rows)}
"""


def skills_index(agents: dict) -> str:
    rows = [[a["id"], f"`{a['skill']}`", a["name"], a["agent"], "; ".join(f"{x[0]}: {x[2]}" for x in a["runs"]), ", ".join(a["gd"])] for a in agents.values()]
    by = {}
    for a in agents.values():
        by.setdefault(a["agent"].split()[0].strip(";,("), []).append(a["id"])
    rows2 = [[k, ", ".join(v)] for k, v in sorted(by.items())]
    return f"""# Skills: the 33 Instagram jobs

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

{table(["ID", "Skill", "Job", "Run by", "When (account time)", "Deliverables"], rows)}

## Lean agents and their jobs

{table(["Agent", "Jobs"], rows2)}
"""


def cross_check(r: dict) -> list[str]:
    errs = []
    agents, gd = r["agents"], r["deliverables"]
    gd_ids = {g[0] for g in gd}
    for g in gd:
        for x in [g[4], *g[5]]:
            if x not in agents:
                errs.append(f"{g[0]}: unknown agent {x}")
    used = set()
    for a in agents.values():
        for k in ("skill", "name", "agent", "gd", "runs", "approvals", "escal", "own_in", "out_path", "handoffs", "box"):
            if not a.get(k):
                errs.append(f"{a['id']}: missing {k}")
        for g in a.get("gd", []):
            if g not in gd_ids:
                errs.append(f"{a['id']}: unknown deliverable {g}")
            used.add(g)
        if not (TEAM / "skills" / f"{a['skill']}.md").exists() and a.get("hand"):
            errs.append(f"{a['id']}: hand-written skill file missing")
        lean = a.get("agent", "").split()[0].strip(";,(")
        if lean not in AGENT_FILES | {"collector", "publisher"}:
            errs.append(f"{a['id']}: unknown lean agent '{lean}'")
        for t, _ in a.get("handoffs", []):
            for ref in re.findall(r"IG-\d\d", t):
                if ref not in agents:
                    errs.append(f"{a['id']}: hand-off to unknown {ref}")
    for a in agents.values():
        for f, _ in a.get("knowledge", []):
            if "<a>" not in f and not (TEAM.parent / f).exists():
                errs.append(f"{a['id']}: knowledge file missing: {f}")
    for g in gd_ids - used:
        errs.append(f"{g}: no agent feeds it")
    return errs


TOOL_REF = re.compile(r"(?<![\w/])(?:03_Instagram/)?tools/([a-z_]+\.py)")


def tools_check(r: dict, built: dict | None = None) -> list[str]:
    """tools.json agrees with itself, the skills, the agents and the files on disk (as they will be after this build)."""
    errs = []
    d = json.loads(TOOLS.read_text(encoding="utf-8"))
    ids = [t["id"] for t in d["tools"] + d.get("jobs", [])]
    known = set(ids)
    if len(ids) != len(known):
        errs.append("tools.json: duplicate id")
    skills = {a["skill"] for a in r["agents"].values()}
    for t in d["tools"]:
        for k in ("id", "name", "kind", "purpose", "used_by", "free", "licence", "install", "check", "priority", "notes"):
            if k not in t:
                errs.append(f"tools.json {t.get('id')}: missing {k}")
        if t.get("kind") not in ("system", "python", "api", "claude-skill", "login"):
            errs.append(f"tools.json {t['id']}: unknown kind {t.get('kind')}")
        if t.get("kind") in ("login", "api") and not t.get("login"):
            errs.append(f"tools.json {t['id']}: a {t['kind']} tool needs login steps")
        for x in t.get("requires", []):
            if x not in known:
                errs.append(f"tools.json {t['id']}: requires unknown {x}")
    for j in d.get("jobs", []):
        if not (TEAM / j["file"]).exists():
            errs.append(f"tools.json job {j['id']}: file missing {j['file']}")
        for x in j.get("needs", []) + j.get("optional", []):
            if x not in known:
                errs.append(f"tools.json job {j['id']}: needs unknown {x}")
    for t in d["tools"] + d.get("jobs", []):
        for sk in t.get("used_by", {}).get("skills", []):
            if sk not in skills:
                errs.append(f"tools.json {t['id']}: unknown skill {sk}")
        for ag in t.get("used_by", {}).get("agents", []):
            if ag not in AGENT_FILES:
                errs.append(f"tools.json {t['id']}: unknown agent {ag}")
        u = t.get("used_by", {}).get("agents", [])
        if u and "ig-manager" not in u:
            errs.append(f"tools.json {t['id']}: used by {', '.join(u)} but not by ig-manager (the manager re-checks every agent's work with the same tools)")
    files = [TEAM / "skills" / f"{sk}.md" for sk in sorted(skills)] + [TEAM / "agents" / f"{ag}.md" for ag in sorted(AGENT_FILES)]
    for f in files:
        if f in (built or {}):
            t = built[f]
        elif f.exists():
            t = f.read_text(encoding="utf-8")
        else:
            continue
        if T_START not in t:
            errs.append(f"{f.relative_to(TEAM)}: tools block missing")
        else:
            for x in re.findall(r"^- `([a-z0-9-]+)`", t.split(T_START, 1)[1].split(T_END, 1)[0], re.M):
                if x not in known:
                    errs.append(f"{f.relative_to(TEAM)}: tool `{x}` is not in team/tools.json")
        for x in TOOL_REF.findall(t):
            if not (TEAM / "tools" / x).exists():
                errs.append(f"{f.relative_to(TEAM)}: names tools/{x}, which does not exist")
    return errs


def build() -> dict[Path, str]:
    r = json.loads(ROSTER.read_text(encoding="utf-8"))
    names = {g[0]: g[1] for g in r["deliverables"]}
    files = {}
    for a in r["agents"].values():
        if not a.get("hand"):
            files[TEAM / "skills" / f"{a['skill']}.md"] = spec(a, names)
    ag = r["agents"]
    files[TEAM / "team" / "DELIVERABLES.md"] = deliverables(r["deliverables"], ag)
    files[TEAM / "team" / "SCHEDULE.md"] = schedule(ag)
    files[TEAM / "team" / "APPROVALS.md"] = approvals(ag)
    files[TEAM / "team" / "OWNER_IO.md"] = owner_io(ag)
    files[TEAM / "team" / "ESCALATION.md"] = escalation(ag)
    files[TEAM / "skills" / "README.md"] = skills_index(ag)
    for a in ag.values():                                   # hand-written skills: only their tools block is generated
        f = TEAM / "skills" / f"{a['skill']}.md"
        if a.get("hand") and f.exists():
            files[f] = inject(f.read_text(encoding="utf-8"), tools_block(skill=a["skill"]), before="\n## 5. ")
    for name in sorted(AGENT_FILES):
        f = TEAM / "agents" / f"{name}.md"
        if f.exists():
            files[f] = inject(f.read_text(encoding="utf-8"), tools_block(agent=name), after_para="**Skills:**")
    return files


def main(argv: list[str]) -> int:
    r = json.loads(ROSTER.read_text(encoding="utf-8"))
    errs = cross_check(r)
    files = build()
    errs += tools_check(r, files)
    if "--check" in argv:
        stale = [str(f.relative_to(TEAM)) for f, t in files.items() if not f.exists() or f.read_text(encoding="utf-8") != t]
        for e in errs + [f"out of date: {s}" for s in stale]:
            print("FAIL", e)
        return 1 if errs or stale else 0
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1
    for f, t in files.items():
        f.write_text(t, encoding="utf-8")
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
