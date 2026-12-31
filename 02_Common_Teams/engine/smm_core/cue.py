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
    python3 -m smm.cue decide    --account A yes CPK-<day>-<hash> [--skip ids]   the owner's ONE yes for the combined
                                                          approval list (D-32): one id over every team's pack id and media
                                                          hashes; refused (new id) when anything changed since it was shown
    python3 -m smm.cue decide    --account A yes --packs PK-..,PK-.. [--skip ids]   the same, naming each team's pack
    python3 -m smm.cue questions --account A              every team's open owner questions (e.g. YouTube guest research's
                                                          Missing info, GQ-...), each with its id
    python3 -m smm.cue done      --account A <question id> ["<answer>"]   the owner answers (or, without an answer, clears)
                                                          one question; routed to the team that asked it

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
from datetime import date, datetime, timedelta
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
    stamp = fileio.utcnow().astimezone(profile.TZ) if not now else fileio.parse_time(now).astimezone(profile.TZ)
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
    b = budget(account, stamp)
    merged[sections()[2]].append(M("report.budget", p0=b['used'], p1=b['per_day'], p2=b['per_tick']))
    for ln in capacity_lines(account, stamp.date()) + capacity_lines(account, stamp.date() + timedelta(days=1)):
        merged[sections()[1]].append("- " + ln)             # V3 L1-H1: today's and tomorrow's timed work vs the cap
    for p in ps:                                         # V3 R7-B/R8-M1: a daily-update/pack that could not run today is
        for t_, jid in protected_not_done(account, p, stamp):    # told that evening, never moved to tomorrow in silence
            why, detail = not_done_reason(account, p, stamp, jid)  # with its real cause (round 2 L2-L1)
            merged[sections()[1]].append("- " + M(why, p0=p.name, p1=jid, p2=f"{t_ // 60:02d}:{t_ % 60:02d}",
                                                  p3=(stamp.date() + timedelta(days=1)).isoformat(), p4=detail))
        for jid, day, at in protected_late(account, p, stamp):
            asleep = _slept_through(account, p, day)       # round 3 B R3-L2: the real reason when the PC was off
            merged[sections()[1]].append("- " + M("cue.prot_late_asleep" if asleep else "cue.prot_late", p0=p.name, p1=jid, p2=day, p3=at))
        for jid, day in protected_dropped(account, p, stamp):
            n_ = pack_made(account, p, day) if jid == "pack" else 0
            merged[sections()[1]].append("- " + (M("cue.prot_dropped_made", p0=p.name, p1=jid, p2=day, p3=n_) if n_ else
                                                  M("cue.prot_dropped", p0=p.name, p1=jid, p2=day)))
        for t_, jid in yesterday_open(account, p, stamp):   # V3 final B F-M2: yesterday's, not run yet (no evening report
            merged[sections()[1]].append("- " + M("cue.prot_still_open", p0=p.name, p1=jid,    # while the PC was off)
                                                  p2=(stamp.date() - timedelta(days=1)).isoformat(),
                                                  p3=f"{(t_ + 1440) // 60:02d}:{(t_ + 1440) % 60:02d}"))
    from smm_core import approval as _ap                   # round 3 C3-7: the account's STOP / owner-PIN lines open To do,
    top = _ap.todo_top(d, stamp)                           # above every team heading (removed where a team repeated them)
    if top:
        todo = [ln for ln in merged[sections()[1]] if ln not in top]
        merged[sections()[1]] = top + [ln for i, ln in enumerate(todo)
                                       if not (ln.startswith("### ") and (i + 1 >= len(todo) or todo[i + 1].startswith("### ")))]
    lines = [f"# CUE report — {brand} — {stamp:%Y-%m-%d %H:%M} {profile.tz_label(stamp)}",
             f"Platforms: {', '.join(p.name for p in ps) or M('report.no_platform', p0=account)}"
             + (f" ({M('cue.not_built', p0=', '.join(not_built(account)))})" if not_built(account) else ""), ""]
    for k in sections():
        lines.append(f"## {k}")
        lines += merged[k] or [M("cue.7677b79c")]
        lines.append("")
    lines.append(f"**{M('report.next_script')}**")
    return "\n".join(lines) + "\n"


COMBINED_LOG = "cue_packs.csv"          # accounts/<a>/board/cue_packs.csv: every combined pack shown and decided (D-32)
COMBINED_FIELDS = ["time", "id", "event", "by", "members", "items", "why"]


def _board(account: str) -> Path:
    return acc_dir(account) / "board"


def combined_id(members: list[tuple[str, str, list[str]]], day: str) -> str:
    """CPK-<day>-<12 hex>: ONE id over every team's pack (platform, pack id, and each item's id, sha256 and media hash).
    The team pack ids already digest the exact versions and their media bytes (D-23, VERIFY_YT B3); the item lines are
    in too, so any changed, added or removed item, or swapped media, gives a new id."""
    import hashlib
    body = "\n".join(f"{p}|{pk}|{'|'.join(sorted(items))}" for p, pk, items in sorted(members))
    return f"CPK-{day}-{hashlib.sha256(body.encode()).hexdigest()[:12]}"


def _pack_listing(p: platforms.Platform, account: str, day: str, when: list[str]) -> tuple[str, list[str], int] | None:
    """(pack id, item lines 'P-id:<sha12>:<media8>', post count) of one team's day pack, or None."""
    pr = _run(p, "smm_core.approve", ["--account", account, "list", "--pack", day] + when)
    m = re.search(r"^Pack (PK-\S+) \((\d+) post", pr.stdout or "", re.M)
    if not m:
        return None
    items = []
    for line in (pr.stdout or "").splitlines():
        im = re.match(r"^\s+(P-[0-9a-f]+)\s.*?sha256:([0-9a-f]+)\s+media:(\S*)", line)
        if im:
            items.append(f"{im.group(1)}:{im.group(2)}:{im.group(3)}")
    return m.group(1), items, int(m.group(2))


def combined_members(account: str, now: str | None = None) -> list[tuple[str, str, list[str]]]:
    """[(platform id, team pack id, item lines)] of every day pack in the combined approval list right now."""
    when = ["--now", now] if now else []
    if (profile.load(acc_dir(account)).get("approval_mode") or "pack") != "pack":
        return []
    out = []
    for p in team(account):
        r = _run(p, "smm_core.approve", ["--account", account, "list"] + when)
        body = r.stdout or ""
        for day in _pack_days(body):
            got = _pack_listing(p, account, day, when)
            if got:
                out.append((p.id, got[0], got[1]))
    return out


