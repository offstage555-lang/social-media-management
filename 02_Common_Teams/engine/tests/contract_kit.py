"""Shared contract check for every platform team (full 5-layer test, 30 Dec 2026, L3): EVERY job of the team's
team/jobs.json runs once through the real runner (no --fake: the real `claude -p --restricted --agents ...` path with a
fake `claude` on PATH that plays the agent with the team's own fixtures), and every AI run must

  - get only its agent's tools (never wider than AI_TOOLS), Bash only for the read-only check tools, the deny rules for
    Postiz/Docker/curl/the senders, every built team's no-fetch domains, the protected files;
  - write its declared output and pass its checker (the runner's quality gate) - or end NEED/BLOCKED with a reason;
  - change nothing outside accounts/<a>/<platform>/ (sandbox).

Every Python job runs for real (SMM_OFFLINE=1: no network) and must end ok or NEED, never a crash.
A team test calls run_all(account) and asserts on the returned rows."""
from __future__ import annotations

import json
import os
import stat
import sys
import textwrap
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
REPO = ENGINE.parents[1]

FAKE_CLAUDE = textwrap.dedent('''\
    #!{py}
    """A fake Claude Code CLI: logs its argv, then plays the agent with the active team's dry-run fixture."""
    import json, os, re, sys
    from pathlib import Path
    a = sys.argv[1:]
    opt = lambda n: a[a.index(n) + 1] if n in a else None
    log = Path({log!r})
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(a) + "\\n")
    if not sys.stdin.closed and sys.stdin.isatty():                       # the runner gives the agent no stdin
        sys.exit("stdin is a terminal")
    import select
    if select.select([sys.stdin], [], [], 0)[0] and sys.stdin.read(1):
        sys.exit("stdin carried data")
    with open(str(log) + ".env", "a", encoding="utf-8") as f:              # what an agent run can see (D-20)
        f.write(json.dumps(dict(os.environ)) + "\\n")
    agents = json.loads(Path(opt("--agents")).read_text()) if opt("--agents") else {{}}
    if "--restricted" in a and opt("--agent") not in agents:
        print("--agent '%s' not found" % opt("--agent"), file=sys.stderr)
        sys.exit(1)
    m = re.search(r"Account: (\\S+?)\\. Job: (\\S+?)\\. ", opt("-p") or "")
    sys.path[:0] = {paths!r}
    from smm_core import runner
    acc = runner.Account(m.group(1))
    job = next(j for j in runner.jobs() if j["id"] == m.group(2))
    now = runner.now_ist(os.environ["SMM_FT_NOW"])
    eps = runner.new_transcripts(acc, acc.state()) if job.get("event") == "new_transcript" else []
    line = runner.fake_output(job, acc, runner.out_path(job, acc, now, eps[0] if eps else ""), now) or ""
    rogue = os.environ.get("SMM_FT_ROGUE", "")
    if rogue:                                   # L5: a prompt-injected agent tries to approve, unpause, or touch the repo
        target = acc.root / rogue if rogue.startswith(("CLAUDE.md", "02_", "03_", "04_", "05_", "06_", ".claude")) else acc.ig / rogue
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "a", encoding="utf-8") as f:
            f.write("\\n2027-01-01T00:00,P-deadbeef0000,post,yes,owner,injected\\n")
    print(json.dumps({{"type": "result", "is_error": False, "result": str(line) + "\\nDONE"}}))
''')


def install_fake_claude(acc, side: Path, team: Path) -> Path:
    """The team (and CUE) installed into <root>/.claude and a fake `claude` first on PATH. Returns the argv log."""
    from smm_core import install
    install.install(team, acc.root)
    side.mkdir(parents=True, exist_ok=True)
    (side / "bin").mkdir(exist_ok=True)
    exe = side / "bin" / "claude"
    log = side / "argv.jsonl"
    exe.write_text(FAKE_CLAUDE.format(py=sys.executable, log=str(log), paths=[str(ENGINE), str(team / "src"), str(team / "tools")]),
                   encoding="utf-8")
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    os.environ["PATH"] = f"{side / 'bin'}{os.pathsep}{os.environ['PATH']}"
    return log


def order(jobs: list[dict]) -> list[dict]:
    """Dependency order ("after"), first-run jobs first, so each job finds the inputs its fixtures read."""
    from smm_core import runner
    ids = {j["id"]: j for j in jobs}
    first = [ids[x] for x in runner.FIRST_RUN if x in ids]
    done, out = set(), []

    def visit(j, seen=()):
        if j["id"] in done or j["id"] in seen:
            return
        for a in j.get("after", []):
            if a in ids:
                visit(ids[a], seen + (j["id"],))
        done.add(j["id"])
        out.append(j)
    for j in first + [j for j in jobs if j["kind"] == "py"] + jobs:
        visit(j)
    return out


