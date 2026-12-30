#!/usr/bin/env python3
"""Build the LinkedIn team's skill specs and team documents from one source: team/roster.json (+ team/jobs.json,
team/tools.json). Standard library only.

    python3 06_LinkedIn/tools/build_team_docs.py           write skills/li-*.md, skills/README.md, team/*.md, agents' tool blocks
    python3 06_LinkedIn/tools/build_team_docs.py --check   change nothing; fail if a file is out of date or the sources disagree
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]
ROSTER, JOBS, TOOLS = TEAM / "team" / "roster.json", TEAM / "team" / "jobs.json", TEAM / "team" / "tools.json"
ACC = "accounts/<a>/linkedin/"
AGENT_FILES = {"li-manager", "li-researcher", "li-clip-finder", "li-writer", "li-community", "li-analyst", "li-auditor"}
T_START = "<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->"
T_END = "<!-- tools:end -->"


def p(s: str) -> str:
    return str(s).replace("@/", ACC)


def table(head, rows) -> str:
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(p(c).replace("|", "/") for c in r) + " |" for r in rows]
    return "\n".join(out)


def bullets(items) -> str:
    return "\n".join(f"- {p(i)}" for i in items) if items else "- None."


def load():
    return (json.loads(ROSTER.read_text(encoding="utf-8")), json.loads(JOBS.read_text(encoding="utf-8"))["jobs"],
            json.loads(TOOLS.read_text(encoding="utf-8")))


def tools_block(tools: dict, skill: str | None = None, agent: str | None = None) -> str:
    rows = [t for t in tools["tools"] + tools.get("jobs", []) if (skill and skill in t.get("used_by", {}).get("skills", []))
            or (agent and agent in t.get("used_by", {}).get("agents", []))]
    who = "this skill" if skill else "this agent"
    lines = [T_START, f"Tools {who} uses (`team/tools.json`; installs and logins are done by the owner or `python3 -m smm.setup_tools`, never by an agent; "
             "jobs are Python runs whose output files the agent reads):", ""]
    if not rows:
        lines.append("- None beyond the Claude Code tools in the agent's frontmatter.")
    for t in rows:
        lines.append(f"- `{t['id']}` ({t.get('kind', 'job')}{', ' + t['priority'] if t.get('priority') else ''}): {t['name']} — {t.get('purpose') or t.get('writes', '')}")
    lines.append(T_END)
    return "\n".join(lines)


def jobs_of(skill: str, jobs: list) -> list[dict]:
    return [j for j in jobs if skill in j.get("skills", [])]


def when(j: dict) -> str:
    if j.get("every_hours"):
        return f"every {j['every_hours']} h"
    if j.get("every_days"):
        return f"every {j['every_days']} days"
    if j.get("event") and not (j.get("time") or j.get("times")):
        return {"first_run": "first run", "new_transcript": "new transcript"}.get(j["event"], j["event"])
    t = ", ".join(j.get("times") or [j.get("time", "")])
    days = "/".join(j.get("days") or []) or "daily"
    m = {"first_monday": " (first Monday)", "last_sunday": " (last Sunday)", "last_day": " (last day of the month)"}.get(j.get("monthly", ""), "")
    return f"{days} {t}{m}" + (" + first run" if j.get("event") == "first_run" else "")


def spec(a: dict, gd_names: dict, jobs: list, tools: dict) -> str:
    b = a["box"]
    gds = ", ".join(f"{g} {gd_names.get(g, '')}" for g in a["gd"])
    never = [s.strip() for s in re.split(r"(?<=\.)\s+", a.get("never", "")) if s.strip()]
    desc = f"{a['id']} {a['name']}. {a['why'][:1].upper() + a['why'][1:]}. Runs: " + "; ".join(f"{r[0]} {r[2]}" for r in a["runs"]) + " (account time)."
    js = jobs_of(a["skill"], jobs)
    jt = table(["Job (team/jobs.json)", "Kind", "When (account time)", "Output", "Checker"],
               [[j["id"], j["kind"], when(j), " / ".join(j["output"]) if isinstance(j.get("output"), list) else j.get("output", "(Python)"), j.get("check", "-")] for j in js]) if js else "- Used inside other jobs (see section 2)."
    kn = ""
    if a.get("knowledge"):
        kn = "\nKnowledge it must read before working (`02_Common_Teams/knowledge/README.md`):\n\n" + table(["Knowledge (repo root paths)", "Used for"], [[f"`{f}`", u] for f, u in a["knowledge"]]) + "\n"
    out_fmt = "\n".join(a.get("out_format", []))
    return f"""---
name: {a['skill']}
description: {json.dumps(desc[:1000], ensure_ascii=False)}
---

# {a['id']} {a['name']}

<!-- Generated from team/roster.json by tools/build_team_docs.py. Edit team/src/roster_src.py, not this file. -->

## Owner box (1 minute)

