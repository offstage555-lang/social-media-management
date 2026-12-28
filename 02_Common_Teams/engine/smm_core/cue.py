"""CUE, the main manager, across every platform (D-27). 0 tokens; reads and runs the platform teams' own commands.

    python3 -m smm.cue platforms --account A              which platform teams run for this account (built + enabled)
    python3 -m smm.cue report    --account A [--now T]    ONE report for all platforms: Done / To do / How / Problems
                                                          / the next-script question (owner_language)
    python3 -m smm.cue approvals --account A              ONE approval list (each platform's smm.approve list)
    python3 -m smm.cue calendar  --account A [--days 7]   ONE calendar: every scheduled post and upcoming job per day
    python3 -m smm.cue tick      --account A [--fake] [--now T]   each platform's hourly tick, sharing ONE AI-run budget
    python3 -m smm.cue budget    --account A              AI runs used today per platform and what is left

Every platform's runner runs in its own process with SMM_PLATFORM set (smm_core.platforms). The account's budget is
the profile's ai_runs_per_day (default the runner's PER_DAY, 40) and ai_runs_per_tick (default PER_TICK, 3) for ALL
platforms together (D-07). Approving stays per item or pack in each platform's
ledger; CUE only shows the combined list and records the owner's own words there (01_Main_Manager/CLAUDE.md).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json)
from smm_core import fileio, platforms, profile

SECTION_KEYS = ("report.done", "report.todo", "report.how", "report.issues")   # titles in the owner's language (messages)


def sections() -> list[str]:
    return [M(k) for k in SECTION_KEYS]


def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or platforms.REPO)


def acc_dir(account: str) -> Path:
    return root_dir() / "accounts" / fileio.check_account(account)


def team(account: str) -> list[platforms.Platform]:
    """Built platform teams the account's profile enables (a profile without platforms: the default platform)."""
    prof = profile.load(acc_dir(account))
    on = {k for k, v in (prof.get("platforms") or {}).items() if isinstance(v, dict) and v.get("enabled")}
    return [p for p in platforms.built() if p.id in on]


def _run(p: platforms.Platform, module: str, args: list[str], extra_env: dict | None = None, timeout: int = 3600):
    env = dict(os.environ, SMM_PLATFORM=p.id, **(extra_env or {}))
    env.setdefault("SMM_ROOT", str(root_dir()))
    return subprocess.run([sys.executable, "-m", module, *args], cwd=str(platforms.ENGINE), env=env,
                          capture_output=True, text=True, timeout=timeout)


def split_sections(text: str) -> dict[str, list[str]]:
    out, cur = {k: [] for k in sections()}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            name = m.group(1).strip()
            cur = next((k for k in sections() if name.lower().startswith(k.lower())), None)
            continue
        if cur and line.strip() and M("report.next_script") not in line:
            out[cur].append(line)
    return out


def report(account: str, now: str | None = None) -> str:
    d = acc_dir(account)
    prof = profile.activate(d)
    ps = team(account)
    stamp = datetime.now(profile.TZ) if not now else fileio.parse_time(now).astimezone(profile.TZ)
    brand = prof.get("brand_name") or account
    merged = {k: [] for k in sections()}
    for p in ps:
        args = ["report", "--account", account] + (["--now", now] if now else [])
        r = _run(p, "smm_core.runner", args)
        if r.returncode != 0:
            merged[sections()[3]].append(M("report.no_report", p0=p.name, p1=(r.stderr or r.stdout).strip()[-200:]))
            continue
        for k, lines in split_sections(r.stdout).items():
            if lines:
                merged[k].append(f"### {p.name}")
                merged[k] += lines
    b = budget(account)
    merged[sections()[2]].append(M("report.budget", p0=b['used'], p1=b['per_day'], p2=b['per_tick']))
    lines = [f"# CUE report — {brand} — {stamp:%Y-%m-%d %H:%M} {profile.tz_label(stamp)}",
             f"Platforms: {', '.join(p.name for p in ps) or M('report.no_platform', p0=account)}", ""]
    for k in sections():
        lines.append(f"## {k}")
        lines += merged[k] or [M("cue.7677b79c")]
        lines.append("")
    lines.append(f"**{M('report.next_script')}**")
    return "\n".join(lines) + "\n"


