"""Build the Instagram team's agent specs and team documents from one source: team/roster.json.

    python3 03_Instagram/tools/build_team_docs.py           write skills/ig-*.md (not the hand-written ones) and team/*.md
    python3 03_Instagram/tools/build_team_docs.py --check   change nothing; fail if a file is out of date or the roster disagrees with itself

Hand-written specs (roster "hand": true) are never overwritten; their data still feeds the team documents.
Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]          # 03_Instagram
ROSTER = TEAM / "team" / "roster.json"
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


def spec(a: dict, gd_names: dict) -> str:
    b = a["box"]
    gds = ", ".join(f"{g} {gd_names[g]}" for g in a["gd"])
    out_fmt = "\n".join(a.get("out_format", []))
    never = [s.strip() for s in re.split(r"(?<=\.)\s+", a.get("never", "")) if s.strip()]
    desc = f"{a['id']} {a['name']}. {a['why'][:1].upper() + a['why'][1:]}." if a.get("why") else f"{a['id']} {a['name']}."
    when = "; ".join(f"{r[0]} {r[2]}" for r in a["runs"])
    desc = f"{desc} Runs: {when} (IST)."[:1000]
    return f"""---
name: {a['skill']}
description: {desc}
---

# {a['id']} {a['name']}

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit the roster, not this file. -->

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | {b['does']} |
| **Aapko kya dena hai** | {b['give']} |
| **Aapko kya milega** | {b['get']} |
| **Aapki approval** | {b['approval']} |
| **Aapko kab batayega** | {b['tell']} |

## 1. Job and growth deliverable

