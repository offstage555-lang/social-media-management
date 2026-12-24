"""Runner: the hands of the IG Manager. Plain Python; it decides nothing an agent should decide.

    python -m smm.runner start  --account A            create the account folders, list what is missing, queue the first run
    python -m smm.runner tick   --account A [--fake]   run what is due (cloud task: every hour)
    python -m smm.runner status --account A            heartbeat, jobs, needs, errors
    python -m smm.runner report --account A            CUE's report: Ho gaya / Karna hai / Kaise hoga / Dikkat / Agli video
    python -m smm.runner pause  --account A --why "..." emergency stop: publishing and sending stop, research continues (D-06)
    python -m smm.runner resume --account A            only when the owner says so

What a tick does (team/jobs.json, times in IST):
  1. watchdog: a job left "running" by a crashed run is marked failed and logged
  2. finds due jobs (time slots, every-N-hours, events such as first_run or a new transcript), in dependency order
  3. parks a job as NEED when its setup is missing (token, Buffer, data), never fails it
  4. picks jobs by priority and capacity (smm.queue: max 4 agents, P1 only while board/PAUSE exists)
  5. runs at most 3 jobs a tick and 40 a day: AI jobs with `claude -p --agent <agent> --permission-prompts none`,
     Python jobs directly; a job is DONE only when its output file exists and is newer than the start
  6. logs failures with smm.registry (retry / blocked / loop / escalate) and writes the heartbeat

--fake (or SMM_FAKE_MODEL=1) is the dry run: no model call, no network; agents' outputs come from examples/.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from smm import queue as Q
from smm import registry

IST = ZoneInfo("Asia/Kolkata")
TEAM = Path(__file__).resolve().parents[2]          # 03_Instagram
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
PER_TICK, PER_DAY, TIMEOUT_MIN = 3, 40, 30
ALLOWED_TOOLS = "Read Write Edit Glob Grep WebSearch WebFetch Bash(python3 03_Instagram/tools/*)"
SUBDIRS = ["board", "board/lessons", "board/updates", "board/upskill", "research", "research/competitors", "audits", "clips",
           "episodes", "scripts", "captions", "designs", "checks", "analysis", "reports", "plans", "community", "leads",
           "data", "knowledge", "logs"]
FIRST_RUN = ["first-audit", "research-weekly", "weekly-plan", "scripts"]


# ---------- paths and state ----------

def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or TEAM.parent)


class Account:
    def __init__(self, name: str, root: Path | None = None):
        self.name = name
        self.root = Path(root or root_dir())
        self.dir = self.root / "accounts" / name
        self.ig = self.dir / "instagram"
        self.board = self.ig / "board"
        self.state_file = self.board / "runner_state.json"

    def env(self) -> dict:
        out, p = {}, self.dir / ".env"
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.split("=", 1)
                    out[k.strip()] = v.strip()
        return out

    def state(self) -> dict:
        if self.state_file.exists():
            return json.loads(self.state_file.read_text(encoding="utf-8"))
        return {"jobs": {}, "first_run_pending": [], "runs_today": {}, "last_tick": None}

    def save(self, s: dict) -> None:
        self.board.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")


def now_ist(override: str | None = None) -> datetime:
    return datetime.fromisoformat(override).astimezone(IST) if override else datetime.now(IST)


def jobs() -> list[dict]:
    return json.loads((TEAM / "team" / "jobs.json").read_text(encoding="utf-8"))["jobs"]


# ---------- setup and needs ----------

def profile_missing(acc: Account) -> list[str]:
    p = acc.dir / "PROFILE.md"
    if not p.exists():
        return ["PROFILE.md"]
    miss = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if "(R)" in line and ":" in line:
            label, _, value = line.partition(":")
            if not value.strip():
                miss.append(label.strip("- ").replace("(R)", "").strip())
    return miss


def _cfg(acc: "Account") -> dict:
    p = acc.ig / "config.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def facts(acc: Account) -> dict:
    p = acc.ig / "hive" / "facts.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


NEEDS = {
    "IG_TOKEN": (lambda a: bool(a.env().get("IG_USER_ID") and a.env().get("IG_ACCESS_TOKEN")),
                 "Meta token nahi hai. Apne terminal mein: python3 01_Main_Manager/setup/set_secret.py --account <a>"),
    "BUFFER": (lambda a: bool(a.env().get("BUFFER_API_KEY") and a.env().get("BUFFER_CHANNEL_ID")),
               "Buffer key aur channel nahi hai (set_secret.py). Buffer ki queue ke time calendar par set karne hain."),
    "DATA": (lambda a: (a.ig / "data" / "IG_metrics.csv").exists(), "Abhi Instagram ke numbers nahi aaye (pehle token chahiye)."),
    "VIDEO_INBOX": (lambda a: bool(_cfg(a).get("video_inbox")) and Path(_cfg(a)["video_inbox"]).is_dir(),
                    "Video ka Drive folder (INPUT/01_VIDEO, Drive for Desktop se synced) ka path accounts/<a>/instagram/config.json mein 'video_inbox' par dena hai."),
    "SHEET": (lambda a: bool(a.env().get("INPUT_SHEET_URL") and a.env().get("INPUT_SHEET_TOKEN")),
              "Input Master sheet judi nahi hai (01_Main_Manager/input_master/SETUP_INPUT_MASTER.md, phir input_master.py init)."),
    "NEW_COMMENTS": (lambda a: int(facts(a).get("new_comments", 0)) > 0, ""),
    "NEW_DMS": (lambda a: int(facts(a).get("new_dms", 0)) > 0, ""),
}


def owner_needs(acc: Account) -> list[str]:
    out = [f"Account Brief / PROFILE.md mein bharna hai: {m}" for m in profile_missing(acc)]
    for key in ("IG_TOKEN", "BUFFER", "VIDEO_INBOX", "SHEET"):
        ok, msg = NEEDS[key][0](acc), NEEDS[key][1]
        if not ok:
            out.append(msg.replace("<a>", acc.name))
    return out


def start(acc: Account, now: datetime) -> dict:
    for d in SUBDIRS:
        (acc.ig / d).mkdir(parents=True, exist_ok=True)
    tmpl = TEAM / "accounts" / "_template"
    if not (acc.dir / "PROFILE.md").exists():
        shutil.copy(tmpl / "PROFILE.md", acc.dir / "PROFILE.md")
    env = acc.dir / ".env"
    if not env.exists():
        shutil.copy(tmpl / ".env.example", env)
        try:
            env.chmod(0o600)
        except OSError:
            pass
    for f in sorted((TEAM / "templates" / "knowledge").glob("*.md")):
        if f.name != "README.md" and not (acc.ig / "knowledge" / f.name).exists():
            shutil.copy(f, acc.ig / "knowledge" / f.name)
    cap = acc.board / "capacity.json"
    if not cap.exists():
        cap.write_text(json.dumps({"max_parallel": 4}), encoding="utf-8")
    s = acc.state()
    if not s.get("started"):
        s["started"] = now.isoformat()
        s["first_run_pending"] = list(FIRST_RUN)
    acc.save(s)
    return {"account": acc.name, "folder": str(acc.dir), "first_run": s["first_run_pending"], "owner_needs": owner_needs(acc)}


# ---------- due jobs ----------

def _slot(now: datetime, hhmm: str) -> datetime:
    h, m = map(int, hhmm.split(":"))
    return now.replace(hour=h, minute=m, second=0, microsecond=0)


def _last(s: dict, jid: str, key: str = "last_run") -> datetime | None:
    v = s["jobs"].get(jid, {}).get(key)
    return datetime.fromisoformat(v) if v else None


def new_transcripts(acc: Account) -> list[str]:
    eps = []
    for t in sorted((acc.ig / "episodes").glob("*/transcript.txt")):
        ep = t.parent.name
        if not (acc.ig / "clips" / f"{ep}.md").exists():
            eps.append(ep)
    return eps


def is_due(job: dict, acc: Account, s: dict, now: datetime) -> tuple[bool, str]:
    jid, last = job["id"], _last(s, job["id"])
    reason = ""
    if job.get("event") == "first_run" and jid in s.get("first_run_pending", []):
        reason = "first run"
    elif job.get("event") == "new_transcript" and new_transcripts(acc):
        reason = "new transcript"
    elif "every_hours" in job:
        if not last or now - last >= timedelta(hours=job["every_hours"]):
            reason = f"every {job['every_hours']} h"
    else:
        days = job.get("days") or DAYS
        if DAYS[now.weekday()] in days:
            for t in job.get("times") or ([job["time"]] if job.get("time") else []):
                slot = _slot(now, t)
                if slot <= now < slot + timedelta(hours=12) and (not last or last < slot):
                    reason = f"{DAYS[now.weekday()]} {t} IST"
    if not reason:
        return False, ""
    by_id = {j["id"]: j for j in jobs()}
    for dep in job.get("after", []):
        dep_ok = _last(s, dep, "last_ok")
        mine = _last(s, jid, "last_ok")
        d = by_id.get(dep, {})
        one_time = d.get("event") == "first_run" and not (d.get("days") or d.get("time") or d.get("times") or d.get("every_hours"))
        # a dependency counts if it ran after this job's last success, or if its last result is still fresh
        # (inside its own cycle: a weekly job's output stays valid for 7 days). One-time jobs count once done.
        period = timedelta(hours=d["every_hours"]) if d.get("every_hours") else timedelta(days=7 / len(d["days"])) if d.get("days") else timedelta(days=1)
        fresh = bool(dep_ok) and now - dep_ok < period
        if not dep_ok or (mine and dep_ok <= mine and not one_time and not fresh):
            return False, f"waiting for {dep}"
    return True, reason


# ---------- running ----------

def out_path(job: dict, acc: Account, now: datetime, episode: str = "") -> Path:
    return acc.ig / job.get("output", f"board/runs/{job['id']}_{{date}}.md").format(date=now.date().isoformat(), episode=episode or "episode")


def prompt_for(job: dict, acc: Account, out: Path) -> str:
    skills = ", ".join(f"03_Instagram/skills/{s}.md" for s in job.get("skills", []))
    review = ""
    if job.get("review_skills"):
        rs = ", ".join(f"03_Instagram/skills/{s}.md" for s in job["review_skills"])
        review = (f"You are the reviewer for this job: before you accept or reject any agent's output, read the skill that made it "
                  f"({rs}), its section 8 checks and the knowledge files in its section 4, and review with rule IDs "
                  f"(agents/ig-manager.md section 5, review map). ")
    return (f"Account: {acc.name}. Job: {job['id']}. Read and follow these skills: {skills}. {review}"
            f"Read 03_Instagram/rules/CONSTITUTION.md, accounts/{acc.name}/PROFILE.md and your lessons file "
            f"accounts/{acc.name}/instagram/board/lessons/<your name>.md if it exists. "
            f"Write your main output to {out.relative_to(acc.root).as_posix()}. "
            "Never post, send, reply, follow or delete anything. "
            "End with exactly one status line: DONE, or BLOCKED: <reason>, or NEEDS DECISION: <question>.")


def fake_output(job: dict, acc: Account, out: Path, now: datetime) -> str:
    ex = TEAM / "examples"
    out.parent.mkdir(parents=True, exist_ok=True)
    if job["id"] == "scripts":
        shutil.copy(ex / "IG-22-script-writer" / "good_reel.md", out)
        (out.parent / f"IG_record_{now.date().isoformat()}_next.md").write_text(
            "# Recording brief — next — record by Wednesday 20:00 IST\n"
            "For: host/owner to camera\n"
            "Say first (exactly): \"Licensed operator, and the bank still closed the account.\"\n"
            "Also record (test hooks): \"Three checks every bank runs on operators.\" | \"Why do banks close licensed operators?\"\n"
            "First frame: close-up, you mid-sentence, no logo\n"
            "On screen (editor adds): Licensed. Still de-banked?\n"
            "Then say: the 3 checks every bank runs, one line each\n"
            "To confirm on recording: none\n"
            "B-roll: anonymised bank letter on screen, payments dashboard (no client data)\n"
            "Length: 45 s | Takes: 2 of each hook, 1 of the rest\n"
            "Do: look at the lens; start mid-energy; one idea\n"
            "Don't: greet, introduce yourself, read from the phone\n"
            "Upload to: INPUT/01_VIDEO as next_take1.mp4\n", encoding="utf-8")
    else:
        out.write_text(f"# DRY RUN — {job['id']} — {now.date().isoformat()}\n"
                       f"Agent {job.get('agent')} would run skills: {', '.join(job.get('skills', []))}.\n"
                       "No model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def run_ai(job: dict, acc: Account, now: datetime, fake: bool) -> tuple[bool, str, str]:
    eps = new_transcripts(acc) if job.get("event") == "new_transcript" else []
    out = out_path(job, acc, now, eps[0] if eps else "")
    started = datetime.now()
    if fake:
        line = fake_output(job, acc, out, now)
    else:
        cb = shutil.which("claude")
        if not cb:
            return False, "need", "Claude Code CLI not found on this machine"
        if not (acc.root / ".claude" / "agents" / f"{job['agent']}.md").exists():
            return False, "need", "Agents install nahi hain: python3 -m smm.install (03_Instagram folder se)"
        cmd = [cb, "-p", prompt_for(job, acc, out), "--agent", job["agent"], "--permission-prompts", "none",
               "--permission-mode", "acceptEdits", "--allowedTools", ALLOWED_TOOLS, "--output-format", "json"]
        try:
            p = subprocess.run(cmd, cwd=acc.root, capture_output=True, text=True, timeout=TIMEOUT_MIN * 60)
        except subprocess.TimeoutExpired:
            return False, "timeout", f"no answer in {TIMEOUT_MIN} min"
        if p.returncode != 0:
            return False, "agent_error", (p.stderr or p.stdout)[-300:]
        try:
            text = json.loads(p.stdout).get("result", "")
        except json.JSONDecodeError:
            text = p.stdout
        line = (text.strip().splitlines() or [""])[-1].strip()
    if line.startswith("BLOCKED") or line.startswith("NEEDS DECISION"):
        return False, "blocked", line
    if not out.exists() or datetime.fromtimestamp(out.stat().st_mtime) < started - timedelta(seconds=2):
        return False, "no_output", f"DONE without output file {out.name}"
    stub = fake and out.read_text(encoding="utf-8", errors="ignore").startswith("# DRY RUN")
    bad = "" if stub else quality_gate(job, acc, out)
    if bad:
        return False, "check_failed", bad
    return True, "ok", str(out.relative_to(acc.root))


def quality_gate(job: dict, acc: Account, out: Path) -> str:
    """Run the job's Python checker (jobs.json "check") on its output. Returns '' on PASS, else the first failures."""
    tool = job.get("check")
    if not tool:
        return ""
    niche = "igaming" if "igaming" in (acc.dir / "PROFILE.md").read_text(encoding="utf-8", errors="ignore").lower() else ""
    cmd = [sys.executable, str(TEAM / "tools" / f"{tool}.py"), "--file", str(out), "--account", acc.name, "--root", str(acc.root)]
    if niche:
        cmd += ["--niche", niche]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if p.returncode == 0:
        return ""
    fails = [l.strip() for l in (p.stdout + p.stderr).splitlines() if "FAIL" in l][:5]
    return f"{tool}: " + ("; ".join(fails) or (p.stdout or p.stderr)[-300:])