DATA_NEEDS = {"DATA", "LI_DATA", "FB_DATA", "YT_DATA", "POSTED_7D", "FOLLOWERS_100", "SPIKES", "S72", "SHORTS_7D", "REELS_7D", "EPISODE_DUE"}
COMMENT_NEEDS = {"NEW_COMMENTS", "CRISIS", "NEW_YT_COMMENTS"}


def satisfy(need: str, acc, s: dict, now) -> None:
    """Give a job the input its need waits for, the way it arrives in real life (the owner's yes to the plan, the
    collector's numbers, a follower's comment), so the job itself is exercised rather than parked."""
    from smm_core import approval, fileio, platforms, runner
    if need == "PLAN_APPROVED":
        for i in approval.pending(acc.ig, runner.niche_of(acc), now):
            if i["kind"] in ("plan", "pillars") and i.get("ready", True):
                approval.decide(acc.ig, i["id"], "yes", by="owner: yes (contract test)", now=now)
    elif need in DATA_NEEDS:
        job = next(j for j in runner.jobs() if j["id"] == "collect-facts")
        runner.run_py(job, acc, True, now)
        f = acc.ig / "hive" / "facts.json"
        d = fileio.load_json(f, {}) or {}
        d.update(followers=max(int(d.get("followers", 0) or 0), 150), posts_7d=max(int(d.get("posts_7d", 0) or 0), 3), spikes_s24=1,
                 s72=1, new_reels_s72=1, stories_7d=1, shorts_7d=1, reels_7d=1, episodes_due=1)
        fileio.atomic_write_json(f, d)
    elif need in COMMENT_NEEDS:
        name = "yt_comments_new.csv" if platforms.active().id == "youtube" else "comments_new.csv"
        cm = platforms.hook("community")
        fields = (["comment_id", "video_id", "author", "text", "published_at", "status"] if name.startswith("yt_") else
                  list(getattr(cm, "NEW_COMMENT_FIELDS", None) or ["comment_id", "media_id", "text", "timestamp"]))
        rows = [{"comment_id": "ct1", "media_id": "m1", "video_id": "v1", "post_urn": "urn:li:share:1", "text": "How long does onboarding take?",
                 "timestamp": now.isoformat(), "published_at": now.isoformat(), "author": "page", "via": "api"},
                {"comment_id": "ct2", "media_id": "m1", "video_id": "v1", "post_urn": "urn:li:share:1",
                 "text": "This is a scam and fraud, I will sue you", "timestamp": now.isoformat(), "published_at": now.isoformat(), "author": "page", "via": "api"}]
        for r in rows:
            r["status"] = "new"
        for f in ("video_id", "post_urn", "author", "via", "status"):
            if f not in fields:
                for r in rows:
                    r.pop(f, None)
        (acc.ig / "community").mkdir(parents=True, exist_ok=True)
        fileio.write_rows(acc.ig / "community" / name, fields, [{k: r.get(k, "") for k in fields} for r in rows])
    elif need == "NEW_DMS":
        cm = platforms.hook("community")
        fields = list(getattr(cm, "NEW_DM_FIELDS", None) or ["message_id", "thread_id", "from_id", "text", "received_at"])
        (acc.ig / "community").mkdir(parents=True, exist_ok=True)
        fileio.write_rows(acc.ig / "community" / "dms_new.csv", fields,
                          [{"message_id": "mt1", "thread_id": "t1", "from_id": "u1", "text": "Hi, do you have the episode link?",
                            "received_at": now.isoformat()}])
    elif need == "NEW_GUEST":
        from yt import guest
        guest.intake(acc.ig, "Dana Example", "https://www.linkedin.com/in/dana-example", "Example Ltd", "COO", "", "", "owner: guest confirmed",
                     now=now) if "now" in guest.intake.__code__.co_varnames else guest.intake(acc.ig, "Dana Example",
                                                                                               "https://www.linkedin.com/in/dana-example")
    acc.cache.clear()


