"""Where are we running? One place for OS, deploy target, per-user folders and the hourly scheduler (decision D-22).

    python -m smm.host                 show the detected OS, deploy target and scheduler
    python -m smm.host --install A     write and enable the hourly job for account A with the right adapter
    python -m smm.host --remove A      remove it

Deploy targets (SMM_DEPLOY overrides the detection):
  cloud   Claude Code cloud scheduled task (CLAUDE_CODE_REMOTE=true): optional since D-24 (the owner's PC is the main target). Sessions are ephemeral: state goes
          to a private state repo (01_Main_Manager/setup/state_sync.py), secrets come from the task's environment,
          media from Google Drive through the Drive API (tools/drive_fetch.py), Postiz is an external URL on a server.
  macos   launchd LaunchAgent (the user LaunchAgents folder)
  linux   systemd user timer when systemctl --user works, else a crontab line
  windows Task Scheduler (schtasks), hourly

Standard library only. Paths are pathlib everywhere; no hard-coded temp or per-OS user folders outside the adapters.
"""
from __future__ import annotations

import argparse
import os
import platform
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from smm_core import platforms  # noqa: E402

TEAM = platforms.active().folder          # the active platform team (03_Instagram by default)
ROOT = platforms.REPO
LABEL = "com.smm.{a}"                    # neutral names (D-27); the first install used the LEGACY ones below
UNIT = "smm-{a}"
WIN_TASK = "SMM-{a}"
CRON_TAG = "# smm {a}"
# Before v0.13 the hourly job carried the first user's brand in its name. install_schedule removes a job with these
# names first, so an upgraded machine never runs two ticks; app_home()/config_dir() keep using an existing old folder.
LEGACY = {"LABEL": "com.offstage.smm.{a}", "UNIT": "offstage-smm-{a}", "WIN_TASK": "OFFSTAGE-smm-{a}", "CRON_TAG": "# offstage-smm {a}"}
LEGACY_HOME = ".offstage"
LEGACY_CONFIG = "offstage-smm"


def os_name() -> str:
    """macos | linux | windows (SMM_OS overrides, for tests)."""
    v = os.environ.get("SMM_OS")
    if v:
        return v
    s = platform.system()
    return "macos" if s == "Darwin" else "windows" if s == "Windows" else "linux"


def is_cloud() -> bool:
    if os.environ.get("SMM_DEPLOY"):                     # "local" = never the cloud, whatever machine this is
        return os.environ["SMM_DEPLOY"] == "cloud"
    return os.environ.get("CLAUDE_CODE_REMOTE", "").lower() == "true"


def deploy_target() -> str:
    """cloud | macos | linux | windows."""
    v = os.environ.get("SMM_DEPLOY")
    if v in ("cloud", "macos", "linux", "windows"):
        return v
    return "cloud" if is_cloud() else os_name()


def home() -> Path:
    return Path(os.environ.get("HOME") or os.environ.get("USERPROFILE") or Path.home())


def config_dir() -> Path:
    """Per-user config (secrets outside the repo, e.g. the server's Claude token): ~/.config/smm, %APPDATA%\\smm on
    Windows; an existing folder of the old name (LEGACY_CONFIG) is kept. SMM_CONFIG_DIR overrides."""
    if os.environ.get("SMM_CONFIG_DIR"):
        return Path(os.environ["SMM_CONFIG_DIR"])
    base = Path(os.environ["APPDATA"]) if os_name() == "windows" and os.environ.get("APPDATA") else \
        Path(os.environ.get("XDG_CONFIG_HOME") or home() / ".config")
    old = base / LEGACY_CONFIG
    return old if old.is_dir() else base / "smm"


def app_home() -> Path:
    """Big per-machine folders outside git (Postiz stack, pinned third-party CLIs and skills): ~/.smm, or the old
    ~/.offstage when it already exists (an upgraded machine keeps its Postiz data). SMM_HOME overrides."""
    if os.environ.get("SMM_HOME"):
        return Path(os.environ["SMM_HOME"])
    old = home() / LEGACY_HOME
    return old if old.is_dir() else home() / ".smm"