def publish_due(acc: Account, fake: bool) -> tuple[bool, str, str]:
    from smm import publisher
    ledger = acc.board / "approvals.csv"
    if not ledger.exists():
        return True, "ok", "nothing approved"
    sent = 0
    with ledger.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        post = Path(row["path"])
        post = post if post.is_absolute() else acc.root / post
        if not post.exists():
            continue
        r = publisher.prepare(acc.ig, post)
        if not r.ok:
            continue
        if not fake:
            cmd = [sys.executable, str(TEAM / "tools" / "buffer_publish.py"), "--account", acc.name, "draft",
                   "--file", post.relative_to(acc.root).as_posix(), "--channel", acc.env().get("BUFFER_CHANNEL_ID", "")]
            p = subprocess.run(cmd, cwd=acc.root, capture_output=True, text=True, timeout=300)
            if p.returncode != 0:
                return False, "publish_failed", (p.stdout + p.stderr)[-300:]
        log = acc.board / "published.csv"
        new = not log.exists()
        with log.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "path", "sha256", "mode"])
            w.writerow([datetime.now(IST).isoformat(timespec="minutes"), row["path"], r.payload["sha256"], "dry-run" if fake else "queue"])
        sent += 1
    return True, "ok", f"{sent} queued"


def run_py(job: dict, acc: Account, fake: bool) -> tuple[bool, str, str]:
    if job["cmd"][0] == "publish":
        return publish_due(acc, fake)
    if fake:
        return True, "ok", "dry run (no API call)"
    cmd = [sys.executable, str((TEAM / job["cmd"][0]).resolve()), "--account", acc.name, *job["cmd"][1:]]
    p = subprocess.run(cmd, cwd=acc.root, capture_output=True, text=True, timeout=1800)
    out = (p.stdout + p.stderr)
    if p.returncode != 0 and "NEED" in out:
        return False, "need", out.strip().splitlines()[-1][:300]
    return (p.returncode == 0, "ok" if p.returncode == 0 else "py_error", out[-300:])