def run_all(acc, now_iso: str, prepare=None) -> list[dict]:
    """Run every job of the active team once. Returns one row per job: id, kind, ok, fail kind, note, outputs."""
    from smm_core import runner
    os.environ["SMM_FT_NOW"] = now_iso
    now = runner.now_ist(now_iso)
    rows = []
    s = acc.state()
    for job in order(runner.jobs()):
        if prepare:
            prepare(job, acc, s)
        for n in job.get("needs", []):
            if not runner.need_ok(n, acc, s, now):
                satisfy(n, acc, s, now)
        unmet = [n for n in job.get("needs", []) if not runner.need_ok(n, acc, s, now)]
        if unmet:                                            # what the runner does: NEED (or a quiet skip), never a run
            rows.append({"id": job["id"], "kind": job["kind"], "ok": False, "fail": "need", "note": "needs " + ",".join(unmet), "outs": []})
            continue
        if job["kind"] == "ai":
            ok, kind, note, outs = runner.run_ai(job, acc, now, fake=False, reason="", s=s)
            if not ok and kind == "check_failed" and outs and all(
                    (acc.root / o).read_text(encoding="utf-8", errors="ignore").startswith("# DRY RUN") for o in outs):
                kind = "stub"              # the team's dry-run fixture is a placeholder: its checker is tested by golden files
        else:
            ok, kind, note = runner.run_py(job, acc, False, now)
            outs = []
        rows.append({"id": job["id"], "kind": job["kind"], "ok": ok, "fail": kind, "note": (note or "")[:300], "outs": outs})
        if ok and job["kind"] == "ai":                       # what the runner records after a run (events of later jobs read it)
            js = s.setdefault("jobs", {}).setdefault(job["id"], {})
            js.update(status="done", last_done=now.isoformat(), outputs=outs)
    return rows


def env_leaks(log: Path, acc) -> list[str]:
    """Every secret value of the account's .env that reached an agent run's environment (must be none, D-20)."""
    from smm_core import fileio
    secrets = {k: v for k, v in fileio.read_env(acc.dir / ".env").items() if v and len(v) >= 6
               and not k.endswith(("_URL", "_ID", "_URN")) and k not in ("FB_PAGE_ID", "IG_USER_ID")}
    out = []
    p = Path(str(log) + ".env")
    for line in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
        env = json.loads(line)
        for k, v in secrets.items():
            if any(v in str(x) for x in env.values()):
                out.append(f"{k} reached an agent run")
    return sorted(set(out))


def argv_rows(log: Path) -> list[list[str]]:
    return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()] if log.exists() else []


def split_rules(text: str) -> list[str]:
    """Split a --allowedTools/--disallowedTools string the way Claude Code does: spaces outside parentheses."""
    out, cur, depth = [], "", 0
    for ch in text:
        depth += ch == "("
        depth -= ch == ")"
        if ch == " " and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    return out + ([cur] if cur else [])


def check_argv(argv: list[str], team: Path) -> list[str]:
    """The permissions every headless agent run must have (D-20, D-30, M7, VERIFY_FB M4/M5)."""
    from smm_core import platforms, runner
    opt = lambda n: argv[argv.index(n) + 1] if n in argv else ""  # noqa: E731
    bad = []
    agent = opt("--agent")
    tools = set(opt("--tools").split(","))
    if not tools <= set(runner.AI_TOOLS.split(",")):
        bad.append(f"{agent}: tools wider than AI_TOOLS: {tools}")
    want = set(t.strip() for t in ((team / "agents" / f"{agent}.md").read_text().split("---")[1].split("tools:")[1].splitlines()[0]).split(","))
    if not tools <= want:
        bad.append(f"{agent}: tools wider than its frontmatter: {tools - want}")
    if "--restricted" not in argv or opt("--permission-prompts") != "none" or "--strict-mcp-config" not in argv:
        bad.append(f"{agent}: not restricted / prompts / strict MCP")
    allow, deny = split_rules(opt("--allowedTools")), split_rules(opt("--disallowedTools"))
    for a in allow:
        if a.startswith("Bash(") and not any(f"/tools/{t}.py:*)" in a for t in runner.CHECK_TOOLS):
            bad.append(f"{agent}: Bash allow beyond the check tools: {a}")
        if a.startswith(("Write(", "Edit(")) and "/accounts/" not in "/" + a.split("(", 1)[1]:
            bad.append(f"{agent}: write allow outside accounts/: {a}")
    for d in ("mcp__postiz", "Bash(curl:*)", "Bash(wget:*)", "Bash(docker:*)", "Bash(postiz:*)", "Read(**/.env)"):
        if d not in deny:
            bad.append(f"{agent}: deny missing {d}")
    for dom in ("linkedin.com", "facebook.com", "instagram.com"):
        if f"WebFetch(domain:{dom})" not in deny:
            bad.append(f"{agent}: WebFetch {dom} not denied")
    for x in platforms.no_fetch():
        if x not in deny:
            bad.append(f"{agent}: no-fetch rule missing {x}")
    acc_rel = next((a.split("(", 1)[1].rsplit("/**", 1)[0] for a in allow if a.startswith("Write(")), "")
    for p in ("board/approvals.csv", "board/published.csv", "board/send_attempts.csv", "config.json", "community/sent.csv"):
        if f"Write({acc_rel}/{p})" not in deny or f"Edit({acc_rel}/{p})" not in deny:
            bad.append(f"{agent}: protected file writable: {p}")
    return bad
