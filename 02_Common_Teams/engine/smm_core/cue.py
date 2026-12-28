"""CUE, the main manager, across every platform (D-27). 0 tokens; reads and runs the platform teams' own commands.

    python3 -m smm.cue platforms --account A              which platform teams run for this account (built + enabled)
    python3 -m smm.cue report    --account A [--now T]    ONE report for all platforms: Done / To do / How / Problems
                                                          / the next-script question (owner_language)
    python3 -m smm.cue approvals --account A              ONE approval list (each platform's smm.approve list)
    python3 -m smm.cue calendar  --account A [--days 7]   ONE calendar: every scheduled post and upcoming job per day
    python3 -m smm.cue tick      --account A [--fake] [--now T]   each platform's hourly tick, sharing ONE AI-run budget
    python3 -m smm.cue budget    --account A              AI runs used today per platform and what is left
    python3 -m smm.cue decide    --account A yes|no|edit|show <id> [--why ..] [--file ..]   the owner's words for ONE item,
                                                          routed to the platform whose ledger has that id
    python3 -m smm.cue decide    --account A yes --packs PK-..,PK-.. [--skip ids]   the owner's ONE yes for the combined
                                                          approval list: every platform's pack, each recorded in its own ledger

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


PLATFORM_NAMES = {"instagram": "Instagram", "youtube": "YouTube", "facebook": "Facebook", "linkedin": "LinkedIn", "x": "X",
                  "others": "Others"}


def not_built(account: str) -> list[str]:
    """Platforms the profile enables that have no built team yet (CUE says so instead of skipping them silently)."""
    prof = profile.load(acc_dir(account))
    on = [k for k, v in (prof.get("platforms") or {}).items() if isinstance(v, dict) and v.get("enabled")]
    have = {p.id for p in platforms.built()}
    broken = " ".join(platforms.broken()).lower()          # a broken team is reported as broken, not as "not built" (B12)
    return [PLATFORM_NAMES.get(k, k) for k in on if k not in have
            and k not in broken and PLATFORM_NAMES.get(k, k).lower() not in broken]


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
    seen: set = set()
    for p in ps:
        args = ["report", "--account", account] + (["--now", now] if now else [])
        r = _run(p, "smm_core.runner", args)
        if r.returncode != 0:
            merged[sections()[3]].append(M("report.no_report", p0=p.name, p1=(((r.stderr or r.stdout).strip().splitlines() or [""])[-1])[:200]))
            continue
        for k, lines in split_sections(r.stdout).items():
            lines = [ln for ln in lines if not (k == sections()[1] and ln in seen)]   # an account-level to-do once, not per team
            seen.update(lines)
            if lines:
                merged[k].append(f"### {p.name}")
                merged[k] += lines
    for folder, why in platforms.broken().items():
        merged[sections()[3]].append("- " + M("cue.broken_team", p0=folder, p1=why[:160]))
    b = budget(account)
    merged[sections()[2]].append(M("report.budget", p0=b['used'], p1=b['per_day'], p2=b['per_tick']))
    lines = [f"# CUE report — {brand} — {stamp:%Y-%m-%d %H:%M} {profile.tz_label(stamp)}",
             f"Platforms: {', '.join(p.name for p in ps) or M('report.no_platform', p0=account)}"
             + (f" ({M('cue.not_built', p0=', '.join(not_built(account)))})" if not_built(account) else ""), ""]
    for k in sections():
        lines.append(f"## {k}")
        lines += merged[k] or [M("cue.7677b79c")]
        lines.append("")
    lines.append(f"**{M('report.next_script')}**")
    return "\n".join(lines) + "\n"


def approvals(account: str, now: str | None = None) -> str:
    """ONE list across platforms; in pack mode (D-23) also each day's pack id, so the owner answers one pack per day."""
    out, all_packs = [], []
    when = ["--now", now] if now else []
    pack_mode = (profile.load(acc_dir(account)).get("approval_mode") or "pack") == "pack"
    for p in team(account):
        r = _run(p, "smm_core.approve", ["--account", account, "list"] + when)
        body = (r.stdout or r.stderr).strip() or M("cue.e7b9ef64")
        out += [f"## {p.name}", body]
        days = sorted({d for line in body.splitlines() if re.match(r"^P-[0-9a-f]{6,}\s+post\b", line) and "EXPIRED" not in line
                       for d in re.findall(r"\b20\d\d-\d\d-\d\d\b", line.split("sha256:")[0] + " " + line.partition("  pack:")[2])})
        packs = []
        for day in days if pack_mode else []:
            pr = _run(p, "smm_core.approve", ["--account", account, "list", "--pack", day] + when)
            m = re.search(r"^Pack (PK-\S+) \((\d+) post", pr.stdout or "", re.M)
            if m:
                packs.append(f"  {m.group(1)}  {m.group(2)} post(s)  ({day})")
        if packs:
            out += [M("cue.packs")] + packs
            all_packs += [x.split()[0] for x in packs]
        out.append("")
    if all_packs:                                   # ONE approval for the whole list, across platforms (D-23, D-28)
        out.append(f"ONE yes for every pack above: python3 -m smm.cue decide --account {account} yes --packs {','.join(all_packs)}")
        out.append("")
    for folder, why in platforms.broken().items():
        out.append(M("cue.broken_team", p0=folder, p1=why[:160]))
    if not_built(account):
        out.append(M("cue.not_built", p0=", ".join(not_built(account))))
    return "\n".join(out) + "\n" if out else "No platform enabled.\n"