def sheet_activity(acc: Account, who: str, what: str, status_: str) -> None:
    """One line on the sheet's Live Activity tab. Best effort: logging never blocks work."""
    try:
        subprocess.run([sys.executable, str(TEAM.parent / "01_Main_Manager" / "scripts" / "input_master.py"), "--account", acc.name,
                        "activity", "--who", who, "--what", what, "--status", status_], cwd=acc.root, capture_output=True, timeout=60)
    except Exception:
        pass


def tick(acc: Account, now: datetime, fake: bool = False) -> list[dict]:
    s = acc.state()
    done = []
    # 1. watchdog
    for jid, j in s["jobs"].items():
        if j.get("status") == "running":
            j["status"] = "failed"
            registry.log(acc.board / "errors.csv", jid, "stale_run", "left running by a crashed tick")
    # 2-3. due jobs, needs
    today = now.date().isoformat()
    s["runs_today"] = {today: s.get("runs_today", {}).get(today, 0)}
    candidates = []
    by_id = {j["id"]: j for j in jobs()}
    for job in by_id.values():
        due, why = is_due(job, acc, s, now)
        if not due:
            if why:
                s["jobs"].setdefault(job["id"], {})["waiting"] = why
            continue
        missing = [n for n in job.get("needs", []) if not NEEDS[n][0](acc)]
        if missing and not NEEDS[missing[0]][1]:
            continue                                   # nothing to do (no new comments or DMs): skip quietly, 0 tokens
        if missing:
            j = s["jobs"].setdefault(job["id"], {})
            j.update(status="need", need=NEEDS[missing[0]][1].replace("<a>", acc.name), last_run=now.isoformat())
            continue
        candidates.append({"id": job["id"], "agent": job.get("agent", "python-" + job["id"]), "priority": job["priority"], "status": "queued"})
    # 4. pick
    cap = json.loads((acc.board / "capacity.json").read_text()) if (acc.board / "capacity.json").exists() else {}
    picked = Q.next_jobs(candidates, cap.get("max_parallel", 4), (acc.board / "PAUSE").exists())
    # 5. run
    for c in picked:
        if len(done) >= PER_TICK or s["runs_today"][today] >= PER_DAY:
            break
        job = by_id[c["id"]]
        j = s["jobs"].setdefault(job["id"], {})
        j.update(status="running", started=now.isoformat())
        acc.save(s)
        ok, kind, note = run_ai(job, acc, now, fake) if job["kind"] == "ai" else run_py(job, acc, fake)
        j.update(status="ok" if ok else ("need" if kind == "need" else "failed"), last_run=now.isoformat(), note=note[:300])
        j.pop("waiting", None)
        if ok:
            j["last_ok"] = now.isoformat()
            if job["id"] in s.get("first_run_pending", []):
                s["first_run_pending"].remove(job["id"])
        elif kind != "need":
            j["verdict"] = registry.log(acc.board / "errors.csv", job["id"], kind, note, job["priority"])
        if job["kind"] == "ai":
            s["runs_today"][today] += 1
        done.append({"id": job["id"], "ok": ok, "note": note})
        if not fake and NEEDS["SHEET"][0](acc):
            sheet_activity(acc, job.get("agent", "python"), f"{job['id']}: {note[:200]}", "done" if ok else kind)
    # 6. heartbeat
    s["last_tick"] = now.isoformat()
    acc.save(s)
    return done