| | |
| --- | --- |
| **What it does** | {b['does']} |
| **What you give** | {b['give']} |
| **What you get** | {b['get']} |
| **Your approval** | {b['approval']} |
| **When you hear from it** | {b['tell']} |

## 1. Job and growth deliverable

- **Job:** {a['why']}.
- **Feeds deliverables:** {gds} (see `team/DELIVERABLES.md`).
- **Number it owns (KPI):** {a['kpi']}

## 2. Who runs it

- Agent: **{a['agent']}** (`agents/{a['agent']}.md`), model **{a['model']}**.
- Appointed by: the LI Manager, through the queue, priority {a['prio']} (`agents/li-manager.md` section 2). Reviewed by the LI Manager with this file's section 8.

## 3. When and how often (account time)

{table(["Run", "Trigger", "Time (account time)", "Max"], a["runs"])}

{jt}

- Skip rule: {a.get('skip', '-')}
- Limits: {a.get('limits', '-')}

## 4. Inputs from the system

{table(["Input", "Where", "Needed?"], a["sys_in"])}
{kn}
{tools_block(tools, skill=a['skill'])}

Missing required input: the job is parked as NEED (never guessed) and the LI Manager is told which setup step fixes it.

## 5. Inputs from the owner

{table(["What", "Where", "When"], a["own_in"])}

## 6. Steps

{chr(10).join(f"{i}. {p(s)}" for i, s in enumerate(a["steps"], 1))}

## 7. Output

Files: `{p(a['out_path'])}`. Outputs stay in `accounts/<a>/linkedin/` on the owner's machine (never in git).

```
{p(out_fmt)}
```

## 8. Quality checks

Code: {p(a.get('code_check', '-'))}

LI Manager review (work is rejected if any is false):
{bullets(a['done'])}

Common mistakes this role avoids:
{bullets(a['mistakes'])}

## 9. Approvals

{table(["Item", "Approval"], a["approvals"])}

## 10. Reporting and escalation

{table(["Situation", "Who is told", "When"], a["escal"])}

## 11. Errors and recovery

- First failure: one retry in the same slot with the failure note. A second failure: blocked until the next slot. The same failure 3 times in 7 days: loop, frozen until the LI Manager or the owner clears it (`smm.runner clear --platform linkedin`).
- A platform limit (no API scheduling, a 429 rate limit, a product not approved yet, a member post that cannot be read back) is not an error: stop, report, change the plan.
- Missing data is written "not available" with the reason, never as 0 or a guess.

## 12. Learning

{bullets(a['learning'])}

## 13. Never

