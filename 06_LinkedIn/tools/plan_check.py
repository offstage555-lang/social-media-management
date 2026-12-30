#!/usr/bin/env python3
"""Checker for the LinkedIn weekly plan (li-08/09/10/11/12): plans/LI_plan_<date>.md. No AI. Exit 0 = PASS.

Title '# Weekly Plan — LI-10 — <YYYY-Www>'; a 'Cadence: host <n>, page <n>' line (at most the week's cadence from
li.cadence, LD-02); a slot table | # | Day | Time | Author | Kind | Topic | Source | Lane | with Author HOST | PAGE (LD-01),
Kind text | document | image | multi_image | video | poll | newsletter, Day Mon..Sun, Time HH:MM on the :45 lane inside
the posting window, Lane lane | adjacent | personal; at most one post per author a day (LD-02); host and Page counts
within the cadence; at most one poll (LP-12: polls at most monthly) and newsletters only by HOST; one 'Experiment:'
line (one variable); sections '## Crosspost plan', '## Last week's verdicts', '## Owner to-dos', '## Comment plan',
'## Counter-point / risk'. Warnings: the 80/10/10 lane mix (LP-02), fewer host than Page posts (LD-01: about 4 to 1).
"""
import re
import sys
from datetime import date
from pathlib import Path

import _common

KINDS = {"text", "document", "image", "multi_image", "video", "poll", "newsletter"}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
LANES = {"lane", "adjacent", "personal"}


def _window(li: Path | None) -> tuple[int, int]:
    from smm_core import publisher
    try:
        return publisher.window(li or Path("/nonexistent/linkedin"), "linkedin")
    except Exception:
        return 540, 1320


def check(text: str, li: Path | None = None) -> tuple[list[str], list[str]]:
    f, w = [], []
    m = re.search(r"^# Weekly Plan — LI-10 — (\d{4})-W(\d{2})\s*$", text, re.M)
    if not m:
        f.append("title must be '# Weekly Plan — LI-10 — <YYYY-Www>'")
    cm = re.search(r"^Cadence:\s*host\s*(\d+)\s*,\s*page\s*(\d+)", text, re.M | re.I)
    if not cm:
        f.append("missing 'Cadence: host <n>, page <n>' line (the week's cadence, li.cadence, LD-02)")
    rows = [r for r in text.splitlines() if re.match(r"^\|\s*\d+\s*\|", r)]
    if not rows:
        f.append("no slot rows (| 1 | Tue | 10:45 | HOST | text | ... |)")
    ws, we = _window(li)
    per: dict[tuple, int] = {}
    count = {"host": 0, "page": 0}
    lanes: dict[str, int] = {}
    polls = 0
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) < 8:
            f.append(f"slot row needs 8 columns: {r[:60]}")
            continue
        day, tm, author, kind, lane = c[1].lower()[:3], c[2], c[3].lower(), c[4].lower(), c[7].lower()
        if day not in DAYS:
            f.append(f"day '{c[1]}' (Mon..Sun)")
        if author not in ("host", "page"):
            f.append(f"author '{c[3]}' (HOST or PAGE, LD-01)")
            continue
        if kind not in KINDS:
            f.append(f"kind '{c[4]}' ({', '.join(sorted(KINDS))})")
        if kind == "newsletter" and author != "host":
            f.append("a newsletter is the HOST's (LD-07)")
        tmm = re.fullmatch(r"(\d{1,2}):(\d{2})", tm)
        if not tmm:
            f.append(f"time '{tm}' is not HH:MM")
        else:
            mins = int(tmm.group(1)) * 60 + int(tmm.group(2))
            if not ws <= mins <= we:
                f.append(f"{c[1]} {tm} is outside the posting window (D-24)")
            if int(tmm.group(2)) not in (45, 52):
                f.append(f"{c[1]} {tm}: LinkedIn posts sit on the :45 lane (V3 B-M3)")
        if kind == "newsletter":
            continue
        per[(day, author)] = per.get((day, author), 0) + 1
        count[author] += 1
        polls += kind == "poll"
        if lane in LANES:
            lanes[lane] = lanes.get(lane, 0) + 1
        else:
            f.append(f"lane '{c[7]}' (lane, adjacent or personal, LP-02)")
    for (d, a), n in per.items():
        if n > 1:
            f.append(f"{d.title()}: {n} {a.upper()} posts (max 1 a day per author, LD-02)")
    if cm:
        if count["host"] > int(cm.group(1)):
            f.append(f"{count['host']} HOST posts, above 'Cadence: host {cm.group(1)}'")
        if count["page"] > int(cm.group(2)):
            f.append(f"{count['page']} PAGE posts, above 'Cadence: page {cm.group(2)}'")
    if m and li is not None and cm:
        from li import cadence
        try:
            mon = date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
            if int(cm.group(1)) > cadence.per_week(li, "host", mon) or int(cm.group(2)) > cadence.per_week(li, "page", mon):
                f.append(f"'Cadence:' is above this week's cadence ({cadence.explain(li, mon)})")
        except ValueError:
            pass
    if polls > 1:
        f.append(f"{polls} polls in a week (at most one a month, LP-12)")
    total = sum(lanes.values())
    if total >= 4 and lanes.get("lane", 0) / total < 0.7:
        w.append(f"{lanes.get('lane', 0)} of {total} posts in the topic lane: keep about 80% in the lane (LP-02)")
    if count["page"] > count["host"] and count["host"]:
        w.append("more PAGE than HOST posts: the host is the main voice (LD-01, about 4 to 1)")
    if len(re.findall(r"^Experiment:", text, re.M)) != 1:
        f.append("exactly one 'Experiment:' line (one variable)")
    for s in ("## Crosspost plan", "## Last week's verdicts", "## Owner to-dos", "## Comment plan", "## Counter-point / risk"):
        if s not in text:
            f.append(f"missing section '{s}'")
    if re.search(r"\b(boost|sponsored|ads?)\b", text, re.I) and not re.search(r"\bno (boost|ads?|sponsored)\b", text, re.I):
        w.append("an ad or a boost in the plan: not in scope (LD-08)")
    return f, w


def main(argv=None) -> int:
    a = _common.checker_args(__doc__).parse_args(argv)
    _common.activate(a.file, a.root, a.account)
    p = Path(a.file).resolve()
    li = next((q for q in p.parents if q.name == "linkedin"), None)
    fails, warns = check(p.read_text(encoding="utf-8"), li)
    return _common.report("PLAN CHECK", fails, warns)


if __name__ == "__main__":
    sys.exit(main())