# ---------- status and CUE report ----------

def status(acc: Account, now: datetime) -> dict:
    s = acc.state()
    lt = s.get("last_tick")
    age = (now - datetime.fromisoformat(lt)).total_seconds() / 3600 if lt else None
    return {"last_tick_hours_ago": round(age, 1) if age is not None else None, "runner_stopped": age is None or age > 2,
            "paused": (acc.board / "PAUSE").exists(), "jobs": s["jobs"], "first_run_pending": s.get("first_run_pending", []),
            "owner_needs": owner_needs(acc)}


def next_slots(now: datetime, horizon_h: int = 48) -> list[tuple[datetime, dict]]:
    out = []
    for job in jobs():
        for d in range(0, 3):
            day = now + timedelta(days=d)
            if job.get("days") and DAYS[day.weekday()] not in job["days"]:
                continue
            for t in job.get("times") or ([job["time"]] if job.get("time") else []):
                slot = _slot(day, t)
                if now < slot <= now + timedelta(hours=horizon_h):
                    out.append((slot, job))
    return sorted(out, key=lambda x: x[0])


def report(acc: Account, now: datetime) -> str:
    st = status(acc, now)
    jobs_s = st["jobs"]
    done = [(k, v) for k, v in jobs_s.items() if v.get("status") == "ok"]
    issues = [(k, v) for k, v in jobs_s.items() if v.get("status") in ("failed", "need")]
    lines = [f"# CUE report — {acc.name} — {now.strftime('%Y-%m-%d %H:%M')} IST", "", "## Ho gaya"]
    lines += [f"- {k}: {v.get('note', '')}" for k, v in done] or ["- Abhi tak koi kaam poora nahi hua."]
    lines += ["", "## Karna hai"]
    lines += [f"- Aap: {n}" for n in st["owner_needs"]]
    lines += [f"- Team: {k} (pehla run)" for k in st["first_run_pending"]]
    lines += ["", "## Kaise hoga"]
    lines += [f"- {slot.strftime('%a %d %b %H:%M')} IST: {job['id']} ({job.get('agent', 'python')})" for slot, job in next_slots(now)[:8]] or ["- Agle 48 ghante mein koi tay kaam nahi."]
    lines += ["", "## Dikkat"]
    if st["runner_stopped"] and st["last_tick_hours_ago"] is not None:
        lines.append(f"- Runner {st['last_tick_hours_ago']} ghante se nahi chala.")
    if st["paused"]:
        lines.append("- Emergency PAUSE laga hai: posting aur replies band hain.")
    lines += [f"- {k}: {v.get('need') or v.get('note', '')} ({v.get('verdict', v.get('status'))})" for k, v in issues]
    if lines[-1] == "## Dikkat":
        lines.append("- Koi dikkat nahi.")
    briefs = sorted((acc.ig / "scripts").glob("IG_record_*.md"))
    lines += ["", "## Agli video"]
    if briefs:
        b = briefs[-1]
        tips = [l for l in b.read_text(encoding="utf-8").splitlines() if l.startswith(("For:", "Say first", "Ask the guest", "First frame", "Length", "Do:", "Don't:"))]
        lines += [f"Agli video ki script aur recording brief taiyaar hai: `{b.relative_to(acc.root).as_posix()}`", "Record karte waqt dhyan rakhna:"]
        lines += [f"- {t}" for t in tips]
        lines += ["", "**Agli video ki script doon?**"]
    else:
        lines.append("Script abhi taiyaar nahi; weekly plan ke baad writer banayega.")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="smm.runner")
    ap.add_argument("cmd", choices=["start", "tick", "status", "report", "pause", "resume"])
    ap.add_argument("--why", default="owner asked")
    ap.add_argument("--account", required=True)
    ap.add_argument("--fake", action="store_true", help="dry run: no model call, no network")
    ap.add_argument("--now", help="ISO time (tests)")
    a = ap.parse_args(argv)
    acc, now = Account(a.account), now_ist(a.now)
    fake = a.fake or os.environ.get("SMM_FAKE_MODEL") == "1"
    if a.cmd == "start":
        print(json.dumps(start(acc, now), indent=1, ensure_ascii=False))
    elif a.cmd == "tick":
        for d in tick(acc, now, fake):
            print(("OK  " if d["ok"] else "FAIL") + f" {d['id']}: {d['note']}")
    elif a.cmd == "status":
        print(json.dumps(status(acc, now), indent=1, ensure_ascii=False))
    elif a.cmd == "pause":
        acc.board.mkdir(parents=True, exist_ok=True)
        (acc.board / "PAUSE").write_text(f"{now.isoformat()} {a.why}\n", encoding="utf-8")
        print("PAUSED: publishing and sending stopped; research continues.")
    elif a.cmd == "resume":
        (acc.board / "PAUSE").unlink(missing_ok=True)
        print("RESUMED.")
    else:
        print(report(acc, now))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
