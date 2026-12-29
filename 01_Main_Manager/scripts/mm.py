#!/usr/bin/env python3
"""CUE's own commands (01_Main_Manager skills mm-*). Read-only views over the team's real files, plus one writer
(decide). Standard library only; works on macOS, Linux, Windows and in the Claude Code cloud. 0 tokens.

  python3 01_Main_Manager/scripts/mm.py brief      --account A          the session picture (CUE report + approvals, every platform)
  python3 01_Main_Manager/scripts/mm.py needs      --account A          everything still missing (owner steps, tools, logins)
  python3 01_Main_Manager/scripts/mm.py intake     --account A          the ONE next thing to ask the owner, and what it unblocks
  python3 01_Main_Manager/scripts/mm.py priorities --account A          missed or stuck work (the CUE report's Problems part)
  python3 01_Main_Manager/scripts/mm.py evidence "<words>" --account A  the team's own files that mention the words, newest first
  python3 01_Main_Manager/scripts/mm.py numbers    --account A          followers, posting rate, reach and sends per 1,000 reach
  python3 01_Main_Manager/scripts/mm.py usage      --account A          AI runs in the last 7 days (logs/runs.csv) and the cap
  python3 01_Main_Manager/scripts/mm.py decide     --account A --decision "..." --why "..." [--source "..."]
        writes one line to accounts/A/<platform>/board/decisions.md (the owner's decision, in his words)

brief and priorities cover every enabled platform (smm_core.cue). The other commands read one platform team's files:
the default platform, or --platform <id> (youtube, ...). Everything is read from accounts/A/ (git-ignored) and the team's
team/*.json; nothing is sent anywhere. Owner-facing lines follow the profile's owner_language (messages catalogue).
"""
import argparse
import re
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "02_Common_Teams" / "engine"))
if "--platform" in sys.argv[1:-1]:                     # the platform team is chosen at import time (smm_core.platforms)
    import os
    os.environ["SMM_PLATFORM"] = sys.argv[sys.argv.index("--platform") + 1].lower()
from smm_core import cue, fileio, platforms, runner  # noqa: E402
from smm_core.messages import M  # noqa: E402

TEAM = platforms.active().folder
sys.path.insert(0, str(TEAM / platforms.active().raw.get("python_path", "src")))

ORDER = ["PROFILE", "Meta token", "Postiz", "Video", "Edited", "Input Master", "tools"]


def acc_of(name):
    return runner.Account(name)


def cmd_brief(a):
    print(cue.report(a.account))
    print(cue.approvals(a.account))
    return 0


def needs_list(acc):
    out = [("owner", n) for n in runner.owner_needs(acc)]
    ts = fileio.load_json(acc.board / "tools_status.json", {})
    for r in (ts or {}).get("tools", []) if isinstance(ts, dict) else []:
        if not r.get("ready") and r.get("priority") == "must" and r.get("action") not in ("later", "n/a"):
            out.append(("tool", f"{r.get('name')}: {r.get('note') or r.get('action')}"))
    st = acc.state()
    for jid, j in sorted(st.get("jobs", {}).items()):
        if j.get("status") == "need" and j.get("need"):
            out.append(("job", f"{jid} waits: {j['need'][:160]}"))
    return out


def cmd_needs(a):
    acc = acc_of(a.account)
    items = needs_list(acc)
    if not items:
        print(M("mm.nothing_missing"))
    for kind, text in items:
        print(f"- [{kind}] {text}")
    return 0


def cmd_intake(a):
    acc = acc_of(a.account)
    items = needs_list(acc)
    if not items:
        print("Nothing to ask the owner now.")
        return 0

    def rank(it):
        t = it[1].lower()
        for i, key in enumerate(ORDER):
            if key.lower() in t:
                return i
        return len(ORDER)
    items.sort(key=rank)
    kind, text = items[0]
    blocked = [jid for jid, j in acc.state().get("jobs", {}).items() if j.get("status") == "need" and j.get("need")
               and text.split(":")[0].lower()[:20] in j["need"].lower()]
    print(f"Ask now: {text}")
    if blocked:
        print(f"It unblocks: {', '.join(sorted(blocked))}")
    print(f"Then: {len(items) - 1} more item(s) (mm.py needs). Secrets only through set_secret.py in the owner's terminal.")
    return 0


def cmd_priorities(a):
    part = cue.split_sections(cue.report(a.account)).get(M("report.issues"), [])     # the owner's language (B: was Hinglish-only)
    print("\n".join(ln for ln in part if ln.strip()) or M("report.no_issues"))
    return 0


def cmd_evidence(a):
    acc = acc_of(a.account)
    words = [w.lower() for w in re.findall(r"[\w#@-]{3,}", a.words)]
    if not words:
        print("give 1-6 search words")
        return 2
    hits = []
    for sub in ("research", "analysis", "reports", "audits", "checks", "knowledge", "board/updates", "plans", "scripts"):
        for f in (acc.ig / sub).glob("**/*.md"):
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            low = text.lower()
            score = sum(low.count(w) for w in words)
            if not score:
                continue
            line = next((ln.strip() for ln in text.splitlines() if any(w in ln.lower() for w in words) and len(ln.strip()) > 20), "")
            hits.append((f.stat().st_mtime, score, f, line[:200]))
    dec = acc.board / "decisions.md"
    if dec.exists():
        for ln in dec.read_text(encoding="utf-8", errors="ignore").splitlines():
            if any(w in ln.lower() for w in words):
                hits.append((dec.stat().st_mtime + 1, 99, dec, ln[:200]))
    if not hits:
        print("No evidence in the team's files for these words. Say so, and start the job that finds out.")
        return 0
    for mt, _score, f, line in sorted(hits, key=lambda h: (-h[0], -h[1]))[: a.max]:
        when = datetime.fromtimestamp(mt).strftime("%Y-%m-%d")
        print(f"- ({f.relative_to(acc.ig).as_posix()}, {when}) {line}")
    return 0


