"""Sleep guard (D-31): no scheduled post fires late because the owner's PC slept (the D-24 wake risk).

Postiz runs on the owner's PC (D-24). If the PC sleeps with posts queued inside Postiz, Postiz fires the overdue ones the
moment it wakes. Just-in-time hand-off (D-24a) keeps that to about the next hour; this guard closes the rest:

1. keep_awake   During the posting window (profile posting_window, account time, from `lead` minutes before it) and up
                to every slot already handed to Postiz, a keep-awake process runs: macOS `caffeinate -i -t <s>`, Linux
                `systemd-inhibit --what=sleep:idle ... sleep <s>`, Windows `SetThreadExecutionState(ES_CONTINUOUS |
                ES_SYSTEM_REQUIRED)` in a small Python process (the same as `powercfg /requestsoverride`, without admin
                rights). Each tick renews it for RENEW minutes, so if the runner stops, the guard lapses by itself.
                The display may still sleep; a closed laptop lid on battery can still sleep (macOS): the pre-sleep hold
                covers that.
2. hold_handoff A post goes to Postiz only when the PC is kept awake through its slot; when no keep-awake can run here
                (no tool, turned off), the hand-off waits until the slot is at most MIN_HORIZON_MIN away (the shortest
                JIT horizon), so nothing waits in Postiz beyond the next tick.
3. pre_sleep_hold  `python3 -m smm_core.sleep_guard pre-sleep --account A` takes every future post back out of Postiz
                (mode 'held'; the next tick hands it over again while the owner's yes is valid). The OS hook that calls
                it before sleep (macOS sleepwatcher, a systemd unit before sleep.target, a Windows Task Scheduler event
                trigger) is written by `hook_files()` / `python3 -m smm_core.sleep_guard hooks --account A` and turned
                on at deploy (02_Common_Teams/DEPLOY_TODO.md): it needs the owner's machine.

Profile (accounts/<a>/config.json): "sleep_guard": {"keep_awake": true, "hold_handoff": true, "pre_sleep_hold": true}
(onboarding question sleep_guard). Off in the Claude Code cloud (no PC to keep awake). State: accounts/<a>/board/
sleep_guard.json. SMM_SLEEP_GUARD=off turns it all off (tests, a server that never sleeps).

    python3 -m smm_core.sleep_guard status    --account A     what runs now and until when
    python3 -m smm_core.sleep_guard pre-sleep --account A     take future posts back out of Postiz (the OS hook calls it)
    python3 -m smm_core.sleep_guard hooks     --account A     write the OS pre-sleep hook files (accounts/<a>/host/)
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from smm_core import fileio, profile
from smm_core.messages import M

STATE = "sleep_guard.json"
RENEW = timedelta(minutes=100)           # each tick keeps the PC awake this long ahead: the JIT horizon (90) + AFTER_SLOT
SPAWN_CHECK_S = 0.5                      # a keep-awake must still run this long after its start, else it counts as not running
AFTER_SLOT = timedelta(minutes=10)       # awake this long after a slot handed to Postiz (Postiz sends, the platform answers)
LEAD = timedelta(minutes=90)             # awake from this long before the window (the first JIT hand-off)
MAX_AHEAD = timedelta(hours=26)
SLACK = timedelta(minutes=20)            # a running keep-awake this close to the need is kept (no restart every few minutes)
DEFAULTS = {"keep_awake": True, "hold_handoff": True, "pre_sleep_hold": True}
ES = 0x80000000 | 0x00000001             # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
WIN_SNIPPET = ("import ctypes,sys,time;k=ctypes.windll.kernel32;k.SetThreadExecutionState(%d);time.sleep(int(sys.argv[1]));"
               "k.SetThreadExecutionState(%d)" % (ES, 0x80000000))


def settings(prof: dict | None = None) -> dict:
    from smm_core import host
    raw = (prof if prof is not None else profile.current()).get("sleep_guard")
    s = dict(DEFAULTS, **(raw if isinstance(raw, dict) else {}))
    if os.environ.get("SMM_SLEEP_GUARD", "").lower() in ("off", "0", "no") or host.is_cloud():
        s = {k: False for k in s}
    return s


def state_path(acc_dir: Path) -> Path:
    return Path(acc_dir) / "board" / STATE


def load(acc_dir: Path) -> dict:
    d = fileio.load_json(state_path(acc_dir), {}) or {}
    return d if isinstance(d, dict) else {}


def inhibit_argv(os_name: str, seconds: int, which=shutil.which) -> list[str] | None:
    """The keep-awake command for this OS, or None when this machine has no way to do it."""
    seconds = max(60, int(seconds))
    if os_name == "macos":
        return ["caffeinate", "-i", "-t", str(seconds)] if which("caffeinate") else None
    if os_name == "linux":
        return (["systemd-inhibit", "--what=sleep:idle", "--who=smm", "--why=posting window (D-31)", "--mode=block",
                 "sleep", str(seconds)] if which("systemd-inhibit") else None)
    if os_name == "windows":
        return [sys.executable, "-c", WIN_SNIPPET, str(seconds)]
    return None


def window_today(prof: dict, now: datetime) -> tuple[datetime, datetime]:
    """Today's posting window (account time) as datetimes; a window that has ended gives tomorrow's."""
    a, _, b = str(prof.get("posting_window") or "10:00-23:00").partition("-")
    try:
        (ah, am), (bh, bm) = (int(x) for x in a.split(":")), (int(x) for x in b.split(":"))
    except ValueError:
        (ah, am), (bh, bm) = (10, 0), (23, 0)
    loc = now.astimezone(profile.TZ)
    start = loc.replace(hour=ah, minute=am, second=0, microsecond=0)
    end = loc.replace(hour=bh, minute=bm, second=0, microsecond=0)
    if end <= loc:
        start, end = start + timedelta(days=1), end + timedelta(days=1)
    return start, end


def needed_until(prof: dict, now: datetime, queued: list[datetime] | None = None) -> datetime | None:
    """Until when the PC must stay awake: through the window (renewed every tick) and through every slot in Postiz."""
    start, end = window_today(prof, now)
    want = [x for x in (slots_until(now, queued),) if x]
    if start - LEAD <= now <= end:
        want.append(min(end + AFTER_SLOT, now + RENEW))
    return max(want) if want else None


def slots_until(now: datetime, queued: list[datetime] | None) -> datetime | None:
    """Until when the slots already in Postiz need the PC awake (the last one + AFTER_SLOT), or None."""
    want = [t + AFTER_SLOT for t in (queued or []) if t and now < t + AFTER_SLOT <= now + MAX_AHEAD]
    return max(want) if want else None


def awake_until(acc_dir: Path, now: datetime | None = None) -> datetime | None:
    """The time the running keep-awake process covers, or None when none runs (or it cannot run here)."""
    now = now or fileio.utcnow()
    s = load(acc_dir)
    until = fileio.parse_time(s.get("until", ""))
    if not s.get("pid") or not until or until <= now:
        return None
    if os.environ.get("SMM_SLEEP_GUARD_FAKE"):
        return until
    raw = s.get("pid")
    pid = raw if isinstance(raw, int) and not isinstance(raw, bool) else 0      # a bool, text or float is no pid
    if pid <= 1 or pid > 4194304:
        return None                       # no real keep-awake pid (V3 B-L1, R4-L1: never init, a bool or text)
    try:
        if not _alive(pid, s.get("start", "")):
            return None                   # it died: not kept awake (fails closed)
    except (OverflowError, ValueError, OSError):
        return None
    return until


_PROCS: dict = {}                         # pid -> Popen of the keep-awake started by this process (poll() sees an exit)


def _alive(pid: int, start: str = "") -> bool:
    from smm_core import host
    proc = _PROCS.get(pid)
    if proc is not None:
        return proc.poll() is None
    if not host.pid_alive(pid):
        return False
    now_start = host.proc_start(pid)
    return not (start and now_start and now_start != start)          # the pid now belongs to another process


def ensure_awake(acc_dir: Path, now: datetime, queued: list[datetime] | None = None, prof: dict | None = None,
                 spawn=None, os_name: str | None = None, which=shutil.which) -> dict:
    """Start (or extend) the keep-awake process so it covers needed_until(). Returns the state written."""
    from smm_core import host
    prof = prof if prof is not None else profile.current()
    cfg = settings(prof)
    old = load(acc_dir)
    if not cfg["keep_awake"]:
        return {"supported": False, "why": "keep_awake is off (profile sleep_guard)", **({"until": old["until"]} if old.get("until") else {})}
    need = needed_until(prof, now, queued)
    have = awake_until(acc_dir, now)
    slots = slots_until(now, queued)
    if not need or (have and have >= need - SLACK and (not slots or have >= slots)):
        return old                       # covered (a window renewal a few minutes short waits for the next tick; a slot never)
    osn = os_name or host.os_name()
    argv = inhibit_argv(osn, int((need - now).total_seconds()) + 60, which)
    st = {"os": osn, "at": now.isoformat(timespec="minutes")}
    if not argv:
        st.update(supported=False, why=f"no keep-awake tool on this {osn} machine (caffeinate / systemd-inhibit)")
        fileio.atomic_write_json(state_path(acc_dir), st)
        return st
    try:
        pid = (spawn or _spawn)(argv)
    except OSError as e:
        st.update(supported=False, why=f"keep-awake did not start: {type(e).__name__}: {str(e)[:120]}")
        fileio.atomic_write_json(state_path(acc_dir), st)
        return st
    fake = bool(os.environ.get("SMM_SLEEP_GUARD_FAKE"))
    if not fake:                                                  # fail closed: it must really run (S1, VERIFY_FIX)
        import time
        time.sleep(SPAWN_CHECK_S)
        if not _alive(pid):
            code = _PROCS[pid].poll() if pid in _PROCS else None
            st.update(supported=False, why=f"the keep-awake ({argv[0]}) stopped right after it started"
                      + (f" (exit {code})" if code is not None else "") + ": posts go to Postiz just in time only")
            fileio.atomic_write_json(state_path(acc_dir), st)
            return st
    op = old.get("pid")
    if isinstance(op, int) and not isinstance(op, bool) and 1 < op <= 4194304 and op != pid and not fake:
        _stop(op, old)                                                # one keep-awake process, never a pile of them (R5-7)
    st.update(supported=True, pid=pid, until=need.isoformat(timespec="minutes"), argv=argv[:3], start=host.proc_start(pid) or "")
    fileio.atomic_write_json(state_path(acc_dir), st)
    return st


def _spawn(argv: list[str]) -> int:
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200            # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True                            # outlives the tick; ends by itself at its timeout
    proc = subprocess.Popen(argv, **kw)
    _PROCS[proc.pid] = proc
    return proc.pid


KEEP_AWAKE_NAMES = ("caffeinate", "systemd-inhibit", "python", "sleep", "fake-inhibit")


def _stop(pid: int, old: dict | None = None) -> None:
    """Stop the previous keep-awake, only while its time has not run out and the pid is still that process (never an
    unrelated process that got the pid after it ended; S2, VERIFY_FIX)."""
    old = old or {}
    until = fileio.parse_time(old.get("until", ""))
    if os.name == "nt" or not until or until <= fileio.utcnow() or not _alive(pid, old.get("start", "")):
        return
    if not old.get("start"):                                       # no start time on this OS: check the process name
        try:
            comm = subprocess.run(["ps", "-p", str(pid), "-o", "comm="], capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return
        if not any(n in Path(comm).name for n in KEEP_AWAKE_NAMES):
            return
    try:
        os.kill(pid, 15)
    except OSError:
        pass


def hold_reason(acc_dir: Path, slot: datetime, now: datetime, prof: dict | None = None, min_horizon_min: int = 75) -> str:
    """'' when a post with this slot may go to Postiz now; else why it waits (D-31 hold_handoff). Where the PC can be kept
    awake, the tick that hands a post over extends the keep-awake through its slot (ensure_awake with the queued slots);
    where it cannot, only a slot the next hourly tick could not reach in time goes to Postiz now."""
    cfg = settings(prof)
    if not cfg["hold_handoff"]:
        return ""
    until = awake_until(acc_dir, now) if cfg["keep_awake"] else None     # a live keep-awake only (fails closed)
    if until and slot + AFTER_SLOT <= until:
        return ""
    if slot <= now + timedelta(minutes=min_horizon_min):
        return ""                         # just in time: the next hourly tick could not reach this slot in time
    return M("sleep_guard.held")


# ---------- before sleep ----------

def pre_sleep(account: str, root: Path | None = None, run=subprocess.run) -> list[str]:
    """Take every future post of every enabled team back out of Postiz (they are handed over again at the next tick)."""
    from smm_core import cue, platforms
    root = Path(root or os.environ.get("SMM_ROOT") or platforms.REPO)
    acc = root / "accounts" / fileio.check_account(account)
    profile.activate(acc)
    if not settings()["pre_sleep_hold"]:
        return ["pre-sleep hold is off (profile sleep_guard.pre_sleep_hold)"]
    out = []
    for p in cue.team(account):
        env = dict(os.environ, SMM_PLATFORM=p.id, SMM_ROOT=str(root))
        env.pop("SMM_AGENT_RUN", None)
        r = run([sys.executable, "-m", "smm_core.postiz_publish", "--account", account, "--now", fileio.utcnow().isoformat(),
                 "hold", "--platform", p.id],
                cwd=str(platforms.ENGINE), env=env, capture_output=True, text=True, timeout=300)
        out.append(f"[{p.name}] " + ((r.stdout or "") + (r.stderr or "")).strip()[-400:])
    fileio.atomic_write_json(acc / "board" / "pre_sleep.json", {"at": fileio.utcnow().isoformat(timespec="seconds"), "notes": out})
    return out


def hook_files(account: str, os_name: str, py: str | None = None, root: Path | None = None) -> dict[str, str]:
    """The OS pre-sleep hook for this account: {file name: content}, written into accounts/<a>/host/ by `hooks`; turning
    it on needs the owner's machine (and on Linux root), so the deploy step does that (DEPLOY_TODO.md)."""
    from smm_core import host
    py = py or host.python()
    root = Path(root or host.ROOT)
    cmd = [py, "-m", "smm_core.sleep_guard", "pre-sleep", "--account", account]
    eng = root / "02_Common_Teams" / "engine"
    if os_name == "macos":            # sleepwatcher (brew install sleepwatcher) runs ~/.sleep before the Mac sleeps
        q = shlex.quote
        return {"sleep.sh": "#!/bin/sh\n# D-31: called by sleepwatcher before sleep (brew services start sleepwatcher)\n"
                            f"cd {q(str(eng))} && SMM_ROOT={q(str(root))} {q(str(py))} -m smm_core.sleep_guard pre-sleep --account {account} "
                            f">> {q(str(root / 'accounts' / account / 'logs' / 'pre_sleep.log'))} 2>&1\n"}
    if os_name == "linux":            # a system unit ordered before sleep.target (needs sudo to install)
        return {f"smm-presleep-{account}.service": "[Unit]\nDescription=Take queued posts out of Postiz before sleep (D-31)\n"
                                                    "Before=sleep.target\n\n[Service]\nType=oneshot\n"
                                                    f"User={os.environ.get('USER', 'owner')}\nWorkingDirectory={eng}\n"
                                                    f"Environment={host._sd_quote('SMM_ROOT=' + str(root))}\n"
                                                    f"ExecStart={' '.join(shlex.quote(str(c)) for c in cmd)}\n"
                                                    "TimeoutSec=120\n\n[Install]\nWantedBy=sleep.target\n"}
    if os_name == "windows":          # Task Scheduler: an event trigger on Kernel-Power 42 (the system is entering sleep)
        from xml.sax.saxutils import escape as x
        q = "<QueryList><Query Id='0' Path='System'><Select Path='System'>*[System[Provider[@Name='Microsoft-Windows-Kernel-Power'] and EventID=42]]</Select></Query></QueryList>"
        return {f"smm_presleep_{account}.xml": f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <Triggers><EventTrigger><Enabled>true</Enabled><Subscription>{x(q)}</Subscription></EventTrigger></Triggers>
  <Settings><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <ExecutionTimeLimit>PT2M</ExecutionTimeLimit><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy></Settings>
  <Actions><Exec><Command>{x(py)}</Command><Arguments>-m smm_core.sleep_guard pre-sleep --account {x(account)}</Arguments>
    <WorkingDirectory>{x(str(eng))}</WorkingDirectory></Exec></Actions>
</Task>
"""}
    return {}


def main(argv=None) -> int:
    from smm_core import host
    ap = argparse.ArgumentParser(prog="smm_core.sleep_guard", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "pre-sleep", "hooks"])
    ap.add_argument("--account", required=True)
    a = ap.parse_args(argv)
    fileio.check_account(a.account)
    root = Path(os.environ.get("SMM_ROOT") or host.ROOT)
    acc = root / "accounts" / a.account
    prof = profile.activate(acc)
    if a.cmd == "status":
        print(json.dumps({"settings": settings(prof), "state": load(acc), "awake_until": str(awake_until(acc) or "")}, indent=1))
        return 0
    if a.cmd == "pre-sleep":
        for line in pre_sleep(a.account, root):
            print(line)
        return 0
    files = hook_files(a.account, host.os_name(), root=root)
    d = acc / "host"
    d.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        # Task Scheduler (schtasks /XML) refuses a file whose bytes do not match its encoding="UTF-16" declaration
        (d / name).write_text(body, encoding="utf-16" if name.endswith(".xml") else "utf-8")
        print(f"wrote accounts/{a.account}/host/{name} (turned on at deploy: 02_Common_Teams/DEPLOY_TODO.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