def legacy_config_dir() -> Path:
    return home() / ".config" / "aiteam-hive"            # read as a fallback only (old name)


def claude_env_file() -> Path | None:
    for d in (config_dir(), legacy_config_dir()):
        if (d / "claude.env").is_file():
            return d / "claude.env"
    return None


def temp_dir() -> Path:
    import tempfile
    return Path(os.environ.get("SMM_TMP") or tempfile.gettempdir())


def venv_python(root: Path | None = None) -> Path:
    r = Path(root or ROOT) / ".venv"
    return r / ("Scripts/python.exe" if os_name() == "windows" else "bin/python")


def python() -> str:
    if os.environ.get("SMM_SETUP_PYTHON"):
        return os.environ["SMM_SETUP_PYTHON"]
    v = venv_python()
    return str(v) if v.exists() else sys.executable


def pid_alive(pid: int) -> bool:
    """True while that process runs. Never sends a signal on Windows (os.kill(pid, 0) would terminate it there)."""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32                                    # type: ignore[attr-defined]
        h = k.OpenProcess(0x1000, False, pid)                         # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259                         # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True
    except (OSError, ValueError):
        return False
    try:                                  # Linux: a killed tick nobody reaped yet (a container whose PID 1 does not reap)
        stat = Path(f"/proc/{pid}/stat").read_text()
        return stat.rsplit(")", 1)[1].split()[0] not in ("Z", "X")
    except (OSError, IndexError):
        return True


def proc_start(pid: int) -> str | None:
    """A process's start time where the OS tells it cheaply (Linux /proc); None elsewhere. A lock that stores it is not
    fooled by a reused PID."""
    try:
        raw = Path(f"/proc/{pid}/stat").read_text()
        return raw.rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        return None


# ---------- scheduler adapters ----------

def tick_args(account: str, py: str | None = None) -> list[str]:
    mod = "smm.cue" if len(platforms.built()) > 1 else "smm.runner"   # D-27: CUE ticks every platform, one budget
    return [py or python(), "-m", mod, "tick", "--account", account]


def logs_dir(account: str, root: Path | None = None) -> Path:
    """The hourly job's own log folder: account level (the job ticks every platform through CUE), not one team's."""
    return Path(root or ROOT) / "accounts" / account / "logs"


def _path_env(py: str) -> str:
    parts = [str(Path(py).parent), str(home() / ".local" / "bin")]
    if os_name() == "macos":
        parts += ["/opt/homebrew/bin", "/usr/local/bin"]
    parts += ["/usr/local/bin", "/usr/bin", "/bin"]
    seen, out = set(), []
    for p in parts:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return os.pathsep.join(out)


def launchd_plist(account: str, py: str | None = None, root: Path | None = None) -> str:
    py = py or python()
    logs = logs_dir(account, root)
    e = escape
    args = "".join(f"<string>{e(a)}</string>" for a in tick_args(account, py))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>{e(LABEL.format(a=account))}</string>
  <key>WorkingDirectory</key><string>{e(str(TEAM))}</string>
  <key>ProgramArguments</key><array>{args}</array>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>{e(_path_env(py))}</string><key>LANG</key><string>en_US.UTF-8</string><key>PYTHONIOENCODING</key><string>utf-8</string></dict>
  <key>StartCalendarInterval</key><dict><key>Minute</key><integer>2</integer></dict>
  <key>StandardOutPath</key><string>{e(str(logs / 'tick.log'))}</string>
  <key>StandardErrorPath</key><string>{e(str(logs / 'tick.err'))}</string>