def _num(v):
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


def cmd_numbers(a):
    acc = acc_of(a.account)
    d = acc.ig / "data"
    daily = fileio.read_rows(d / "IG_account_daily.csv")
    f = [(_num(r.get("followers")), r["date"]) for r in daily if _num(r.get("followers")) is not None]
    if f:
        now_v, day = f[-1]
        wk = next((v for v, dd in reversed(f) if dd <= (datetime.fromisoformat(day) - timedelta(days=7)).date().isoformat()), None)
        print(f"Followers: {now_v:,.0f} on {day}" + (f" ({now_v - wk:+,.0f} in 7 days)" if wk is not None else ""))
    else:
        print("Followers: not available (no data/IG_account_daily.csv yet: the Meta token is needed)")
    rows = fileio.read_rows(d / "IG_metrics.csv")
    cut = (datetime.now(timezone.utc) - timedelta(days=28)).isoformat()[:19]
    s24 = [r for r in rows if r.get("snapshot") == "S24" and r.get("published_at", "")[:19] >= cut and r.get("note") != "late"]
    posts = {r["post_id"] for r in rows if r.get("published_at", "")[:19] >= cut}
    print(f"Posts in the last 28 days: {len(posts)}")
    reach = [x for x in (_num(r.get("reach")) for r in s24) if x]
    if reach:
        sends = [(_num(r.get("shares")) or 0) / r_ * 1000 for r, r_ in ((r, _num(r.get("reach"))) for r in s24) if r_]
        print(f"S24 median reach: {statistics.median(reach):,.0f} ({len(reach)} posts); median sends per 1,000 reach: {statistics.median(sends):.1f}")
    else:
        print("S24 reach: not available yet (fewer than one on-time 24 h snapshot)")
    facts = runner.facts(acc)
    if facts:
        print("Facts: " + ", ".join(f"{k}={v}" for k, v in sorted(facts.items()) if not k.startswith("_") and k != "comments_total"))
    print("Source: accounts/<a>/instagram/data/ (IG-09) and hive/facts.json; numbers are never estimated here.")
    return 0


def cmd_usage(a):
    acc = acc_of(a.account)
    rows = fileio.read_rows(acc.ig / "logs" / "runs.csv")
    cut = (datetime.now(runner.TZ) - timedelta(days=7)).isoformat()
    ai = [r for r in rows if r.get("kind") == "ai" and r.get("time", "") >= cut]
    by_day = {}
    for r in ai:
        by_day[r["time"][:10]] = by_day.get(r["time"][:10], 0) + 1
    print(f"AI runs in the last 7 days: {len(ai)} (cap {runner.PER_TICK} a tick, {runner.PER_DAY} a day); "
          + ", ".join(f"{d}: {n}" for d, n in sorted(by_day.items())))
    fails = sum(1 for r in ai if r.get("ok") != "1")
    if fails:
        print(f"Of these {fails} failed (each failure costs a run; see the report's Problems part).")
    print("Python jobs are free (0 tokens) and not counted. Cost = the owner's Claude plan usage (D-05).")
    return 0


def cmd_decide(a):
    acc = acc_of(a.account)
    if not (a.decision and a.why):
        print("decide needs --decision and --why (the owner's own words)")
        return 2
    p = acc.board / "decisions.md"
    old = p.read_text(encoding="utf-8") if p.exists() else "# Owner decisions (CUE writes the owner's words; newest last)\n\n"
    line = (f"- {datetime.now(runner.TZ):%Y-%m-%d %H:%M} {runner.profile.tz_label()}: {a.decision.strip()} | why: {a.why.strip()}"
            + (f" | source: {a.source.strip()}" if a.source else "") + "\n")
    fileio.atomic_write_text(p, old + line)
    print(f"logged in {p.relative_to(acc.root).as_posix()}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mm.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["brief", "needs", "intake", "priorities", "evidence", "numbers", "usage", "decide"])
    ap.add_argument("words", nargs="?", default="")
    ap.add_argument("--account", required=True)
    ap.add_argument("--decision")
    ap.add_argument("--why")
    ap.add_argument("--source")
    ap.add_argument("--max", type=int, default=6)
    ap.add_argument("--platform", default=platforms.active_id(), help="the platform team for needs/intake/evidence/numbers/usage/decide")
    a = ap.parse_args(argv)
    try:
        fileio.check_account(a.account)
    except fileio.BadName as e:
        ap.error(str(e))
    return {"brief": cmd_brief, "needs": cmd_needs, "intake": cmd_intake, "priorities": cmd_priorities, "evidence": cmd_evidence,
            "numbers": cmd_numbers, "usage": cmd_usage, "decide": cmd_decide}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