- **Job:** {a['why']}.
- **Feeds deliverables:** {gds} (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** {a['kpi']}

## 2. Who runs it

- Lean team agent: **{a['agent']}**, model **{a['model']}**.
- Appointed by: IG Manager, through the queue, priority {a['prio']} (see `agents/ig-manager.md` section 2).

## 3. When and how often (IST)

{table(["Run", "Trigger", "Time (IST)", "Max"], a["runs"])}

- Skip rule: {a.get('skip', '-')}
- Limits: {a.get('limits', '-')}

## 4. Inputs from the system

{table(["Input", "Where", "Needed?"], a["sys_in"])}
{knowledge(a)}
Missing required input: the job is parked as NEED (never guessed) and the IG Manager is told which setup step fixes it.

## 5. Inputs from the owner

{table(["What", "Where", "When"], a["own_in"])}

## 6. Steps

{chr(10).join(f"{i}. {p(s)}" for i, s in enumerate(a["steps"], 1))}

## 7. Output

Files: `{p(a['out_path'])}`. Each output is copied to Drive and gets one Activity Log row in the Input Master sheet.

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

- First failure: one retry with a fix. Same failure twice: the job stops and is marked blocked. Three times in 7 days: loop, escalated to CUE (`smm.registry`, constitution C9).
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

What the Instagram team delivers, when (IST), who is accountable, and what the owner does with it.

{table(["ID", "Deliverable", "What it contains", "When (IST)", "Accountable", "Contributors", "Owner does", "Where it shows"], rows)}

## Agents feeding each deliverable

{table(["Deliverable", "Agents"], rows2)}
"""


def schedule(agents: dict) -> str:
    rows = [[a["id"], a["name"], a["agent"], r[0], r[1], r[2], r[3]] for a in agents.values() for r in a["runs"]]
    return f"""# Schedule (IST)

<!-- Generated from team/roster.json. -->

## Week at a glance

| Day | What happens | Owner |
| --- | --- | --- |
| Daily | 06:00 numbers; 08:00/12:00/16:00 news; 10:00 and 18:00 comment drafts; DMs 10/14/18/22; 20:00 daily update | Approve replies (2 min), read update |
| Monday | 07:00 competitors; 09:00-12:30 research (trends, hooks, audio, competitors, questions, keywords, outliers); 14:00 research brief; 15:00 IG Manager upskill | Read brief (optional) |
| Tuesday | Clip Finder on the new episode; 18:00 scripts and recording brief | Record from the brief |
| Wednesday | 18:00 designs, covers, captions, SEO; 20:00 recording deadline | Upload recordings |
| Thursday | 09:00 trend and audio refresh (if needed); post pack checked; 12:00 pack to the owner | Approve each post |
| Friday | 10:00 reels, retention, posts, stories; 12:00 growth; 18:00 growth report | Retention screenshots, Account Status check, read report |
| Saturday | Collection and community only | Approve replies |
| Sunday | 10:00 weekly plan; 11:00 angle check; 12:00 calendar; 18:00 plan to the owner | Approve the plan |
| Monthly | First Monday: keyword refresh, audience, timing (from 100 followers); last Sunday: pillars; every 90 days: full audit | Approve profile changes and pillars |

Posts made in a week publish from Friday to the next Thursday, at the times set in the Buffer queue (owner sets them once; `team/APPROVALS.md`, D-14).

## Every run, by agent

{table(["ID", "Agent", "Runs in", "Run", "Trigger", "Time (IST)", "Max"], rows)}

A run whose inputs did not change is skipped (0 tokens). The runner never starts more agents than `board/capacity.json` allows (4 at first).
"""


def approvals(agents: dict) -> str:
    rows = [[a["id"], a["name"], r[0], r[1]] for a in agents.values() for r in a["approvals"]]
    return f"""# Approvals

<!-- Generated from team/roster.json. -->

## What needs the owner's yes

| Item | How often | Where | If no answer |
| --- | --- | --- | --- |
| Weekly plan and calendar | Every Sunday (a yes is a 7-day pass for work inside the plan) | CUE message / sheet | Reminder Monday 12:00; research continues |
| Each final post (script, caption, design, cover, SEO as one version) | Each post | Sheet pack list | Expires after 48 h; nothing posts |
| Each comment reply, DM reply, message to a lead, hidden comment | Each time | Sheet community list | Expires after 48 h (DMs: before the 24 h window closes) |
| Profile changes (name field, bio, highlights) | Each time | AI Questions tab | Nothing changes |
| New agent, workflow change over 20%, constitution change | Each time | CUE | Nothing changes |
| A category of replies to go without asking | Only if the owner writes it in the Strategy tab | Strategy tab | Default: every reply asks |

Never asked, because never done: spending money, boosting posts, following or unfollowing, deleting posts.

Any change after approval (even one word) needs a new approval: the publisher checks the exact file version (sha256).

## By agent

{table(["ID", "Agent", "Item", "Approval"], rows)}
"""


def owner_io(agents: dict) -> str:
    rows = [[a["id"], a["name"], r[0], r[1], r[2]] for a in agents.values() for r in a["own_in"] if r[0] not in ("None", "-")]
    gets = [[a["id"], a["name"], a["box"]["get"]] for a in agents.values()]
    return f"""# Owner: what you give, what you get

<!-- Generated from team/roster.json. -->

## Aapko kya dena hai

**Ek baar (setup par):** Account Brief, 3-10 competitors, Content Sources, 90 din ka goal, brand voice aur mana shabd, brand kit, reply/DM templates aur FAQ par haan, leads kahan bhejni hain, Meta token aur Buffer key (apne terminal mein, `01_Main_Manager/setup/set_secret.py`), Drive folders.

**Har hafte:** episode video (Drive `INPUT/01_VIDEO`), recording brief se recording (Wednesday 20:00 tak), Sunday plan par haan, Thursday har post par haan, Friday best/worst reel ke retention graph ke screenshot + Account Status check.

**Roz:** reply aur DM drafts par haan (2-5 minute), 20:00 ka update padhna.

**Har ~60 din:** Meta token refresh (CUE 7 din pehle yaad dilayega).

{table(["ID", "Agent", "What", "Where", "When"], rows)}

## Aapko kya milega

| When (IST) | What |
| --- | --- |
| Daily 20:00 | 5-line update |
| Daily 10:00, 18:00 | Comment drafts to approve (DMs 4 times) |
| Monday 14:00 | Research brief (optional read) |
| Tuesday 18:00 | Recording brief in the Owner To-do tab |
| Thursday 12:00 | Post pack to approve |
| Friday 18:00 | Growth report with milestones |
| Sunday 18:00 | Next week's plan to approve |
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
| P1 safety | Crisis or legal comment, account warning, token leak or failure, compliance hit | IG Manager creates `board/PAUSE` (publishing and sending stop, research continues) | Same hour; only the owner lifts the pause |
| P2 blocked | Publish failed, a deadline today is missed, a platform rule changed, a trend expiring | IG Manager fixes or re-plans | Same day |
| Loop | Same error 3 times in 7 days (`smm.registry`) | Job frozen | Same day, with what was tried and what is needed |
| NEED | Missing setup (token, brand kit, templates, permission) | Job parked, wakes by itself when fixed | In the next daily update, with the setup step |
| Normal | Everything else | IG Manager | Daily 20:00 update |

Report format to the owner (CUE): **kya hua - iska matlab - ab kya karenge - aapse kya chahiye.**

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

Every job of the 33-agent design (IG-00 to IG-32) has a full spec here: who runs it, when (IST), inputs from the system and from the owner, steps, output, quality checks, approvals, escalation, learning and hand-offs. Seven lean agents carry these jobs (Option 2); the IG Manager can give any job its own agent when the load grows.

Team documents built from the same roster: `team/DELIVERABLES.md`, `team/SCHEDULE.md`, `team/APPROVALS.md`, `team/OWNER_IO.md`, `team/ESCALATION.md`.

Install turns each `skills/<name>.md` into `.claude/skills/<name>/SKILL.md` (`python -m smm.install`).

## How an agent uses a skill

1. The IG Manager queues a job with the skill name, e.g. `ig-22-script-writing`.
2. The lean agent that owns the skill is started for the job.
3. It reads the skill, its lessons file and only the inputs the skill lists.
4. It follows the steps, writes the output where the skill says and runs the quality checks.
5. The IG Manager checks the output again; rejections become lessons, and a mistake repeated twice becomes a checker rule.

## Map

{table(["ID", "Skill", "Job", "Run by", "When (IST)", "Deliverables"], rows)}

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
        if lean not in AGENT_FILES | {"collector", "publisher", "designer"}:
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
    return files


def main(argv: list[str]) -> int:
    r = json.loads(ROSTER.read_text(encoding="utf-8"))
    errs = cross_check(r)
    files = build()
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
