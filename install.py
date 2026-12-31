#!/usr/bin/env python3
"""One-command install on any machine: macOS, Linux (server or desktop), Windows, and the Claude Code cloud (D-22).

    python3 install.py <account>            macOS / Linux / Claude Code (Windows: py install.py <account>)
    python3 install.py <account> --yes      no questions: install what is free and automatic; logins become NEED lines
    python3 install.py <account> --no-timer skip the hourly job (e.g. a test machine, or the Claude Code cloud task)
    python3 install.py <account> --extras youtube   pip extras to install (default all = dev,media,youtube; the cloud
                                            task uses youtube for the Drive API: fast, no 1-2 GB media stack)

The same 7 steps everywhere, Python only (install.sh and install.ps1 are thin wrappers that find a Python 3.10+ first):
  1 Python 3.10+           this interpreter (the wrappers install one when it is missing)
  2 .venv + packages       private virtual environment at the repo root; pip install -e 02_Common_Teams/engine (the
                           common engine smm_core, D-27) and -e "<team>[all]" for every built platform team (03_Instagram
                           first) with its constraints.txt; skipped when pyproject + constraints did not change (stamp)
  3 agents and skills      into Claude Code (.claude/ at the repo root: python -m smm.install, every built team + CUE)
  4 account folder         accounts/<account>/ (git-ignored): python -m smm.runner start per team; then the onboarding
                           status (python -m smm.onboard --account <a> --status: CUE asks the missing profile answers)
  5 every tool             each enabled team's team/tools.json (03_Instagram, 04_YouTube) through smm.setup_tools: free tools install by themselves with
                           this OS's command (Homebrew, apt-get/dnf, winget, pip); sudo and piped scripts are shown as
                           NEED lines for the owner; then the logins one at a time (hidden prompts)
  6 hourly job             smm.host picks launchd (macOS), a systemd user timer or cron (Linux), Task Scheduler
                           (Windows); in the Claude Code cloud it prints the scheduled-task steps instead
  7 next step              what is left, in plain words
Safe to run again (each step checks first). Account name: letters, digits, _ and - (1-40).
Test hooks: SMM_SKIP_PIP=1, SMM_SETUP_PYTHON=<python> (setup_tools' python only; the .venv is always made), SMM_SCHED_DIR=<dir> (write the timer there, do not enable it).
"""
import hashlib
import os
import re
import subprocess
from types import SimpleNamespace
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAM = ROOT / "03_Instagram"                 # the first platform team (the shims `smm.*` live in its src/)
ENGINE = ROOT / "02_Common_Teams" / "engine"  # the common engine smm_core (D-27)


def teams():
    """Every built platform team (a folder with platform.json "built": true), 03_Instagram first."""
    sys.path.insert(0, str(ENGINE))
    from smm_core import platforms
    return platforms.built(ROOT)


def enabled_teams(account):
    """The built teams this account uses: its profile's platforms.<id>.enabled (config.json, from onboarding). Before
    onboarding (no answer yet) every built team, so nothing is missed; an answered 'no' skips that team's setup."""
    import json
    try:
        pl = json.loads((ROOT / "accounts" / account / "config.json").read_text(encoding="utf-8")).get("platforms") or {}
    except (OSError, ValueError, AttributeError):
        pl = {}
    out = [p for p in teams() if not isinstance(pl.get(p.id), dict) or pl[p.id].get("enabled", p.id == "instagram")]
    return out or teams()[:1]


ACCOUNT_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


def say(msg):
    print(f"\n== {msg}", flush=True)


def venv_python():
    return ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(cmd, cwd=None, env=None, check=False):
    p = subprocess.run([str(c) for c in cmd], cwd=str(cwd) if cwd else None, env=env)
    if check and p.returncode != 0:
        sys.exit(p.returncode)
    return p.returncode


def stamp_of():
    h = hashlib.sha256()
    for f in [ENGINE / "pyproject.toml"] + [p.folder / n for p in teams() for n in ("pyproject.toml", "constraints.txt")]:
        if f.exists():
            h.update(f.read_bytes())
    h.update(sys.version.encode())
    return h.hexdigest()


def make_venv():
    py = venv_python()
    if py.exists():
        return py
    r = subprocess.run([sys.executable, "-m", "venv", str(ROOT / ".venv")], capture_output=True, text=True)
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
        if "ensurepip" in (r.stderr or "") or "venv" in (r.stderr or ""):
            print("NEED PYTHON_VENV: this Python cannot make a virtual environment. Ubuntu/Debian: "
                  "sudo apt-get install -y python3-venv   (Fedora: sudo dnf install -y python3-pip); then run install again")
        else:
            print(f"NEED PYTHON_VENV: python -m venv failed: {msg[0][:200]}")
        sys.exit(1)
    return py