</dict></plist>
"""


def _sd_quote(assignment: str) -> str:
    """One systemd Environment= assignment, double-quoted (systemd splits unquoted values on spaces: a venv under
    /home/First Last/... would set a broken PATH)."""
    return '"' + assignment.replace("\\", "\\\\").replace('"', '\\"') + '"'


def systemd_units(account: str, py: str | None = None, root: Path | None = None) -> tuple[str, str]:
    py = py or python()
    logs = logs_dir(account, root)
    envf = config_dir() / "claude.env"
    service = f"""[Unit]
Description=Social media tick ({account})

[Service]
Type=oneshot
WorkingDirectory={TEAM}
Environment={_sd_quote("PATH=" + _path_env(py))}
Environment=PYTHONIOENCODING=utf-8
EnvironmentFile=-{envf}
ExecStart={' '.join(shlex.quote(a) for a in tick_args(account, py))}
StandardOutput=append:{logs / 'tick.log'}
StandardError=append:{logs / 'tick.err'}
"""
    timer = f"""[Unit]
Description=Hourly social media tick ({account})

[Timer]
OnCalendar=*-*-* *:02:00
Persistent=true

[Install]
WantedBy=timers.target
"""
    return service, timer


def cron_line(account: str, py: str | None = None, root: Path | None = None) -> str:
    py = py or python()
    logs = logs_dir(account, root)
    cmd = " ".join(shlex.quote(a) for a in tick_args(account, py))
    path = shlex.quote(_path_env(py))                   # M2: cron's PATH is /usr/bin:/bin; claude lives in ~/.local/bin
    return (f"2 * * * * cd {shlex.quote(str(TEAM))} && PATH={path} PYTHONIOENCODING=utf-8 {cmd} >> {shlex.quote(str(logs / 'tick.log'))} 2>&1 "
            f"{CRON_TAG.format(a=account)}")


def tick_cmd_path(account: str, root: Path | None = None) -> Path:
    return logs_dir(account, root) / "tick.cmd"


def tick_cmd(account: str, py: str | None = None, root: Path | None = None) -> str:
    """M3: the Windows task runs this one file, so a path with spaces (C:\\Users\\First Last\\...) is quoted once, the
    output goes to logs\\tick.log, and /TR stays short (limit 261 characters)."""
    py = py or python()
    log = logs_dir(account, root) / "tick.log"
    return ("@echo off\r\n"
            "set PYTHONIOENCODING=utf-8\r\n"
            f'cd /d "{TEAM}"\r\n'
            f'"{py}" -m {"smm.cue" if len(platforms.built()) > 1 else "smm.runner"} tick --account {account} >> "{log}" 2>&1\r\n')


def task_xml_path(account: str, root: Path | None = None) -> Path:
    return logs_dir(account, root) / "tick_task.xml"


def task_xml(account: str, root: Path | None = None) -> str:
    """The Windows task (Task Scheduler 1.2 XML): hourly at minute 2, runs on battery and is not stopped when the laptop is
    unplugged, runs a missed start as soon as possible after wake (StartWhenAvailable, like launchd and systemd
    Persistent=true), one at a time, at most 2 hours (D-24: the PC is the server)."""
    from xml.sax.saxutils import escape as x
    cmd = tick_cmd_path(account, root)
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Social media tick ({x(account)})</Description></RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-01-01T00:02:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
      <Repetition><Interval>PT1H</Interval><Duration>P1D</Duration><StopAtDurationEnd>false</StopAtDurationEnd></Repetition>
    </CalendarTrigger>
  </Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings><StopOnIdleEnd>false</StopOnIdleEnd><RestartOnIdle>false</RestartOnIdle></IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT2H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author"><Exec><Command>{x(str(cmd))}</Command></Exec></Actions>
</Task>
"""


def schtasks_args(account: str, py: str | None = None, root: Path | None = None) -> list[str]:
    """schtasks /Create from the XML (task_xml): the battery and StartWhenAvailable settings are not in schtasks' flags."""
    return ["schtasks", "/Create", "/F", "/TN", WIN_TASK.format(a=account), "/XML", str(task_xml_path(account, root))]


