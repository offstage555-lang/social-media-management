"""The dry-run reviewer (`--fake` ticks and tests): a manager review that can FAIL, so the review -> redo loop is tested.

A real review is an agent (the IG Manager, the YT Manager, the auditor) reading the skill's section 8 and the knowledge
files. In a dry run no model runs, so this plays the reviewer with a small rubric taken from those rules, on top of the
team's own code checker (which the writer's output already passed):

    RR-20  the first spoken line / caption line opens with a greeting or filler ("hi", "welcome back", "so", "um")
    RR-05  a stack of asks (like + comment + share + follow): one CTA only
    D-25   the host's name keywords / hashtags missing where the host appears (PLAYBOOK §6a; the checker only WARNs)
    WARN   any other warning of the team's checker that cites a rule ID (e.g. YouTube RR-07: a title that opens with the
           guest's name); advice without a rule ID (title length, no caption file) passes, as a manager would let it

The dry-run writer makes a deliberately bad first version when SMM_FAKE_BAD names its job (comma separated, e.g.
"captions,scripts"): it passes the code checker but this review rejects it; the one redo (jobs.json redo_on) writes
the good version. Never used for a real account (fake ticks run on <account>_test with FAKE secrets only).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

GREETING = re.compile(r"^\W*(hi|hello|hey|welcome( back)?|so|um+|uh+|okay|ok|yeah|namaste)\b", re.I)
ASKS = re.compile(r"\b(like|comment|share|follow|subscribe)\b", re.I)
BAD_OPENER = "Hey everyone, welcome back! Like, comment, share and follow for more. "


def bad_wanted(job_id: str) -> bool:
    return job_id in [x.strip() for x in os.environ.get("SMM_FAKE_BAD", "").split(",") if x.strip()]


def first_time(marker_dir: Path, job_id: str) -> bool:
    """True once per job and folder: the first version is the bad one, the redo is good (marker checks/.fake_bad_<job>)."""
    m = Path(marker_dir) / f".fake_bad_{job_id}"
    if m.exists():
        return False
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text("the dry-run writer made the first version bad on purpose (SMM_FAKE_BAD)\n", encoding="utf-8")
    return True


def _first_line(text: str) -> str:
    for head in ("## Caption", "## Description", "## Script", "## Timed script"):
        if head in text:
            body = text.split(head, 1)[1].split("\n## ", 1)[0]
            for ln in body.splitlines():
                s = ln.strip()
                if s and not s.startswith(("|---", "| Time", "| ---")):
                    cells = [c.strip() for c in s.strip("|").split("|")]
                    if len(cells) > 2 and re.match(r"^\d+:\d\d", cells[0]):
                        s = cells[2]
                    return re.sub(r"^\[[^\]]+\]\s*", "", s).strip('"')
    m = re.search(r"^Hook:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def problems(text: str, warnings: list[str] | None = None) -> list[str]:
    """The reviewer's REJECT reasons for one file (each with its rule ID); [] = PASS."""
    out = []
    first = _first_line(text)
    if first and GREETING.search(first):
        out.append(f"RR-20 opens on a greeting or filler ({first[:40]!r}): start on the hook")
    head = next((h for h in ("## Caption", "## Description", "## Script", "## Timed script") if h in text), "")
    body = text.split(head, 1)[1].split("\n## ", 1)[0] if head else first
    if len(set(m.lower() for m in ASKS.findall(body))) >= 3:
        out.append("RR-05 a stack of asks (like/comment/share/follow): keep the one CTA")
    for w in warnings or []:                       # the manager rejects a checker warning that cites a rule (advice without one passes)
        rid = re.search(r"\b(RR-\d+|HK-\d+|YP-\d+|D-25)\b", w)
        if rid:
            out.append(w[:140] if w.startswith(rid.group(1)) else f"{rid.group(1)} {w[:120]}")
    return out


def post_problems(text: str, niche: str | None = None) -> list[str]:
    """A pack post: the code checker (FAIL lines), its warnings (host names, platform warnings) and the rubric."""
    from smm_core import checker
    fails = checker.check(text, niche)
    warns = [f"D-25 {w}" if "§6a" in w and "D-25" not in w else w for w in checker.name_warnings(text)]
    return [f"C7 checker: {f}" for f in fails] + problems(text, warns)


def pack_review(posts: list[Path], base: Path, niche: str | None = None) -> list[str]:
    """One line per post, the format verdict_check reads: '<rel>: PASS score 8 ...' or '<rel>: REJECT <rule> <fix>'."""
    lines = []
    for p in posts:
        rel = p.relative_to(base).as_posix()
        why = post_problems(p.read_text(encoding="utf-8", errors="ignore"), niche)
        lines.append(f"{rel}: REJECT {why[0]}" + (f"; {len(why) - 1} more" if len(why) > 1 else "") if why
                     else f"{rel}: PASS score 8 (HK-06, RR-68 ok)")
    return lines


def outputs_of(acc, job_id: str, pattern: str = "*") -> list[Path]:
    """The files the job's last run wrote (runner state), e.g. the scripts a draft review reads."""
    import fnmatch
    outs = (acc.state() if acc.state_file.exists() else {}).get("jobs", {}).get(job_id, {}).get("outputs", [])
    return [acc.root / o for o in outs if fnmatch.fnmatch(Path(o).name, pattern) and (acc.root / o).exists()]


def draft_review(job_id: str, date: str, files: list[Path], warn_fn=None) -> str:
    """A draft or interview review: 'Verdict: FAIL' with the rule IDs when any script breaks the rubric, else PASS."""
    bad = []
    for f in files:
        text = f.read_text(encoding="utf-8", errors="ignore")
        why = problems(text, list(warn_fn(f, text)) if warn_fn else [])
        bad += [f"- Fix: {f.name}: {w}" for w in why]
    if bad:
        ids = sorted(set(re.findall(r"\b(?:RR|HK|YP|D)-\d+\b", "\n".join(bad)))) or ["C7"]
        return (f"# {job_id} — {date}\nVerdict: FAIL ({', '.join(ids)})\n" + "\n".join(bad[:12])
                + "\n- Keep everything else as it is.\n")
    return (f"# {job_id} — {date}\nVerdict: PASS\nPREDICTED GOOD: the hook names the topic by 0:02 (HK-06); "
            "payoff at 55% (RR-68).\n")