def _pack_days(body: str) -> list[str]:
    return sorted({d for line in body.splitlines() if re.match(r"^P-[0-9a-f]{6,}\s+post\b", line) and "EXPIRED" not in line
                   for d in re.findall(r"\b20\d\d-\d\d-\d\d\b", line.split("sha256:")[0] + " " + line.partition("  pack:")[2])})


def _log_combined(account: str, cid: str, event: str, members, by: str = "", why: str = "") -> None:
    p = _board(account) / COMBINED_LOG
    p.parent.mkdir(parents=True, exist_ok=True)
    rows = fileio.read_rows(p)
    if event == "shown" and any(r.get("id") == cid and r.get("event") == "shown" for r in rows):
        return                                       # shown again unchanged: one row is enough
    rows.append({"time": fileio.utcnow().isoformat(timespec="seconds"), "id": cid, "event": event, "by": by,
                 "members": ";".join(f"{pid}:{pk}" for pid, pk, _ in members),
                 "items": ";".join(f"{pid}/{x}" for pid, _, its in members for x in its), "why": why[:300]})
    fileio.write_rows(p, COMBINED_FIELDS, rows)


def _today(account: str, now: str | None) -> str:
    profile.activate(acc_dir(account))
    t = fileio.parse_time(now) if now else fileio.utcnow()
    return t.astimezone(profile.TZ).date().isoformat()


def approvals(account: str, now: str | None = None) -> str:
    """ONE list across platforms; in pack mode (D-23) also each day's pack id, and ONE combined id for all of them (D-32),
    so the owner's one yes is one exact, auditable item."""
    out, all_packs, members, all_lines = [], [], [], []
    when = ["--now", now] if now else []
    pack_mode = (profile.load(acc_dir(account)).get("approval_mode") or "pack") == "pack"
    for p in team(account):
        r = _run(p, "smm_core.approve", ["--account", account, "list"] + when)
        body = (r.stdout or r.stderr).strip() or M("cue.e7b9ef64")
        out += [f"## {p.name}", body]
        packs = []
        for day in _pack_days(body) if pack_mode else []:
            got = _pack_listing(p, account, day, when)
            if got:
                packs.append(f"  {got[0]}  {got[2]} post(s)  ({day})")
                members.append((p.id, got[0], got[1]))
        if packs:
            out += [M("cue.packs")] + packs
            all_packs += [x.split()[0] for x in packs]
            all_lines += packs
        out.append("")
    if all_packs:                                   # ONE approval for the whole list, across platforms: ONE id (D-23, D-28, D-32)
        cid = combined_id(members, _today(account, now))
        _log_combined(account, cid, "shown", members)
        out.append(M("cue.combined", p0=cid, p1=len(all_packs), p2=sum(int(x.split()[1]) for x in all_lines), p3=account))
        out.append("")
    qs = questions(account, now)
    if qs:                                          # the owner's open questions, answered in the same chat (smm.cue done)
        out.append(M("cue.questions_head", p0=len(qs)))
        out += [f"  {q['id']}  [{q['platform']}] {q.get('about', '')}: {q['text']}" for q in qs[:20]]
        out.append(M("cue.questions_how", p0=account))
        out.append("")
    for folder, why in platforms.broken().items():
        out.append(M("cue.broken_team", p0=folder, p1=why[:160]))
    if not_built(account):
        out.append(M("cue.not_built", p0=", ".join(not_built(account))))
    return "\n".join(out) + "\n" if out else "No platform enabled.\n"


def questions(account: str, now: str | None = None) -> list[dict]:
    """Every team's open owner questions [{id, text, about, platform}] (smm_core.questions in each team's process)."""
    out = []
    for p in team(account):
        r = _run(p, "smm_core.questions", ["--account", account, "list", "--json"] + (["--now", now] if now else []), timeout=300)
        try:
            out += [dict(q, platform=p.id) for q in json.loads((r.stdout or "[]").strip().splitlines()[-1] or "[]")]
        except (ValueError, IndexError):
            continue
    return out


def done(account: str, qid: str, answer: str = "", by: str = "owner-chat", now: str | None = None) -> tuple[int, str]:
    """The owner's answer (or, without one, a clear) for one question, routed to the team whose list has the id."""
    owners = [q["platform"] for q in questions(account, now) if q["id"] == qid.strip()]
    if len(owners) != 1:
        return 1, (M("cue.q_unknown", p0=qid) if not owners else M("cue.q_many", p0=qid, p1=len(owners)))
    p = platforms.get(owners[0])
    r = _run(p, "smm_core.questions", ["--account", account, "done", qid.strip(), "--by", by] + (["--answer", answer] if answer else [])
             + (["--now", now] if now else []))
    return r.returncode, f"[{p.name}] " + ((r.stdout or "") + (r.stderr or "")).strip()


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
    combined, members = "", []
    cids = [x.strip() for x in ([item] + packs.split(",")) if x.strip().startswith("CPK-")]
    if cids:                                              # the ONE combined id (D-32): exactly the list he was shown
        if cmd != "yes" or len(cids) != 1 or (packs and any(not x.strip().startswith("CPK-") for x in packs.split(",") if x.strip())):
            return 2, M("cue.cpk_yes_only")
        members = combined_members(account, now)
        m = re.fullmatch(r"CPK-(\d{4}-\d{2}-\d{2})-[0-9a-f]{12}", cids[0])
        want = combined_id(members, m.group(1)) if members and m else ""
        if not members or want != cids[0]:
            _log_combined(account, cids[0], "refused", members, by, "changed since shown" + (f"; now {want}" if want else "; nothing waiting"))
            return 1, M("cue.cpk_changed", p0=cids[0], p1=account) + (" " + M("cue.cpk_now", p0=want) if want else "")
        combined = cids[0]
        packs = ",".join(pk for _, pk, _ in members)
    ids = [x.strip() for x in packs.split(",") if x.strip()] if packs else [item]
    if not ids or not all(ids):
        return 2, M("cue.decide_needs_id")
    routed = []
    for iid in ids:                                       # check every id first: all or nothing (VERIFY_YT B15)
        owners = owner_of(account, iid, now)
        if len(owners) != 1:
            out.append(M("cue.id_unknown", p0=iid) if not owners else M("cue.id_many", p0=iid, p1=", ".join(p.name for p in owners)))
            rc = 1
        routed.append((iid, owners[0] if len(owners) == 1 else None))
    if rc:
        if len(ids) > 1:
            out.append(M("cue.nothing_recorded"))
        return rc, "\n".join(out)
    done_packs = []
    for iid, p in routed:
        if rc and combined:
            break                                         # all or nothing: never record the rest after one team refused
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
        if r.returncode == 0 and iid.startswith("PK-"):
            done_packs.append((iid, p))
    if combined and rc:                                   # one team refused (its pack changed meanwhile): take the others back
        for iid, p in done_packs:
            u = _run(p, "smm_core.approve", ["--account", account, "undo", "--pack", iid, "--by", "cue", "--why", f"{combined} incomplete"] + when)
            out.append(f"[{p.name}] " + ((u.stdout or "") + (u.stderr or "")).strip())
        out.append(M("cue.nothing_recorded"))
    if combined:
        _log_combined(account, combined, "yes" if not rc else "refused (undone)", members, by,
                      ("skip " + skip if skip else "") + ("; " + why if why else ""))
        out.append(M("cue.cpk_recorded" if not rc else "cue.cpk_not_recorded", p0=combined, p1=account, p2=COMBINED_LOG))
    return rc, "\n".join(out)