def _run(args: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, timeout=60, **kw)


def scheduler_for(target: str | None = None) -> str:
    """launchd | systemd | cron | schtasks | cloud."""
    t = target or deploy_target()
    if t == "cloud":
        return "cloud"
    if t == "macos":
        return "launchd"
    if t == "windows":
        return "schtasks"
    if os.environ.get("SMM_SCHEDULER") in ("systemd", "cron"):
        return os.environ["SMM_SCHEDULER"]
    if os.environ.get("SMM_SYSTEMD_DIR"):
        return "systemd"
    if shutil.which("systemctl"):
        try:
            if _run(["systemctl", "--user", "show-environment"]).returncode == 0:
                return "systemd"
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "cron"


def install_schedule(account: str, root: Path | None = None, dry: bool | None = None) -> str:
    """Write (and enable, unless dry or SMM_SCHED_DIR is set) the hourly tick for this account. Returns a one-line note."""
    from smm_core.fileio import atomic_write_text, check_account
    check_account(account)
    dry = bool(os.environ.get("SMM_SCHED_DIR")) if dry is None else dry
    logs_dir(account, root).mkdir(parents=True, exist_ok=True)
    kind = scheduler_for()
    test_dir = Path(os.environ["SMM_SCHED_DIR"]) if os.environ.get("SMM_SCHED_DIR") else None
    if not dry and kind != "cloud":
        try:
            remove_schedule(account, legacy=True)          # an old-named job from before v0.13 never runs beside the new one
        except (OSError, subprocess.SubprocessError):
            pass
    if kind == "cloud":
        return ("cloud: no local timer. Create the Claude Code scheduled task from 01_Main_Manager/setup/CLOUD_TASK_PROMPT.md "
                "(hourly, minute 2); it runs state_sync pull, tick and state_sync push")
    if kind == "launchd":
        d = test_dir or Path(os.environ.get("SMM_LAUNCHD_DIR") or home() / "Library" / "LaunchAgents")
        f = d / f"{LABEL.format(a=account)}.plist"
        atomic_write_text(f, launchd_plist(account, root=root))
        if dry or os.environ.get("SMM_LAUNCHD_DIR") or not shutil.which("launchctl"):
            return f"launchd: {f} written (not loaded: test folder or no launchctl)"
        _run(["launchctl", "unload", str(f)])
        r = _run(["launchctl", "load", "-w", str(f)])
        return f"launchd: {f} loaded" if r.returncode == 0 else f"launchd: {f} written; launchctl load failed: {r.stderr.strip()[:120]}"
    if kind == "systemd":
        d = test_dir or Path(os.environ.get("SMM_SYSTEMD_DIR") or home() / ".config" / "systemd" / "user")
        name = UNIT.format(a=account)
        svc, tmr = systemd_units(account, root=root)
        atomic_write_text(d / f"{name}.service", svc)
        atomic_write_text(d / f"{name}.timer", tmr)
        if dry or os.environ.get("SMM_SYSTEMD_DIR"):
            return f"systemd: {d / name}.timer written (not enabled: test folder)"
        _run(["systemctl", "--user", "daemon-reload"])
        r = _run(["systemctl", "--user", "enable", "--now", f"{name}.timer"])
        return (f"systemd: {name}.timer enabled (keep it running after logout: sudo loginctl enable-linger $USER)" if r.returncode == 0
                else f"systemd: {name}.timer written; enable failed: {r.stderr.strip()[:120]}")
    if kind == "cron":
        line = cron_line(account, root=root)
        if dry or test_dir:
            f = (test_dir or temp_dir()) / f"crontab_{account}.txt"
            atomic_write_text(f, line + "\n")
            return f"cron: line written to {f} (not installed: test folder)"
        if not shutil.which("crontab"):
            return f"cron: no crontab command; add this line by hand: {line}"
        cur = _run(["crontab", "-l"])
        keep = [x for x in (cur.stdout.splitlines() if cur.returncode == 0 else []) if not x.endswith(CRON_TAG.format(a=account))]
        r = subprocess.run(["crontab", "-"], input="\n".join(keep + [line]) + "\n", capture_output=True, text=True, timeout=60)
        return "cron: hourly line installed (crontab -l)" if r.returncode == 0 else f"cron: install failed: {r.stderr.strip()[:120]}"
    atomic_write_text(tick_cmd_path(account, root), tick_cmd(account, root=root))
    xp = task_xml_path(account, root)
    xp.write_text(task_xml(account, root), encoding="utf-16")        # Task Scheduler reads UTF-16 XML
    args = schtasks_args(account, root=root)
    if dry or test_dir:
        f = (test_dir or temp_dir()) / f"schtasks_{account}.txt"
        atomic_write_text(f, subprocess.list2cmdline(args) + "\n")
        return f"schtasks: command written to {f} (not created: test folder)"
    if not shutil.which("schtasks"):
        return "schtasks: not found; create an hourly task by hand: " + subprocess.list2cmdline(args)
    r = _run(args)
    return f"schtasks: task {WIN_TASK.format(a=account)} created (hourly)" if r.returncode == 0 else f"schtasks: failed: {(r.stderr or r.stdout).strip()[:120]}"