def pip_install(py, extras="all"):
    if os.environ.get("SMM_SKIP_PIP") == "1":
        print("SMM_SKIP_PIP=1: pip skipped (test)")
        return
    stamp = ROOT / ".venv" / ".smm_stamp"
    want = stamp_of() + ":" + extras
    if stamp.exists() and stamp.read_text(encoding="utf-8").strip() == want:
        print("packages already installed for this pyproject/constraints (stamp): skipped")
        return
    run([py, "-m", "pip", "install", "-q", "--upgrade", "pip"])
    if run([py, "-m", "pip", "install", "-q", "-e", str(ENGINE)]) != 0:
        print("NEED PIP: pip could not install the common engine (02_Common_Teams/engine); fix the message above, then run again")
        sys.exit(1)
    for p in teams():
        if not (p.folder / "pyproject.toml").exists():
            continue
        cmd = [py, "-m", "pip", "install", "-q", "-e", f"{p.folder}[{extras}]"]
        if (p.folder / "constraints.txt").exists():
            cmd += ["-c", str(p.folder / "constraints.txt")]
        if run(cmd) != 0:
            print("pip install failed: retrying without the constraints file (a newer platform may need newer wheels)")
            if run(cmd[:-2] if "-c" in cmd else cmd) != 0:
                print("NEED PIP: pip could not install the packages (see above); fix the network or the message, then run again")
                sys.exit(1)
    stamp.write_text(want, encoding="utf-8")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if sys.version_info < (3, 10):
        print(f"NEED PYTHON: Python 3.10+ is needed (this is {sys.version.split()[0]}). macOS: ./install.sh <account> "
              "(installs it with Homebrew); Linux: sudo apt-get install -y python3 python3-venv; Windows: .\\install.ps1 <account>")
        return 1
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    account, flags = argv[0], argv[1:]
    if not ACCOUNT_RE.match(account):
        print("Account name: letters, digits, _ and - only (1-40), e.g. mybrand")
        return 2
    yes = "--yes" in flags
    timer = "--no-timer" not in flags
    extras = "all"
    if "--extras" in flags:
        i = flags.index("--extras")
        extras = flags[i + 1] if i + 1 < len(flags) else ""
        if not re.fullmatch(r"[a-z]+(,[a-z]+)*", extras):
            print("--extras: comma separated names from dev, media, youtube, all")
            return 2
    sys.path.insert(0, str(ENGINE))
    from smm_core import host

    say(f"1/7 Python {sys.version.split()[0]} on {host.os_name()} (deploy target: {host.deploy_target()})")
    say("2/7 .venv and Python packages")
    py = Path(make_venv())
    pip_install(py, extras)
    env = dict(os.environ, SMM_EXTRAS=extras, PYTHONPATH=os.pathsep.join([str(ENGINE), str(TEAM / "src")]) + (os.pathsep + os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else ""),
               SMM_SETUP_PYTHON=os.environ.get("SMM_SETUP_PYTHON") or str(py), PYTHONIOENCODING="utf-8")
    say("3/7 agents and skills (Claude Code, .claude/ at the repo root)")
    for p in teams():
        run([py, "-m", "smm_core.install"], cwd=p.folder, env=dict(env, SMM_PLATFORM=p.id), check=True)
    say(f"4/7 account folder accounts/{account}")
    for p in teams():
        r = subprocess.run([str(py), "-m", "smm_core.runner", "start", "--account", account], cwd=str(TEAM), env=dict(env, SMM_PLATFORM=p.id),
                           capture_output=True, text=True)
        print(f"{p.name}: " + ("ok" if r.returncode == 0 else (r.stdout + r.stderr)[-300:]))
    r = subprocess.run([str(py), "-m", "smm_core.onboard", "--account", account, "--status"], cwd=str(TEAM), env=env, capture_output=True, text=True)
    print((r.stdout or r.stderr).strip()[-400:] + "\n" + __import__("smm_core.messages", fromlist=["M"]).M("install.onboard"))
    if host.is_cloud():                       # D-22: secrets come from the task's environment, so the tool checks see them
        from smm_core import cloud
        keys = cloud.materialize_env(SimpleNamespace(name=account, dir=ROOT / "accounts" / account))
        print(f"cloud: {len(keys)} secret(s) from the task environment written to accounts/{account}/.env (names only: "
              f"{', '.join(keys) or 'none'})")
    say("5/7 tools (each enabled team's team/tools.json: 03_Instagram, 04_YouTube, ...)")
    tools_rc = 0
    for p in enabled_teams(account):
        penv = dict(env, SMM_PLATFORM=p.id)
        run([py, "-m", "smm_core.setup_tools", "--list"], cwd=TEAM, env=penv)
        tools_rc = run([py, "-m", "smm_core.setup_tools", "--account", account] + (["--yes"] if yes else []), cwd=TEAM, env=penv) or tools_rc
    say("6/7 hourly run (smm.host: launchd / systemd or cron / Task Scheduler / Claude Code scheduled task)")
    if timer:
        run([py, "-m", "smm_core.host", "--install", account], cwd=TEAM, env=env)
    else:
        print("--no-timer: skipped")
    say("7/7 next step")
    from smm_core.messages import M          # owner-facing lines in the profile's owner_language (D-27)
    print(M("install.ready", p0=account) if tools_rc == 0 else M("install.left", p0=account))
    print(f"Status: accounts/{account}/<platform>/board/tools_status.md   |   Deploy targets: INSTALL_GUIDE.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