def approvals(account: str) -> str:
    out = []
    for p in team(account):
        r = _run(p, "smm_core.approve", ["--account", account, "list"])
        body = (r.stdout or r.stderr).strip() or M("cue.e7b9ef64")
        out += [f"## {p.name}", body, ""]
    return "\n".join(out) or "No platform enabled.\n"


def calendar(account: str, days: int = 7, now: datetime | None = None) -> str:
    """Scheduled posts (each platform's board/published.csv scheduled_at; dry runs from published_dryrun.csv, marked) per day, in the account's timezone."""
    d = acc_dir(account)
    profile.activate(d)
    now = now or datetime.now(profile.TZ)
    end = now + timedelta(days=days)
    rows = []
    for p in team(account):
        for fname, tag in (("published.csv", ""), ("published_dryrun.csv", " (dry run)")):
            for r in fileio.read_rows(d / p.data_dir / "board" / fname):
                t = fileio.parse_time(r.get("scheduled_at", ""))
                if t and now <= t <= end:
                    rows.append((t.astimezone(profile.TZ), p.name, (r.get("path") or r.get("file") or r.get("id", "")) + tag))
    rows.sort()
    lines = [f"# Calendar — {account} — next {days} days ({profile.tz_label(now)})", ""]
    day = None
    for t, pname, what in rows:
        if t.date() != day:
            day = t.date()
            lines.append(f"## {t:%a %d %b}")
        lines.append(f"- {t:%H:%M} {pname}: {what}")
    if not rows:
        lines.append("- nothing scheduled yet")
    return "\n".join(lines) + "\n"


def budget(account: str, now: datetime | None = None) -> dict:
    from smm_core import runner as R
    d = acc_dir(account)
    prof = profile.activate(d)
    today = (now or datetime.now(profile.TZ)).astimezone(profile.TZ).date().isoformat()
    used = {}
    for p in team(account):
        s = fileio.load_json(d / p.data_dir / "board" / "runner_state.json", {}) or {}
        used[p.id] = int((s.get("runs_today") or {}).get(today, 0))
    per_day = int(prof.get("ai_runs_per_day") or R.PER_DAY)
    per_tick = int(prof.get("ai_runs_per_tick") or R.PER_TICK)
    return {"date": today, "per_day": per_day, "per_tick": per_tick, "used": sum(used.values()), "by_platform": used,
            "left": max(0, per_day - sum(used.values()))}


def tick(account: str, fake: bool = False, now: str | None = None) -> int:
    """Each enabled platform's tick in turn; together they never pass the account's day and tick caps."""
    rc = 0
    t = fileio.parse_time(now) if now else None
    start = budget(account, t)
    tick_left = start["per_tick"]
    for p in team(account):
        b = budget(account, t)
        left = max(0, min(b["left"], tick_left))
        args = ["tick", "--account", account] + (["--fake"] if fake else []) + (["--now", now] if now else [])
        r = _run(p, "smm_core.runner", args, {"SMM_AI_BUDGET_LEFT": str(left)})
        after = budget(account, t)
        tick_left -= max(0, after["used"] - b["used"])
        print(f"[{p.name}] tick rc={r.returncode}; AI runs {b['used']} -> {after['used']} of {after['per_day']}")
        if r.returncode:
            print((r.stderr or r.stdout).strip()[-400:])
            rc = rc or r.returncode
    return rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="smm.cue", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["platforms", "report", "approvals", "calendar", "tick", "budget"])
    ap.add_argument("--account", required=True)
    ap.add_argument("--now")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args(argv)
    fileio.check_account(a.account)
    if a.cmd == "platforms":
        for p in team(a.account):
            print(f"{p.id}\t{p.name}\t{p.folder.name}")
        return 0
    if a.cmd == "report":
        print(report(a.account, a.now), end="")
        return 0
    if a.cmd == "approvals":
        print(approvals(a.account), end="")
        return 0
    if a.cmd == "calendar":
        print(calendar(a.account, a.days, fileio.parse_time(a.now) if a.now else None), end="")
        return 0
    if a.cmd == "budget":
        print(json.dumps(budget(a.account, fileio.parse_time(a.now) if a.now else None), indent=1))
        return 0
    return tick(a.account, a.fake, a.now)


if __name__ == "__main__":
    sys.exit(main())
