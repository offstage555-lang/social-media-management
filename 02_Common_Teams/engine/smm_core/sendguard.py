"""One guard inside every sender entry point (V3 final F-L4): a command that sends, publishes, deletes from Postiz or
records the host's yes refuses to run from an agent run or from a Claude Code session (CUE's chat), whatever the shell
wrapper (`python -m`, `python -c`, `env`, `sh -c`): the check is in the process, not in a pattern list.

Allowed callers: the hourly tick's Python jobs (the runner sets SMM_RUNNER_PY=1 for them; publish-due runs inside the
runner process and never reaches a CLI) and the owner's (or host's) own terminal (no CLAUDECODE). Read-only and
take-back commands (status, channels, health, reconcile, withdraw, hold, quota, playlists, list, show) are not guarded.

Round 2 (A-LOW): the guard no longer trusts environment variables alone (a shell can unset CLAUDECODE or set
SMM_RUNNER_PY). It also walks the PARENT PROCESS CHAIN (/proc on Linux, `ps` on macOS): a sender with a Claude Code
process (an agent's `claude -p` or CUE's session) among its ancestors is refused, unless the chain reaches a runner
FIRST that holds a valid runner token (SMM_RUNNER_TOKEN = "<runner pid>:<random>", the same token in the owner-only
file ~/.config/smm/run/<pid>.token, 0600): the hourly tick started from CUE's chat still sends, a sender any agent or
CUE's Bash starts does not. Windows has no cheap parent walk: there only the environment checks apply (DEPLOY_TODO).

Round 3 (FR3-L1): a token file names its runner's start time (a reused pid or a file for another process fails); an
orphaned process that still carries a CLAUDECODE variable (even empty) is refused. A process of the same user that
mints its own token in-process can still pass this check: it is defense in depth only. Since round 3 every send needs
a yes signed with the OWNER's PIN (smm_core.owner), which such a process cannot make.

This is defense in depth: a person's own shell on his own machine can still do anything his user can; the real guard
is that every sender sends only a version with his signed yes in the ledger."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TOKEN_ENV = "SMM_RUNNER_TOKEN"
_MINE: dict = {}


def _token_dir() -> Path:
    from smm_core import host
    return host.config_dir() / "run"


def runner_token() -> str:
    """This process's runner token (made once, 0600, removed at exit): the value for SMM_RUNNER_TOKEN of the tick's own
    Python jobs. Never passed to an agent run."""
    if "v" in _MINE:
        return _MINE["v"]
    import atexit
    import secrets
    import time
    d = _token_dir()
    from smm_core import chain
    chain.private_dir(d)                                 # 0700 (round 5 C5-5)
    for old in d.glob("*.token"):                        # tokens of runners that died long ago
        try:
            if time.time() - old.stat().st_mtime > 2 * 86400:
                old.unlink()
        except OSError:
            pass
    tok = secrets.token_hex(24)
    f = d / f"{os.getpid()}.token"
    fd = os.open(str(f), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as h:
        h.write(f"{tok} {_start_time(os.getpid())}")      # bound to this process's start time (round 3 FR3-L1)
    atexit.register(lambda: f.unlink(missing_ok=True))
    _MINE["v"] = f"{os.getpid()}:{tok}"
    return _MINE["v"]


def _token_pid() -> int:
    """The pid of the runner whose token this process was given, when the token is genuine; else 0."""
    import hmac
    v = os.environ.get(TOKEN_ENV, "")
    pid, _, tok = v.partition(":")
    if not pid.isdigit() or not tok:
        return 0
    try:
        want, _, started = (_token_dir() / f"{pid}.token").read_text().strip().partition(" ")
    except OSError:
        return 0
    if started != _start_time(int(pid)):
        return 0                                         # the pid was reused, or the file was not the runner's own
    return int(pid) if want and hmac.compare_digest(want, tok) else 0


def _start_time(pid: int) -> str:
    """The process's start time (/proc stat field 22, or ps lstart): a token file names one live process only."""
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        pass
    if sys.platform.startswith("win"):
        return ""
    try:
        return subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _parent(pid: int) -> tuple[int, str]:
    """(parent pid, command line) of pid; (0, '') when unknown."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
        ppid = int(stat.rsplit(")", 1)[1].split()[1])
        cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")
        return ppid, cmd
    except (OSError, ValueError, IndexError):
        pass
    if sys.platform.startswith("win"):
        return 0, ""
    try:
        out = subprocess.run(["ps", "-o", "ppid=,command=", "-p", str(pid)], capture_output=True, text=True, timeout=5).stdout.strip()
        ppid, _, cmd = out.partition(" ")
        return int(ppid), cmd.strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0, ""


def is_claude(cmd: str) -> bool:
    parts = cmd.split()
    if not parts:
        return False
    first = os.path.basename(parts[0]).lower()
    return first in ("claude", "claude.exe") or any("claude-code" in x or x.endswith("/claude") or
                                                    os.path.basename(x).lower() in ("claude", "claude.exe") for x in parts[:3])


def runner_env(env: dict | None = None) -> dict:
    """The environment for a sender the tick itself starts (every runner path: Postiz, Graph, LI REST, YT, community,
    Collab): SMM_RUNNER_PY=1 and this runner's token. Never an agent run's variables."""
    e = {k: v for k, v in (os.environ if env is None else env).items() if k not in ("SMM_AGENT_RUN", "HIVE_AGENT_RUN")}
    e.update(SMM_RUNNER_PY="1", **{TOKEN_ENV: runner_token()})
    return e


def _chain() -> str:
    """'runner' when a runner holding the genuine token of SMM_RUNNER_TOKEN is reached walking up the parent processes
    before any Claude Code process; 'claude:<cmd>' when a Claude Code process comes first; '' when neither."""
    if _MINE:
        return "runner"                                  # this process is a runner (it made its own token)
    runner = _token_pid()
    pid = os.getpid()
    for _ in range(64):
        ppid, _ = _parent(pid)
        if ppid <= 1:
            if "CLAUDECODE" in os.environ:               # round 3 FR3-L1: an orphan (setsid -f, nohup) that still carries
                return "claude:(orphaned from a Claude Code session)"   # Claude Code's variable, even emptied
            return ""
        if runner and ppid == runner:
            return "runner"                              # the tick's own job (its runner may itself be under CUE)
        _, cmd = _parent(ppid)
        if is_claude(cmd):
            return "claude:" + cmd[:80]
        pid = ppid
    return ""


def claude_ancestor() -> str:
    """'' or the command line of the nearest Claude Code ancestor that no token-holding runner sits below."""
    c = _chain()
    return c[7:] if c.startswith("claude:") else ""


def why_refused() -> str:
    """Round 2 B: the main deploy runs the tick under Claude Code (CLAUDECODE set, a claude ancestor). A sender whose
    parent chain reaches the RUNNER with its genuine token first is the tick's own: allowed whatever CLAUDECODE says. An
    agent run, CUE's chat shell, or any process under a claude without that runner below it: refused."""
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        return "inside an agent run"
    c = _chain()
    if c == "runner":
        return ""
    if os.environ.get("CLAUDECODE"):
        return "from a Claude Code session (CUE's chat): senders run only in the hourly tick or in the owner's own terminal"
    if c.startswith("claude:"):
        return "under a Claude Code process (an agent run or CUE's chat), whatever its environment says"
    return ""


def refused(what: str) -> bool:
    """True (and says why) when this caller may not send: the entry point then returns exit code 2."""
    w = why_refused()
    if w:
        print(f"REFUSED: {what} {w} (D-20)")
    return bool(w)