def remove_schedule(account: str, legacy: bool = False) -> str:
    kind = scheduler_for()
    n = LEGACY if legacy else {"LABEL": LABEL, "UNIT": UNIT, "WIN_TASK": WIN_TASK, "CRON_TAG": CRON_TAG}
    LABEL_, UNIT_, WIN_TASK_, CRON_TAG_ = n["LABEL"], n["UNIT"], n["WIN_TASK"], n["CRON_TAG"]
    if kind == "launchd":
        f = Path(os.environ.get("SMM_LAUNCHD_DIR") or home() / "Library" / "LaunchAgents") / f"{LABEL_.format(a=account)}.plist"
        if shutil.which("launchctl"):
            _run(["launchctl", "unload", str(f)])
        f.unlink(missing_ok=True)
        return f"launchd: {f} removed"
    if kind == "systemd":
        name = UNIT_.format(a=account)
        if shutil.which("systemctl"):
            _run(["systemctl", "--user", "disable", "--now", f"{name}.timer"])
        d = Path(os.environ.get("SMM_SYSTEMD_DIR") or home() / ".config" / "systemd" / "user")
        for s in (".service", ".timer"):
            (d / f"{name}{s}").unlink(missing_ok=True)
        return f"systemd: {name} removed"
    if kind == "cron" and shutil.which("crontab"):
        cur = _run(["crontab", "-l"])
        keep = [x for x in (cur.stdout.splitlines() if cur.returncode == 0 else []) if not x.endswith(CRON_TAG_.format(a=account))]
        subprocess.run(["crontab", "-"], input="\n".join(keep) + "\n", capture_output=True, text=True, timeout=60)
        return "cron: line removed"
    if kind == "schtasks" and shutil.which("schtasks"):
        _run(["schtasks", "/Delete", "/F", "/TN", WIN_TASK_.format(a=account)])
        return "schtasks: task removed"
    return f"{kind}: nothing to remove here"


def describe() -> dict:
    return {"os": os_name(), "deploy": deploy_target(), "scheduler": scheduler_for(), "python": python(),
            "config_dir": str(config_dir()), "repo": str(ROOT)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="smm.host", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--install", metavar="ACCOUNT")
    ap.add_argument("--remove", metavar="ACCOUNT")
    a = ap.parse_args(argv)
    if a.install:
        print(install_schedule(a.install))
    elif a.remove:
        print(remove_schedule(a.remove))
    else:
        for k, v in describe().items():
            print(f"{k:<11} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
