"""team/jobs.json is the one schedule: the roster (SCHEDULE.md, generated skills), the hand-written skills' section 3
and the workflows must give the same times, and every time-bound run must have a job (or say it is manual)."""
import json
import re
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]
HHMM = re.compile(r"\b([01]\d|2[0-3]):[0-5]\d\b")
DAY = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri", "Saturday": "Sat", "Sunday": "Sun"}


def jobs():
    return json.loads((TEAM / "team" / "jobs.json").read_text())["jobs"]


def times_for(skill):
    out = set()
    for j in jobs():
        if skill in j.get("skills", []) or skill in j.get("review_skills", []) and j.get("agent") == "auditor":
            for t in j.get("times") or ([j["time"]] if j.get("time") else []):
                for d in j.get("days") or ["*"]:
                    out.add((d, t))
    return out


def check_row(skill, trigger, when, where):
    if "manual" in trigger.lower() or "inside" in trigger.lower():
        return []
    have = times_for(skill)
    errs = []
    day = next((v for k, v in DAY.items() if k in when), "*")
    for t in HHMM.findall(when) and re.findall(r"\b\d\d:\d\d\b", when):
        if (day, t) not in have and ("*", t) not in have:
            errs.append(f"{where}: {skill} '{when}' has no job at {day} {t} (jobs.json: {sorted(have)})")
    return errs


def test_roster_times_match_jobs():
    r = json.loads((TEAM / "team" / "roster.json").read_text())
    errs = []
    for a in r["agents"].values():
        if a["skill"] in ("ig-00-team-management",):
            continue
        for run in a["runs"]:
            errs += check_row(a["skill"], run[1], run[2], a["id"])
    assert not errs, "\n".join(errs)


def test_hand_written_skill_section_3_matches_jobs():
    errs = []
    for f in sorted((TEAM / "skills").glob("ig-*.md")):
        t = f.read_text()
        if "Generated from team/roster.json" in t:
            continue
        sec = t.split("## 3.", 1)[1].split("\n## 4.", 1)[0]
        for row in sec.splitlines():
            c = [x.strip() for x in row.split("|")]
            if len(c) >= 5 and HHMM.search(c[3]) and c[1] not in ("Run", "---"):
                errs += check_row(f.stem, c[2], c[3], f.name)
    assert not errs, "\n".join(errs)


def test_workflows_name_the_job_times():
    wk = (TEAM / "workflows" / "WEEKLY_CYCLE.md").read_text()
    for jid, needle in (("scripts", "| Tue 10:00 | scripts"), ("draft-review", "| Tue 12:00 | draft-review"), ("captions", "| Daily 14:00 | captions"),
                        ("pack", "| Daily 16:00 | pack"), ("weekly-plan", "| Sun 10:00 | weekly-plan"), ("plan-review", "| Sun 12:00 | plan-review")):
        assert needle in wk, (jid, needle)


def test_ig_manager_section_3_matches_the_runner():
    t = (TEAM / "agents" / "ig-manager.md").read_text()
    sec = t.split("## 3.", 1)[1].split("\n## 4.", 1)[0]
    assert "smm.runner" in sec and "queue.json" not in t and "capacity.json" not in t