{bullets(never)}
- Not its job: {'; '.join(a['not_do']) if a['not_do'] else '-'}
- Post, upload, send, reply or delete anything (only the Python senders do, after the owner's yes).
"""


def deliverables(r: dict) -> str:
    rows = [[d[0], d[1], d[2], d[3], d[4], ", ".join(d[5]) or "-", d[6], d[7]] for d in r["deliverables"]]
    return ("# LinkedIn deliverables (generated from team/roster.json)\n\n"
            + table(["ID", "Deliverable", "What", "When (account time)", "Owner skill", "Inputs from", "Owner action", "Where"], rows) + "\n")


def schedule(jobs: list) -> str:
    rows = [[j["id"], j["kind"], j.get("agent", "python"), when(j), ", ".join(j.get("needs", [])) or "-", ", ".join(j.get("skills", [])) or "-"] for j in jobs]
    return ("# LinkedIn schedule (generated from team/jobs.json; times in the account's timezone)\n\n"
            "Every job runs from the hourly tick (`python3 -m smm.cue tick --account <a>`, one shared AI budget with Instagram, YouTube and Facebook).\n\n"
            + table(["Job", "Kind", "Agent", "When", "Needs", "Skills"], rows) + "\n")


def approvals_doc(r: dict) -> str:
    rows = [[a["id"], a["name"], x[0], x[1]] for a in r["agents"].values() for x in a["approvals"]]
    return ("# LinkedIn approvals (generated from team/roster.json)\n\nOne list for every platform: `python3 -m smm.cue approvals --account <a>`; "
            "record his own words with `python3 -m smm.approve --platform linkedin --account <a> yes|no|edit ...` (pack mode D-23: `list --pack <day>`).\n\n"
            + table(["Skill", "Name", "Item", "Approval"], rows) + "\n")


def owner_io(r: dict) -> str:
    rows = [[a["id"], a["box"]["give"], a["box"]["get"]] for a in r["agents"].values()]
    return ("# What the owner gives and gets (generated from team/roster.json)\n\n" + table(["Skill", "You give", "You get"], rows) +
            "\n\n## Owner steps only LinkedIn can do\n\n- The LinkedIn developer app(s) and their products (Share on LinkedIn, Sign In with OpenID Connect, "
            "Advertising API for Postiz; a NEW app for the Community Management API with the Page super admin's verification); connecting the host and the Page in Postiz; "
            "the tokens (set_secret.py); publishing the newsletter, every post routed 'by hand' and every hand reply; person tags and Collaborative Post invites "
            "(only after the guest's yes); profile and Page edits (headline, About, Featured, Page tagline and button); Live and Events; all comments on other "
            "people's posts (the daily list), connection requests and DMs (no API, never automated).\n")


def escalation(r: dict) -> str:
    rows = [[a["id"], e[0], e[1], e[2]] for a in r["agents"].values() for e in a["escal"]]
    return "# Escalation (generated from team/roster.json)\n\n" + table(["Skill", "Situation", "Who is told", "When"], rows) + "\n"


def skills_index(r: dict) -> str:
    rows = [[a["id"], f"`{a['skill']}`", a["name"], a["agent"]] for a in r["agents"].values()]
    return ("# LinkedIn skills (32 jobs, LI-00 to LI-31)\n\nOne file per job, generated from `team/roster.json` (`tools/build_team_docs.py`). "
            "Installed into Claude Code as `.claude/skills/<name>/SKILL.md` by `python3 -m smm_core.install 06_LinkedIn`.\n\n"
            + table(["ID", "Skill", "Name", "Agent"], rows) + "\n")


def inject(text: str, block: str) -> str:
    if T_START in text:
        a, rest = text.split(T_START, 1)
        return a + block + rest.split(T_END, 1)[1]
    head, sep, body = text.partition("\n---\n")
    return head + sep + "\n" + block + "\n" + body if sep else text + "\n\n" + block + "\n"


def cross_check(r: dict, jobs: list, tools: dict) -> list[str]:
    bad = []
    skills = {a["skill"] for a in r["agents"].values()}
    if len(skills) != 32:
        bad.append(f"{len(skills)} skills in the roster (32 expected)")
    for a in r["agents"].values():
        if a["agent"] not in AGENT_FILES:
            bad.append(f"{a['id']}: agent {a['agent']} has no agents/ file")
        for g in a["gd"]:
            if g not in {d[0] for d in r["deliverables"]}:
                bad.append(f"{a['id']}: unknown deliverable {g}")
    for j in jobs:
        for s in j.get("skills", []) + j.get("review_skills", []):
            if s not in skills:
                bad.append(f"job {j['id']}: unknown skill {s}")
        if j["kind"] == "ai" and j.get("agent") not in AGENT_FILES:
            bad.append(f"job {j['id']}: unknown agent {j.get('agent')}")
        if j.get("check") and not (TEAM / "tools" / f"{j['check']}.py").exists():
            bad.append(f"job {j['id']}: checker tools/{j['check']}.py missing")
        if j["kind"] == "py" and j["cmd"][0] != "publish" and not (TEAM / j["cmd"][0]).exists():
            bad.append(f"job {j['id']}: {j['cmd'][0]} missing")
    for t in tools["tools"] + tools.get("jobs", []):
        for s in t.get("used_by", {}).get("skills", []):
            if s not in skills:
                bad.append(f"tool {t['id']}: unknown skill {s}")
        for ag in t.get("used_by", {}).get("agents", []):
            if ag not in AGENT_FILES:
                bad.append(f"tool {t['id']}: unknown agent {ag}")
    return bad


def build() -> dict[Path, str]:
    r, jobs, tools = load()
    gd = {d[0]: d[1] for d in r["deliverables"]}
    files = {TEAM / "skills" / f"{a['skill']}.md": spec(a, gd, jobs, tools) for a in r["agents"].values()}
    files[TEAM / "skills" / "README.md"] = skills_index(r)
    files[TEAM / "team" / "DELIVERABLES.md"] = deliverables(r)
    files[TEAM / "team" / "SCHEDULE.md"] = schedule(jobs)
    files[TEAM / "team" / "APPROVALS.md"] = approvals_doc(r)
    files[TEAM / "team" / "OWNER_IO.md"] = owner_io(r)
    files[TEAM / "team" / "ESCALATION.md"] = escalation(r)
    for ag in sorted(AGENT_FILES):
        f = TEAM / "agents" / f"{ag}.md"
        if f.exists():
            files[f] = inject(f.read_text(encoding="utf-8"), tools_block(tools, agent=ag))
    return files


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="change nothing; fail if a file is out of date")
    a = ap.parse_args(argv)                            # V3 C-18: --help or a typo never writes
    argv = ["--check"] if a.check else []
    r, jobs, tools = load()
    bad = cross_check(r, jobs, tools)
    files = build()
    if "--check" in argv:
        stale = [f.relative_to(TEAM).as_posix() for f, t in files.items() if not f.exists() or f.read_text(encoding="utf-8") != t]
        for b in bad + [f"out of date: {s} (run tools/build_team_docs.py)" for s in stale]:
            print(b)
        return 1 if bad or stale else 0
    for f, t in files.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t, encoding="utf-8")
    for b in bad:
        print("WARN", b)
    print(f"wrote {len(files)} files")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