def calendar(account: str, days: int = 7, now: datetime | None = None) -> str:
    """Scheduled posts (each platform's board/published.csv scheduled_at; dry runs from published_dryrun.csv, marked) per day, in the account's timezone."""
    d = acc_dir(account)
    profile.activate(d)
    now = now or fileio.utcnow().astimezone(profile.TZ)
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
    today = (now or fileio.utcnow().astimezone(profile.TZ)).astimezone(profile.TZ).date().isoformat()
    used = {}
    for p in team(account):
        s = fileio.load_json(d / p.data_dir / "board" / "runner_state.json", {}) or {}
        if not s:                                           # damaged: the last good copy (runner.load_state restores it)
            s = fileio.load_json(R.backup_of(d / p.data_dir / "board" / "runner_state.json"), {}) or {}
        used[p.id] = max(int((s.get("runs_today") or {}).get(today, 0) or 0), R.ai_runs_logged(d / p.data_dir, today))
    per_day = int(prof.get("ai_runs_per_day") or R.PER_DAY)
    per_tick = int(prof.get("ai_runs_per_tick") or R.PER_TICK)
    return {"date": today, "per_day": per_day, "per_tick": per_tick, "used": sum(used.values()), "by_platform": used,
            "left": max(0, per_day - sum(used.values()))}


def capacity(account: str, day: date | None = None) -> dict:
    """The AI runs every team's timed jobs need that day, against the day cap (V3 L1-H1). protected = daily-updates,
    packs, the packs' inputs and the platforms' own (protected_ids; a feeder with needs only when it will run); timed =
    every timed job that will run (a job with needs only when it ran in the last 26 h or its needs are met). Planned at
    00:00 of the day, before anything ran."""
    from smm_core import runner as R
    d = acc_dir(account)
    prof = profile.load(d)                               # read only: never changes the active profile (round 2 L2-4)
    tz = profile._zone(profile.tz_name(prof))
    day = day or fileio.utcnow().astimezone(tz).date()
    local = datetime(day.year, day.month, day.day, tzinfo=tz)
    per_day = int(prof.get("ai_runs_per_day") or R.PER_DAY)
    by = {}
    for p in team(account):
        st = _state(d / p.data_dir / "board" / "runner_state.json")
        prot = {jid for _, jid in _prot_slots(account, p.id, local)}
        n_prot = n_timed = 0
        for _, jid in timed_slots(p.id, day):
            j = _job(p.id, jid)
            if j.get("monthly"):
                continue
            if jid in prot:
                n_prot += 1
                n_timed += 1
            elif will_run(st, p.id, jid, local + timedelta(days=1)) or not j.get("needs"):
                n_timed += 1
        by[p.id] = {"protected": n_prot, "timed": n_timed}
    need_p, need_t = sum(v["protected"] for v in by.values()), sum(v["timed"] for v in by.values())
    return {"date": day.isoformat(), "per_day": per_day, "protected": need_p, "timed": need_t, "by_platform": by,
            "over": need_p > per_day, "tight": need_t > per_day}


def capacity_lines(account: str, day: date | None = None) -> list[str]:
    """The owner's line when the day's timed work does not fit the cap: never dropped in silence (V3 L1-H1)."""
    c = capacity(account, day)
    parts = ", ".join(f"{PLATFORM_NAMES.get(k, k)} {v['protected']}/{v['timed']}" for k, v in c["by_platform"].items())
    if c["over"]:
        return [M("cue.cap_over", p0=c["date"], p1=c["protected"], p2=c["per_day"], p3=parts)]
    if c["tight"]:
        return [M("cue.cap_tight", p0=c["date"], p1=c["timed"], p2=c["per_day"], p3=c["protected"], p4=parts)]
    return []