def owner_of(account: str, item: str, now: str | None = None) -> list[platforms.Platform]:
    """The platform team(s) whose ledger knows this item id (P-/W-/M-/R-...) or pack id (PK-<day|week>-<hash>)."""
    when = ["--now", now] if now else []
    m = re.fullmatch(r"PK-(\d{4}-W\d{2}|\d{4}-\d{2}-\d{2})-[0-9a-f]{8}", item.strip())
    hit = []
    for p in team(account):
        if m:
            r = _run(p, "smm_core.approve", ["--account", account, "list", "--pack", m.group(1)] + when)
            if re.search(rf"^Pack {re.escape(item.strip())} ", r.stdout or "", re.M):
                hit.append(p)
        else:
            r = _run(p, "smm_core.approve", ["--account", account, "show", item] + when)
            if r.returncode == 0:
                hit.append(p)
    return hit


def decide(account: str, cmd: str, item: str = "", packs: str = "", why: str = "", file: str = "", by: str = "owner-chat",
           skip: str = "", now: str | None = None) -> tuple[int, str]:
    """Route the owner's own words to the right team's ledger (never a default platform). Refused when the id is in no
    ledger, or (never in practice: ids are sha256-based) in two."""
    when = ["--now", now] if now else []
    out, rc = [], 0
    ids = [x.strip() for x in packs.split(",") if x.strip()] if packs else [item]
    if not ids or not all(ids):
        return 2, "decide needs an item id or --packs"
    routed = []
    for iid in ids:                                       # check every id first: all or nothing (VERIFY_YT B15)
        owners = owner_of(account, iid, now)
        if len(owners) != 1:
            out.append(f"REFUSED: {iid} is " + ("in no platform's list (list it again)" if not owners else
                                                 f"in {len(owners)} ledgers ({', '.join(p.name for p in owners)})"))
            rc = 1
        routed.append((iid, owners[0] if len(owners) == 1 else None))
    if rc:
        if len(ids) > 1:
            out.append("Nothing was recorded: list the approvals again and answer the new list.")
        return rc, "\n".join(out)
    for iid, p in routed:
        args = ["--account", account, cmd] + (["--pack", iid] if iid.startswith("PK-") else [iid]) + when
        if cmd in ("yes", "no", "edit"):
            args += ["--by", by]
        if why:
            args += ["--why", why]
        if file:
            args += ["--file", file]
        if skip and iid.startswith("PK-"):
            args += ["--skip", skip]
        r = _run(p, "smm_core.approve", args)
        rc = rc or r.returncode
        out.append(f"[{p.name}] " + ((r.stdout or "") + (r.stderr or "")).strip())
    return rc, "\n".join(out)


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
        try:
            r = _run(p, "smm_core.runner", args, {"SMM_AI_BUDGET_LEFT": str(left)}, timeout=int(os.environ.get("SMM_TEAM_TIMEOUT_S") or 3600))
        except (OSError, subprocess.SubprocessError) as e:      # one team that hangs or cannot start never stops the others
            print(f"[{p.name}] tick FAILED: {type(e).__name__}: {str(e)[:200]}")
            rc = rc or 1
            continue
        after = budget(account, t)
        tick_left -= max(0, after["used"] - b["used"])
        print(f"[{p.name}] tick rc={r.returncode}; AI runs {b['used']} -> {after['used']} of {after['per_day']}")
        for line in [ln for ln in (r.stdout or "").splitlines() if ln.startswith("FAIL")][:8]:     # the hourly log shows what failed
            print("  " + line[:300])
        if r.returncode:
            print("  " + (((r.stderr or r.stdout).strip().splitlines() or [""])[-1])[:400])
            rc = rc or r.returncode
    return rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="smm.cue", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["platforms", "report", "approvals", "calendar", "tick", "budget", "decide"])
    ap.add_argument("what", nargs="*", help="decide: yes|no|edit|show [<id>]")
    ap.add_argument("--packs", default="")
    ap.add_argument("--why", default="")
    ap.add_argument("--file", default="")
    ap.add_argument("--by", default=os.environ.get("SMM_APPROVER", "owner-chat"))
    ap.add_argument("--skip", default="")
    ap.add_argument("--account", required=True)
    ap.add_argument("--now")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args(argv)
    fileio.check_account(a.account)
    if a.cmd == "platforms":
        for p in team(a.account):
            print(f"{p.id}\t{p.name}\t{p.folder.name}")
        for name in not_built(a.account):
            print(f"-\t{name}\tnot built yet")
        for folder, why in platforms.broken().items():
            print(f"-\t{folder}\tbroken platform.json: {why[:120]}")
        return 0
    if a.cmd == "report":
        print(report(a.account, a.now), end="")
        return 0
    if a.cmd == "approvals":
        print(approvals(a.account, a.now), end="")
        return 0
    if a.cmd == "calendar":
        print(calendar(a.account, a.days, fileio.parse_time(a.now) if a.now else None), end="")
        return 0
    if a.cmd == "decide":
        if not a.what or a.what[0] not in ("yes", "no", "edit", "show"):
            ap.error("decide yes|no|edit|show <id>  (or: decide yes --packs PK-..,PK-..)")
        if a.what[0] == "no" and not a.why:
            ap.error("no needs --why (his reason becomes a lesson for the team)")
        rc, out = decide(a.account, a.what[0], a.what[1] if len(a.what) > 1 else "", a.packs, a.why, a.file, a.by, a.skip, a.now)
        print(out)
        return rc
    if a.cmd == "budget":
        print(json.dumps(budget(a.account, fileio.parse_time(a.now) if a.now else None), indent=1))
        return 0
    return tick(a.account, a.fake, a.now)


if __name__ == "__main__":
    sys.exit(main())