def rotation(ps: list, when: datetime) -> list:
    """The teams in tick order: the first team moves on by one every hour AND every day, so no team always waits behind
    the others for the shared AI budget (E2E 29 Dec 2026; VERIFY_FB M6: with 3 teams and 24 ticks a day, an hourly-only
    rotation gave the same order at the same hour every day)."""
    if not ps:
        return []
    k = (int(when.timestamp() // 3600) + int(when.timestamp() // 86400)) % len(ps)
    return ps[k:] + ps[:k]


DAYS3 = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


_SLOTS: dict = {}
_STATE: dict = {}


def _state(path: Path) -> dict:
    """A team's runner_state, read once until the file changes (V3 R7-5: the tick asks many times per team)."""
    try:
        st = path.stat()
        k = (st.st_mtime_ns, st.st_size)
    except OSError:
        return {}
    hit = _STATE.get(path)
    if hit and hit[0] == k:
        return hit[1]
    v = fileio.load_json(path, {}) or {}
    if not v:                                               # damaged: the last good copy (runner.load_state restores it)
        from smm_core import runner as R
        v = fileio.load_json(R.backup_of(path), {}) or {}
    _STATE[path] = (k, v)
    return v
DUE_WINDOW_MIN = 120


def timed_slots(pid: str, day: date) -> list[tuple[int, str]]:
    """[(minute of the day, job id)] of the team's timed AI jobs on that day (jobs.json time/times, days)."""
    key = (pid, day.weekday())
    if key in _SLOTS:
        return _SLOTS[key]
    out = []
    try:
        jobs = (fileio.load_json(platforms.get(pid).folder / "team" / "jobs.json", {}) or {}).get("jobs", [])
    except SystemExit:
        jobs = []
    for j in jobs:
        if j.get("kind") == "py" or j.get("every_hours") or j.get("every_days") or (j.get("days") and DAYS3[day.weekday()] not in j["days"]):
            continue
        for tm in ([j["time"]] if j.get("time") else []) + list(j.get("times") or []):
            try:
                hh, mm = str(tm).split(":")
                out.append((int(hh) * 60 + int(mm), j["id"]))
            except (ValueError, KeyError):
                continue
    _SLOTS[key] = sorted(out)
    return _SLOTS[key]


_JOBS: dict = {}


def _job(pid: str, jid: str) -> dict:
    if pid not in _JOBS:
        try:
            _JOBS[pid] = {j["id"]: j for j in (fileio.load_json(platforms.get(pid).folder / "team" / "jobs.json", {}) or {}).get("jobs", [])}
        except SystemExit:
            _JOBS[pid] = {}
    return _JOBS[pid].get(jid, {})


def reserve_ahead(account: str, p, local: datetime) -> int:
    """The team's timed AI jobs still ahead today that will really run (V3 R4-B: reserving every slot starved untimed
    work): a job with no needs (it always runs), or one with needs (new comments, new input, ...) that ran in the last
    26 h; monthly jobs are left out (their day rule is the runner's). Counted per slot."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    m = local.hour * 60 + local.minute
    n = 0
    for t, jid in timed_slots(p.id, local.date()):
        j = _job(p.id, jid)
        if t <= m or j.get("monthly"):
            continue
        if j.get("needs"):
            last = fileio.parse_time((jobs.get(jid) or {}).get("last_ok") or "")
            if last is None or local - last > timedelta(hours=26):
                continue
        n += 1
    return n


def timed_due(account: str, p, local: datetime, only: tuple = ()) -> int:
    """The team's timed AI jobs whose slot today has passed and that have not run since (from its runner_state)."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    m = local.hour * 60 + local.minute
    n = 0
    for t, jid in timed_slots(p.id, local.date()):
        if t > m or t <= m - DUE_WINDOW_MIN or (only and jid not in only):   # a slot of the last 2 hours only
            continue
        slot = local.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
        last = fileio.parse_time((jobs.get(jid) or {}).get("last_run") or "")
        if last is None or last < slot:
            n += 1
    return n


def day_shares(per_day: int, ids: list) -> dict:
    """Each team's fair part of the day's AI runs (the remainder goes to the first teams in the fixed team order)."""
    n = max(1, len(ids))
    return {pid: per_day // n + (1 if i < per_day % n else 0) for i, pid in enumerate(ids)}


STARVE_H = 3            # a team with pending AI work gets a run at least every STARVE_H hours while the day has runs
PROTECTED_JOBS = ("daily-update", "pack")   # end-of-day jobs: their runs are kept from every earlier job (V3 R5-H1)


FEED_FRESH_H = 26       # a feeder with needs and no needs_met answer counts when it ran OK in the last 26 h


def protected_ids(pid: str, day: date) -> set[str]:
    """The team's protected timed AI jobs that day (V3 L1-H1/L1-M2): its daily-update and pack, the platform's own
    (platform.json "protected_jobs", e.g. LinkedIn's newsletter), and every timed job the pack needs that day (its
    `after` chain with a slot at or before the pack's: captions or packaging, Monday's research, Sunday's plan). A hold
    for a pack that does not cover its inputs starves the pack; so its inputs are held, planned back from its slot."""
    key = ("prot", pid, day.weekday())
    if key in _SLOTS:
        return _SLOTS[key]
    times: dict = {}
    for t, jid in timed_slots(pid, day):
        times.setdefault(jid, []).append(t)
    try:
        extra = [x for x in (platforms.get(pid).raw.get("protected_jobs") or []) if isinstance(x, str)]
    except SystemExit:
        extra = []
    out = {j for j in (*PROTECTED_JOBS, *extra) if j in times}
    for b in [j for j in out if j in PROTECTED_JOBS]:
        last, seen = max(times[b]), set()
        stack = list(_job(pid, b).get("after") or [])
        while stack:
            d = stack.pop()
            if d in seen:
                continue
            seen.add(d)
            if d in times and min(times[d]) <= last and not _job(pid, d).get("monthly"):
                out.add(d)
            stack += list(_job(pid, d).get("after") or [])
    _SLOTS[key] = out
    return out


def will_run(st: dict, pid: str, jid: str, local: datetime) -> bool:
    """A protected job is held only when it will really run: the daily-update and pack always (as before); a feeder or
    platform job without needs always; one with needs when the runner's last tick found them met (runner_state
    needs_met), or, before any such answer, when it ran OK in the last FEED_FRESH_H hours."""
    if jid in PROTECTED_JOBS or not _job(pid, jid).get("needs"):
        return True
    met = (st.get("needs_met") or {}).get(jid)
    if met is not None:
        return bool(met)
    last = fileio.parse_time(((st.get("jobs") or {}).get(jid) or {}).get("last_ok") or "")
    return last is not None and local - last <= timedelta(hours=FEED_FRESH_H)


def _prot_slots(account: str, pid: str, local: datetime) -> list[tuple[int, str]]:
    """[(slot minute, job)] of today's protected jobs that will really run."""
    st = _state(acc_dir(account) / platforms.get(pid).data_dir / "board" / "runner_state.json") if account else {}
    prot = protected_ids(pid, local.date())
    return [(t, jid) for t, jid in timed_slots(pid, local.date()) if jid in prot and (not account or will_run(st, pid, jid, local))]


def protected_ahead(pid: str, local: datetime, account: str = "") -> int:
    """The team's protected slots still ahead today (later than now): daily-update, pack, the pack's inputs, the
    platform's own (protected_ids); with no account only the daily-update and pack."""
    m = local.hour * 60 + local.minute
    if not account:
        return sum(1 for t, jid in timed_slots(pid, local.date()) if t > m and jid in PROTECTED_JOBS)
    return sum(1 for t, jid in _prot_slots(account, pid, local) if t > m)


def protected_open(account: str, p, local: datetime) -> tuple[int, int]:
    """(ahead, due): the team's daily-update / pack slots of today that have not ended OK yet. ahead = later than now;
    due = passed and not OK (never run, or failed and waiting for its retry; V3 R6-L1), counted until midnight, not
    only for 2 h (R6-M1: after a wake at 23:05 FB's 20:45 update must still beat every unprotected job)."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    m = local.hour * 60 + local.minute
    ahead = due = 0
    counted = set()
    for t, jid in _prot_slots(account, p.id, local):
        counted.add(jid)
        if t > m:
            ahead += 1
            continue
        slot = local.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
        js = jobs.get(jid) or {}
        ok = fileio.parse_time(js.get("last_ok") or "")
        if ok is not None and ok >= slot:
            continue                                     # done today
        if _settled(jobs, p.id, jid, slot):
            continue                                     # V3 R7-1: skipped (input unchanged), waiting, declined: not due
        due += 1
    extra = [b for b in blockers_due(st, local) if b not in counted]
    return ahead, due + len(yesterday_open(account, p, local)) + len(extra)


def blockers_due(st: dict, local: datetime) -> list[str]:
    """Round 8 (B R7-M2): jobs that today's protected pack/update is WAITING for and that are due now (a missed weekly
    plan after a long sleep, a packaging run that lost its hour). The runner records them each tick; CUE gives them a
    fixed run like the protected job itself, so a lower-priority job of another team never takes their hour."""
    out = []
    for b in st.get("prot_blockers") or []:
        at = fileio.parse_time(str((b or {}).get("at") or ""))
        if at is None or not (timedelta(0) <= local - at <= timedelta(hours=2)):
            continue
        ok = fileio.parse_time((((st.get("jobs") or {}).get(b.get("id")) or {}).get("last_ok")) or "")
        if ok is None or ok < at:
            out.append(str(b.get("id")))
    return out


def protected_dropped(account: str, p, local: datetime) -> list[tuple[str, str]]:
    """[(job, day)] of a daily-update / pack of the day before yesterday that never ended OK and whose LATE_WINDOW has
    closed: said once in the report (V3 final B F-L2: a pack line must not vanish without 'not done')."""
    from smm_core import runner as R
    if not account:
        return []
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    begun = _begun(st, local)
    if begun is None:
        return []
    out = []
    for back in (1, 2):
        d = local - timedelta(days=back)
        for t, jid in _prot_slots(account, p.id, d.replace(hour=23, minute=59)):
            if jid not in R.PER_DAY_JOBS:
                continue
            slot = d.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
            if not (R.LATE_WINDOW <= local - slot < R.LATE_WINDOW + timedelta(hours=24)) or slot < begun:
                continue
            js = jobs.get(jid) or {}
            if _done_for(js, slot) or _settled(jobs, p.id, jid, slot) or d.date().isoformat() in _output_days(account, p, jid):
                continue                                  # round 6 B R5-L1: its output file is the proof that survives
            out.append((jid, d.date().isoformat()))       # a state lost without a backup
    return out


def _output_days(account: str, p, jid: str) -> list[str]:
    from smm_core import runner as R
    try:
        job = next((j for j in (fileio.load_json(p.folder / "team" / "jobs.json", {}) or {}).get("jobs", []) if j.get("id") == jid), {})
    except SystemExit:
        job = {}
    return R.output_days(acc_dir(account) / p.data_dir, dict(job, id=jid)) if job or jid in R.PER_DAY_OUTPUT else []


def pack_made(account: str, p, day: str) -> int:
    """Posts in the pack folder of that day (round 6 B R5-M2: a pack review that never ran is not 'nothing was made')."""
    return len(list((acc_dir(account) / p.data_dir / "pack").glob(f"*/{day}/post_*.md")))


def _begun(st: dict, local: datetime) -> datetime | None:
    """When the team started. A state restored after damage without 'started' (round 3 B R3-M4) started long ago."""
    b = fileio.parse_time(st.get("started") or "")
    if b is None and st.get("state_restored"):           # a state restored after damage (runner.load_state now also
        return local - timedelta(days=30)                # writes 'started'; this covers a state restored before that)
    return b


def _done_for(js: dict, slot: datetime, runs_too: bool = False) -> bool:
    """Did this per-day job run FOR the slot's day? By the day record the runner keeps (round 3 B R3-M2); an older state
    without it falls back to 'an OK run after the slot'."""
    if "done_days" in js:
        return slot.date().isoformat() in (js.get("done_days") or [])
    last = fileio.parse_time(js.get("last_ok") or "") or (fileio.parse_time(js.get("last_run") or "") if runs_too else None)
    return last is not None and last >= slot


def yesterday_open(account: str, p, local: datetime) -> list[tuple[int, str]]:
    """[(slot minute - 1440, job)] of YESTERDAY's daily-update / pack that never ended OK and are still within the runner's
    LATE_WINDOW (V3 final B F-M1: after a night asleep they run first at wake, late; never dropped)."""
    from smm_core import runner as R
    if p.id not in [q.id for q in platforms.built()] or not account:
        return []
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    begun = _begun(st, local)
    if begun is None:
        return []                                         # a team that never started has no yesterday to catch up
    y = local - timedelta(days=1)
    out = []
    for t, jid in _prot_slots(account, p.id, y.replace(hour=23, minute=59)):
        if jid not in R.PER_DAY_JOBS:
            continue
        slot = y.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
        if local - slot >= R.LATE_WINDOW or slot < begun:
            continue
        js = jobs.get(jid) or {}
        if _done_for(js, slot, runs_too=True):
            continue
        if _settled(jobs, p.id, jid, slot):
            continue
        out.append((t - 1440, jid))
    return out


def protected_not_done(account: str, p, local: datetime) -> list[tuple[int, str]]:
    """[(slot minute, job)] of the team's daily-update/pack whose slot today has passed and that is not done today."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    m = local.hour * 60 + local.minute
    out = []
    last_tick = fileio.parse_time(st.get("last_tick") or "")
    for t, jid in _prot_slots(account, p.id, local):
        if t > m:
            continue
        slot = local.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
        js = jobs.get(jid) or {}
        ok = fileio.parse_time(js.get("last_ok") or "")
        tried = fileio.parse_time(js.get("last_run") or "")
        failed_now = js.get("status") == "failed" and tried is not None and tried >= slot
        waiting = str(js.get("settled_why") or js.get("waiting") or "").startswith("waiting")
        if ok is not None and ok >= slot:
            continue
        ms = js.get("missed") or {}
        ms_at = fileio.parse_time(ms.get("at") or "")
        if ms_at is not None and ms_at >= slot and ms.get("why") in ("day_cap", "hour_cap", "held_for_timed"):
            out.append((t, jid))                      # V3 final B F-M2: it had work but no run left: always told
            continue
        if _settled(jobs, p.id, jid, slot) and not waiting:
            continue                                  # nothing to do today (no input, unchanged): not a failure
        if waiting and not _blocking_inputs(st, p.id, jid, local):
            continue                                  # round 2 L2-M1: it waits for inputs that have nothing to do today
                                                      # (no YouTube edits, so no packaging): nothing to pack, not late
        passed = (last_tick is not None and last_tick >= slot) or local - slot > timedelta(minutes=70)
        if failed_now or waiting or passed:           # its fixed run has passed without OK, or it waits for an input
            out.append((t, jid))                      # that did not come (V3 L1-H1/M1): told that evening
    return out


def _blocking_inputs(st: dict, pid: str, jid: str, local: datetime) -> list[str]:
    """The inputs (`after` chain, slots today) of this job that have not ended OK today and WILL run (their needs met, or
    none): what it really waits for. Empty = its inputs have nothing to do today."""
    jobs = st.get("jobs") or {}
    today = {j: t for t, j in timed_slots(pid, local.date())}
    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
    out, seen, stack = [], set(), list(_job(pid, jid).get("after") or [])
    while stack:
        d = stack.pop()
        if d in seen:
            continue
        seen.add(d)
        if d in today:
            ok = fileio.parse_time((jobs.get(d) or {}).get("last_ok") or "")
            sw = str((jobs.get(d) or {}).get("settled_why") or "")
            done = ok is not None and ok >= midnight
            idle = sw.startswith(("nothing to do", "input unchanged")) or not will_run(st, pid, d, local)
            if not done and not idle:
                out.append(d)
        stack += list(_job(pid, d).get("after") or [])
    return out


def not_done_reason(account: str, p, local: datetime, jid: str) -> tuple[str, str]:
    """(message key, detail) for a protected job in protected_not_done, from its real cause (round 2 L2-L1): it waits
    for an input that will run, its run failed, or the day's runs are used up; else it waits for a free run."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    js = (st.get("jobs") or {}).get(jid) or {}
    deps = _blocking_inputs(st, p.id, jid, local)
    if deps and str(js.get("settled_why") or js.get("waiting") or "").startswith("waiting"):
        return "cue.prot_input", ", ".join(sorted(deps))
    if int(budget(account, local)["left"]) <= 0 or js.get("wait_why") == "day_cap":
        return "cue.prot_no_budget", ""                 # failed or not: no run is left today for it
    if js.get("status") == "failed":
        return "cue.prot_failed", str(js.get("note") or "")[:80]
    return "cue.prot_waiting", ""


def _slept_through(account: str, p, day: str) -> bool:
    """True when an offline gap (PC off or asleep) covers the evening of that day (its update slots)."""
    from smm_core import runner as R
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    try:
        d = datetime.fromisoformat(day).replace(tzinfo=profile.TZ)
    except ValueError:
        return False
    for a, b in R.offline_gaps(st):
        for t, _ in timed_slots(p.id, d.date()):
            sl = d.replace(hour=t // 60, minute=t % 60)
            if a <= sl <= b:
                return True
    return False


def protected_late(account: str, p, local: datetime) -> list[tuple[str, str, str]]:
    """[(job, the day it was for, when it ran)]: a daily-update/pack that ran today before today's slot because
    yesterday's run failed or had no run left: shown "late from <date>" (V3 R8-M1)."""
    st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
    jobs = st.get("jobs") or {}
    out = []
    yday = local.date() - timedelta(days=1)
    for t, jid in timed_slots(p.id, local.date()):
        if jid not in protected_ids(p.id, local.date()):
            continue
        js = jobs.get(jid) or {}
        ok, prev = fileio.parse_time(js.get("last_ok") or ""), fileio.parse_time(js.get("prev_ok") or "")
        today_slot = local.replace(hour=t // 60, minute=t % 60, second=0, microsecond=0)
        ys = [x for x, j2 in timed_slots(p.id, yday) if j2 == jid]
        if not ok or not ys:
            continue
        y_slot = today_slot - timedelta(days=1) + timedelta(minutes=ys[-1] - t)
        if ok.astimezone(profile.TZ).date() == local.date() and ok < today_slot and (prev is None or prev < y_slot):
            out.append((jid, yday.isoformat(), ok.astimezone(profile.TZ).strftime("%H:%M")))
    for jid, v in (st.get("late_runs") or {}).items():        # V3 L1-M1: recorded by the runner at the catch-up, so
        at = fileio.parse_time((v or {}).get("at") or "")      # today's own run later does not hide it
        if at is not None and at.astimezone(profile.TZ).date() == local.date() and jid not in [x[0] for x in out]:
            out.append((jid, str(v.get("for", "")), at.astimezone(profile.TZ).strftime("%H:%M")))
    return out


def _settled(jobs: dict, pid: str, jid: str, slot: datetime) -> bool:
    """A daily-update/pack the runner settled after its slot (nothing to do, waiting) stays settled only until one of
    its dependencies ends OK again later that day (R8-2: new media at 17:00, packaging runs, the pack is due again)."""
    js = jobs.get(jid) or {}
    settled = fileio.parse_time(js.get("settled_at") or "")
    if settled is None or settled < slot or js.get("status") == "failed":
        return False
    for dep in _job(pid, jid).get("after") or []:
        dep_ok = fileio.parse_time((jobs.get(dep) or {}).get("last_ok") or "")
        if dep_ok is not None and dep_ok > settled:
            return False
    return True


def protected_due_slots(account: str, all_teams: list, local: datetime) -> list[tuple[int, str]]:
    """[(slot minute, team)] of every daily-update/pack due now and not done today, oldest slot first."""
    out = []
    for p in all_teams:
        ahead, due = protected_open(account, p, local)
        if due:
            m = local.hour * 60 + local.minute
            late = [t for t, _ in yesterday_open(account, p, local)]
            slots = sorted(t for t, jid in _prot_slots(account, p.id, local) if t <= m)
            out += [(t, p.id) for t in (late + slots)[-due:]]
            out += [(m, p.id)] * max(0, due - len(late + slots))    # round 8: a due blocker of today's pack
    return sorted(out)


def last_timed_hour(pid: str, day) -> int:
    sl = timed_slots(pid, day)
    return max((t // 60 for t, _ in sl), default=-1)


def holds(start_or_b: dict, ids: list, fair: dict, due_now: dict, later: dict, local: datetime, account: str = "") -> dict:
    """What each team holds back from the others today (V3 R5-B; exact integers, never scaled or rounded):
    its timed AI jobs still to run (due now + ahead that will really run) up to its fair share left (its daily-update
    and pack always), and until 2 h after its last timed job at least its fair share left (so late untimed work, e.g.
    clips after an episode, still has its part)."""
    by = start_or_b.get("by_platform") or {}
    out = {}
    for q in ids:
        timed = int(due_now.get(q, 0)) + int(later.get(q, 0))
        fair_left = max(0, fair[q] - int(by.get(q, 0)))
        prot = protected_ahead(q, local, account)
        hard = max(min(prot, timed), min(timed, fair_left))      # timed jobs past its fair share do not lock others out
        floor = fair_left if local.hour <= last_timed_hour(q, local.date()) + 2 else 0   # (its daily-update/pack always)
        out[q] = {"timed": hard, "hold": max(hard, floor)}
    return out


def room_for(b: dict, pid: str, h: dict) -> int:
    """Untimed AI runs this team may start now: the day left minus every other team's hold and its own timed jobs, or
    at least its own fair share left beyond its timed jobs (never into anyone's timed holds), so two quiet teams never
    block each other with their floors (V3 R5-M1)."""
    left = int(b["left"])
    shared = left - h[pid]["timed"] - sum(v["hold"] for q, v in h.items() if q != pid)
    own = min(h[pid]["hold"] - h[pid]["timed"], left - sum(v["timed"] for v in h.values()))
    return max(0, shared, own)


def hour_plan(start: dict, all_teams: list, due_now: dict, later: dict, order: list, starving: dict | None = None,
              prot_due: dict | None = None) -> dict:
    """THE budget rule (V3 R4/R5-B; D-07 caps: per day, and per_tick per clock hour):
      1. every team holds, as exact integers: its timed AI jobs still to run today (due now + ahead that will really
         run) and, until 2 h after its last timed job, at least its fair share left (holds());
      2. timed jobs due now run first in their hour (a team with a due daily-update/pack first of all), each team keeping
         room, in the hour and in the day, for the due jobs of the teams after it (more than the hour holds: they
         spill to the next hour, still today); the daily-update/pack runs still ahead today are never spent by
         anything earlier (PROTECTED_JOBS);
      3. a team that waited STARVE_H hours with pending work gets one run before other teams' timed backlog (after
         the due daily-update/pack); the rest of the hour goes to pending work, the team furthest behind its fair share; a team's untimed work may use only the day left minus every other team's
         hold and its own timed jobs (room_for).
    Returns {"order": [(team, give(tick_left) -> int)], "fair": {...}}."""
    ids = [p.id for p in all_teams]
    fair, by = day_shares(int(start["per_day"]), ids), start.get("by_platform") or {}
    ratio = {q: int(by.get(q, 0)) / max(1, fair[q]) for q in ids}
    starving = starving or {}
    prot_due = prot_due or {}
    teams = sorted(order, key=lambda p: (0 if prot_due.get(p.id) else 1, 0 if starving.get(p.id) else 1,
                                         0 if due_now.get(p.id) else 1, ratio[p.id]))
    out = []
    for i, p in enumerate(teams):
        later_due = sum(int(due_now.get(q.id, 0)) + (1 if starving.get(q.id) else 0) for q in teams[i + 1:])
        # (V3 L1-H1: with 4 teams all waiting at night, the first starving team kept the whole hour and the 4th waited
        # 4 hours; every later starving team keeps its one fair run of the hour)

        later_prot = sum(int(prot_due.get(q.id, 0)) for q in teams[i + 1:])

        def give(tick_left, day_left, p=p, later_due=later_due, later_prot=later_prot):
            own_prot, own_due = int(prot_due.get(p.id, 0)), int(due_now.get(p.id, 0))
            own_due += 1 if starving.get(p.id) else 0       # a starving team's one fair run counts like a due job
            return max(0, min(own_prot, tick_left, day_left),                        # its due daily-update/pack
                       min(own_due, tick_left - later_prot, day_left - later_prot),  # its due timed jobs, keeping the
                       min(tick_left - max(later_due, later_prot),                     # later ones
                           day_left - later_prot - max(0, later_due - later_prot)))
        out.append((p, give))
    return {"order": out, "fair": fair, "starving": starving}


def _waiting(account: str, pid: str) -> bool:
    st = _state(acc_dir(account) / platforms.get(pid).data_dir / "board" / "runner_state.json")
    return bool(int(st.get("ai_waiting") or 0))


def starving_teams(account: str, all_teams: list, local: datetime) -> dict:
    """{team: True} when it reported pending AI work last tick (runner_state ai_waiting) and none of its AI work (timed
    or not) has run for STARVE_H - 1 hours: so a team with pending work gets a run at least every STARVE_H hours."""
    out = {}
    for p in all_teams:
        st = _state(acc_dir(account) / p.data_dir / "board" / "runner_state.json")
        last = fileio.parse_time(st.get("last_ai_run") or "")
        out[p.id] = bool(int(st.get("ai_waiting") or 0)) and (last is None or local - last >= timedelta(hours=STARVE_H - 1))
        # (ticks are hourly: STARVE_H - 1 h since its last untimed run = at most STARVE_H hours of waiting)
    return out


def tick(account: str, fake: bool = False, now: str | None = None) -> int:
    """Each enabled platform's tick in turn, by hour_plan (the one budget rule); together they never pass the account's
    day cap and the per-tick cap per clock hour (D-07)."""
    rc = 0
    t = fileio.parse_time(now) if now else None
    start = budget(account, t)
    when0 = (t or fileio.utcnow().astimezone(profile.TZ)).astimezone(profile.TZ)
    hour_key = when0.strftime("%Y-%m-%dT%H")
    hs_path = acc_dir(account) / "cue_hour.json"                 # D-07's per-tick cap is per clock hour (V3 B-M1): the
    hs = fileio.load_json(hs_path, {}) or {}                      # teams' own run counters at the hour's first tick are
    if hs.get("hour") != hour_key or "start_used" not in hs:      # stored BEFORE any team starts; every later tick in
        hs = {"hour": hour_key, "start_used": int(start["used"])}  # the hour (a rerun, a restart after a crash) gets only
        fileio.atomic_write_json(hs_path, hs)                     # what is left, counted from the teams' counters
    tick_left = max(0, start["per_tick"] - max(0, int(start["used"]) - int(hs["start_used"])))
    del when0
    all_teams = team(account)
    _STATE.clear()
    when = t or fileio.utcnow().astimezone(profile.TZ)
    local = when.astimezone(profile.TZ)
    ids = [p.id for p in all_teams]
    plan = hour_plan(start, all_teams, {p.id: timed_due(account, p, local) for p in all_teams},
                     {p.id: reserve_ahead(account, p, local) for p in all_teams}, rotation(all_teams, when),
                     starving_teams(account, all_teams, local),
                     {p.id: protected_open(account, p, local)[1] for p in all_teams})
    # V3 R7-B: each due daily-update/pack gets a FIXED run of this hour before anything else (one each, oldest slot
    # first; more than the hour holds wait for the next hour, still today), and every open one (due or ahead) is taken
    # from the day budget first. The caps are absolute: no run ever passes 3 an hour or the day cap.
    reserved: dict = {}
    for _, q in protected_due_slots(account, all_teams, local):
        if sum(reserved.values()) < min(tick_left, int(start["left"])):
            reserved[q] = reserved.get(q, 0) + 1
    order = [x for x in plan["order"] if reserved.get(x[0].id)] + [x for x in plan["order"] if not reserved.get(x[0].id)]
    done_ids: set = set()
    for p, give in order:
        _STATE.clear()                                   # fresh after each team's run; cached within this step
        b = budget(account, t)
        po = {q.id: protected_open(account, q, local) for q in all_teams}
        own_res = min(reserved.get(p.id, 0), tick_left, int(b["left"]))
        later_res = sum(n for q, n in reserved.items() if q != p.id and q not in done_ids)
        prot_others = sum(a_ + d_ for q, (a_, d_) in po.items() if q != p.id)
        day_free = int(b["left"]) - prot_others - po[p.id][0] - max(0, po[p.id][1] - own_res) - own_res
        hour_free = tick_left - later_res - own_res
        extra = max(0, give(max(0, hour_free), max(0, day_free)))
        h = holds(b, ids, plan["fair"], {q.id: timed_due(account, q, local) for q in all_teams},
                  {q.id: reserve_ahead(account, q, local) for q in all_teams}, local, account)      # fresh after each team
        others = sum(v["hold"] for q, v in h.items() if q != p.id)        # never into another team's hold
        busy_floors = sum(v["hold"] - v["timed"] for q, v in h.items() if q != p.id and _waiting(account, q))
        fair_run = 1 if plan["starving"].get(p.id) and int(b["left"]) - busy_floors - \
            sum(v["timed"] for q, v in h.items() if q != p.id) >= 1 else 0   # from its own share or idle floors, never
                                                                              # another team's timed jobs or busy floor
        extra = max(0, min(extra, hour_free, day_free, max(int(b["left"]) - others - own_res, fair_run)))
        left = max(0, min(own_res + extra, tick_left, int(b["left"])))
        room = room_for(b, p.id, h)
        if room <= 0 and fair_run:
            room = 1                 # fairness: a team that waited STARVE_H hours with pending work gets one run from the
                                     # soft floors, never from the timed holds (V3 R5-M1)
        room = max(0, min(room, max(0, left - own_res)))   # its fixed protected run is never spent on other work
        why = ("day_cap" if int(b["left"]) <= 0 else "hour_cap" if hour_free <= 0 and not extra else
               "reserved" if room <= 0 or day_free <= 0 else "hour_cap")
        extra_env = {"SMM_AI_UNTIMED_ROOM": str(room), "SMM_AI_WHY": why,
                     **({"SMM_AI_PROTECTED_FIRST": str(own_res)} if own_res else {})}
        args = ["tick", "--account", account] + (["--fake"] if fake else []) + (["--now", now] if now else [])
        try:
            r = _run(p, "smm_core.runner", args, {"SMM_AI_BUDGET_LEFT": str(left), **extra_env}, timeout=int(os.environ.get("SMM_TEAM_TIMEOUT_S") or 3600))
        except (OSError, subprocess.SubprocessError) as e:      # one team that hangs or cannot start never stops the others
            print(f"[{p.name}] tick FAILED: {type(e).__name__}: {str(e)[:200]}")
            rc = rc or 1
            continue
        after = budget(account, t)
        tick_left -= max(0, after["used"] - b["used"])
        done_ids.add(p.id)
        print(f"[{p.name}] tick rc={r.returncode}; AI runs {b['used']} -> {after['used']} of {after['per_day']}")
        for line in [ln for ln in (r.stdout or "").splitlines() if ln.startswith("FAIL")][:8]:     # the hourly log shows what failed
            print("  " + line[:300])
        if r.returncode:
            print("  " + (((r.stderr or r.stdout).strip().splitlines() or [""])[-1])[:400])
            rc = rc or r.returncode
    return rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="smm.cue", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["platforms", "report", "approvals", "calendar", "tick", "budget", "decide", "questions", "done"])
    ap.add_argument("what", nargs="*", help="decide: yes|no|edit|show [<id>]; done: <question id> [answer]")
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
    if getattr(a, "fake", False):
        os.environ["SMM_FAKE"] = "1"
    from smm_core import clockgate
    if clockgate.refused(a.now, "cue --now", a.account):  # round 8: real clock only outside fake/test mode
        return 2
    old_now = os.environ.get("SMM_NOW")
    if a.now:                                             # round 8 (B R7-L1): every default 'now' below is the tick's
        os.environ["SMM_NOW"] = a.now
    try:
        return _main(a, ap)
    finally:                                              # never left behind for a caller in the same process (tests)
        if old_now is None:
            os.environ.pop("SMM_NOW", None)
        else:
            os.environ["SMM_NOW"] = old_now


def _main(a, ap) -> int:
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
    if a.cmd == "questions":
        qs = questions(a.account, a.now)           # round 8: the tick clock, not the wall clock
        for q in qs:
            print(f"{q['id']}  [{q['platform']}] {q.get('about', '')}: {q['text']}")
        if not qs:
            print(M("cue.no_questions"))
        return 0
    if a.cmd == "done":
        if not a.what:
            ap.error("done <question id> [answer]")
        rc, out = done(a.account, a.what[0], " ".join(a.what[1:]), a.by, a.now)
        print(out)
        return rc
    if a.cmd == "budget":
        t0 = fileio.parse_time(a.now) if a.now else None
        print(json.dumps({**budget(a.account, t0), "capacity": capacity(a.account, t0.astimezone(profile.TZ).date() if t0 else None)}, indent=1))
        for ln in capacity_lines(a.account, t0.astimezone(profile.TZ).date() if t0 else None):
            print(ln)
        return 0
    return tick(a.account, a.fake, a.now)


if __name__ == "__main__":
    sys.exit(main())
