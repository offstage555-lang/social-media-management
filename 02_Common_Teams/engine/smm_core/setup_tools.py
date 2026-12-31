"""Install, check and log in every tool the team uses, from team/tools.json (one list, one order).
Run from the team folder (03_Instagram/, 04_YouTube/, ...; SMM_PLATFORM picks the team, D-27), or from the repo root
through install.py. Works in a fresh clone too, before any pip install.

    python3 -m smm.setup_tools --account A            check all; install every free missing tool; then one login at a time
    python3 -m smm.setup_tools --account A --check    check only: change nothing, ask nothing
    python3 -m smm.setup_tools --account A --yes      no questions: install what is free and automatic; logins become NEED lines
    python3 -m smm.setup_tools --account A --verify   live calls for the logins already done (Meta, Postiz, sheet, YouTube, Claude)
    python3 -m smm.setup_tools --list                 the tool list, one line each (CUE shows it when it introduces itself)
    python3 -m smm.setup_tools --account A --timer    the hourly job for this machine (smm.host: launchd on macOS, a systemd
                                                      user timer or cron on Linux, Task Scheduler on Windows; in the Claude
                                                      Code cloud it prints the scheduled-task steps). --launchd: same thing.
    python3 -m smm.setup_tools --probe <tool id> [--account A]   exit 0 when that tool is ready (used by tools.json checks)
    ... --platform youtube                           the same for another team (re-runs with SMM_PLATFORM=youtube)

What happens, in order:
  1. Install phase (kinds system, python, claude-skill): check -> install if missing and free -> check again.
     Homebrew itself is installed only with the owner's typed yes (official script; it asks for the Mac password itself);
     --yes never installs it and prints a NEED line instead. Docker Desktop is the same (typed yes). The Postiz stack
     (smm.postiz_stack up) installs and starts by itself once Docker runs (D-20).
     On Linux and Windows, a command with sudo or a shell pipe is never run by setup: it is shown as a NEED line.
     The install command is chosen per OS from tools.json "install": macos (Homebrew), linux (apt-get) or linux_dnf
     (Fedora/RHEL, when there is dnf and no apt-get), windows (winget), any (pip and our own Python commands).
     Tools with "os" (or "deploy") for another system are skipped (n/a); tools with "platforms" for a team that is not
     enabled (SMM_PLATFORMS, else the account profile's enabled platforms, else the active team) are listed as "later".
  2. Login phase (kinds login, api): for each one not ready, the owner gets the exact steps, the link opens in the browser,
     secrets are typed in the hidden prompt of 01_Main_Manager/setup/set_secret.py (never shown, never in chat), and a
     live call verifies it where possible.
  3. Writes accounts/A/<platform data_dir>/board/tools_status.json and tools_status.md (short Hinglish summary). No secret is ever
     written there or printed. Safe to run again any time (idempotent).

Exit code: 0 when every "must" tool is ready, 1 otherwise (the NEED lines say what is left). Standard library only.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json)
from smm_core import fileio, host, journal, platforms, toolbox

TEAM = toolbox.TEAM
from smm_core.profile import TZ, tz_label as _tzl  # noqa: E402  (the active account's timezone, D-27)
INSTALL_KINDS = ("system", "python", "claude-skill")
LOGIN_KINDS = ("login", "api")
PROBE_PREFIX = "{python} -m smm.setup_tools --probe "
PROBE_PREFIXES = (PROBE_PREFIX, "{python} -m smm_core.setup_tools --probe ")
ACCOUNT_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
OWNER_CMD = "python3 install.py {a} from the repo root, or this team only: cd {team} && python3 -m smm.setup_tools --account {a}{plat}"


def owner_cmd(account: str) -> str:
    pid = platforms.active_id()
    return OWNER_CMD.format(a=account, team=TEAM.name, plat="" if pid == "instagram" else f" --platform {pid}")


def os_name() -> str:
    """macos | linux | windows (SMM_OS overrides)."""
    return host.os_name()


def enabled_platforms(account: str | None = None) -> set[str]:
    """SMM_PLATFORMS (comma list), else the account profile's enabled platforms (config.json platforms.<id>.enabled),
    else the active team only."""
    if os.environ.get("SMM_PLATFORMS"):
        return {x.strip() for x in os.environ["SMM_PLATFORMS"].split(",") if x.strip()}
    out = {platforms.active_id()}
    if account:
        cfg = fileio.load_json(root_dir() / "accounts" / account / "config.json", {})
        pl = cfg.get("platforms") if isinstance(cfg, dict) else None
        if isinstance(pl, dict):
            out |= {k for k, v in pl.items() if isinstance(v, dict) and v.get("enabled")}
    return out


def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or TEAM.parent)


def py() -> str:
    """The python that gets the pip installs: SMM_SETUP_PYTHON, else the repo's .venv (install.py makes it; bin/python,
    or Scripts\\python.exe on Windows), else this one."""
    return host.python()


def brew_dirs() -> list[str]:
    return [d for d in (os.environ.get("SMM_BREW_DIRS") or "/opt/homebrew/bin:/usr/local/bin").split(":") if d]


def add_brew_to_path() -> str | None:
    """Homebrew lives in /opt/homebrew/bin on Apple Silicon (not on macOS's default PATH) or /usr/local/bin on Intel.
    Put the one that exists on PATH for the rest of this run (what `brew shellenv` does). Returns its folder. macOS only."""
    if os_name() != "macos" and not os.environ.get("SMM_BREW_DIRS"):
        return None
    parts = os.environ.get("PATH", "").split(os.pathsep)
    for d in brew_dirs():
        if d and os.access(os.path.join(d, "brew"), os.X_OK):
            if d not in parts:
                os.environ["PATH"] = os.pathsep.join([d] + parts)
            return d
    return None


class Ctx:
    def __init__(self, account: str | None, yes: bool = False, check_only: bool = False, out=print, ask=input):
        self.account, self.yes, self.check_only = account, yes, check_only
        self.root = root_dir()
        self.out, self.ask = out, ask
        self.verify_live = False
        self.interactive = not yes and not check_only and sys.stdin.isatty() if ask is input else not yes and not check_only

    @property
    def acc_dir(self) -> Path:
        return self.root / "accounts" / (self.account or "_none")

    @property
    def ig(self) -> Path:
        return self.acc_dir / platforms.active().data_dir

    def fmt(self, s: str) -> str:
        return (s.replace("{python}", shlex.quote(py())).replace("{team}", shlex.quote(str(TEAM)))
                 .replace("{root}", shlex.quote(str(self.root))).replace("{account}", shlex.quote(self.account or "")))

    def env(self) -> dict:
        return fileio.read_env(self.acc_dir / ".env")

    def cfg(self) -> dict:
        d = fileio.load_json(self.ig / "config.json", {})
        return d if isinstance(d, dict) else {}

    def save_cfg(self, upd: dict) -> None:
        c = self.cfg()
        c.update(upd)
        fileio.atomic_write_json(self.ig / "config.json", c)
        journal.note(self.acc_dir, self.ig / "config.json")


# ---------- probes: offline "is it ready" checks (no network, no secrets printed) ----------

def _has(ctx: Ctx, *keys: str) -> bool:
    e = ctx.env()
    return all(e.get(k) for k in keys)


def _claude_login(ctx: Ctx) -> bool:
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY") or host.claude_env_file():
        return True
    if (Path(os.environ.get("CLAUDE_CONFIG_DIR", host.home() / ".claude")) / ".credentials.json").exists():
        return True
    if os_name() == "macos" and shutil.which("security"):
        try:
            r = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials"], capture_output=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            return False
        return r.returncode == 0
    return False


def _whisper_model(ctx: Ctx) -> bool:
    hub = Path(os.environ.get("HF_HOME", host.home() / ".cache" / "huggingface")) / "hub"
    return any(hub.glob("models--Systran--faster-whisper-small*")) or any(hub.glob("models--*whisper*small*"))


def _playwright_dir() -> Path:
    if os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        return Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"])
    if os_name() == "macos":
        return host.home() / "Library" / "Caches" / "ms-playwright"
    if os_name() == "windows":
        return Path(os.environ.get("LOCALAPPDATA") or host.home() / "AppData" / "Local") / "ms-playwright"
    return host.home() / ".cache" / "ms-playwright"


def _chromium(ctx: Ctx) -> bool:
    return any(_playwright_dir().glob("chromium*"))


def drive_bases() -> list[str]:
    """Where Drive for Desktop shows the owner's Drive: macOS CloudStorage, Windows G:\\My Drive (or any drive letter)."""
    if os.environ.get("SMM_DRIVE_ROOT"):
        return [os.environ["SMM_DRIVE_ROOT"]]
    if os_name() == "windows":
        out = [f"{c}:\\My Drive" for c in "GHIJKLMNOPQRSTUVWXYZ" if Path(f"{c}:\\My Drive").is_dir()]
        return out + glob.glob(str(host.home() / "Google Drive*"))
    return glob.glob(str(host.home() / "Library" / "CloudStorage" / "GoogleDrive-*"))


def _google_drive(ctx: Ctx) -> bool:
    if os.environ.get("SMM_DRIVE_ROOT"):
        return Path(os.environ["SMM_DRIVE_ROOT"]).is_dir()
    if os_name() == "windows":
        pf = Path(os.environ.get("ProgramFiles", "C:\\Program Files")) / "Google" / "Drive File Stream"
        return pf.exists() or bool(drive_bases())
    return Path("/Applications/Google Drive.app").exists() or bool(drive_bases())


def _docker_compose(ctx: Ctx) -> bool:
    """docker compose v2.24+ (the Postiz override uses !override)."""
    try:
        r = subprocess.run(["docker", "compose", "version", "--short"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return False
    m = re.search(r"(\d+)\.(\d+)", r.stdout or "")
    return r.returncode == 0 and bool(m) and (int(m.group(1)), int(m.group(2))) >= (2, 24)


def _drive_api(ctx: Ctx) -> bool:
    e = ctx.env()
    have = e.get("GOOGLE_SERVICE_ACCOUNT_JSON") or os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON") or e.get("SMM_RCLONE_REMOTE") \
        or os.environ.get("SMM_RCLONE_REMOTE")
    return bool(have) and bool(ctx.cfg().get("drive_folders"))


def _drive_folders(ctx: Ctx) -> bool:
    c = ctx.cfg()
    return all(c.get(k) and Path(c[k]).is_dir() for k in ("video_inbox", "edited_inbox"))


def _stack_env() -> dict:
    from smm_core import postiz_stack
    return postiz_stack.read_env(postiz_stack.base_dir() / "stack.env")


def _postiz_stack(ctx: Ctx) -> bool:
    from smm_core import postiz_stack
    return (postiz_stack.compose_dir() / "docker-compose.override.yml").exists() and postiz_stack.health(0)


def _postiz_public_url(ctx: Ctx) -> bool:
    e = _stack_env()
    return e.get("POSTIZ_PUBLIC_URL", "").startswith("https://") or e.get("STORAGE_PROVIDER") == "cloudflare"


def _stack_has(*keys: str):
    return lambda ctx: all(_stack_env().get(k) for k in keys)


def _postiz_channel(ctx: Ctx, platform_: str | None = None) -> bool:
    from smm_core import publisher
    c = (publisher.postiz_cfg(ctx.ig).get("channels") or {}).get(platform_ or platforms.active_id())
    return bool(c.get("id") if isinstance(c, dict) else c)


def _guest_folders(ctx: Ctx) -> bool:
    """YouTube: the video, edited (INPUT/02_EDITED/youtube) and guest (INPUT/04_GUESTS) inboxes exist."""
    c = ctx.cfg()
    return all(c.get(k) and Path(c[k]).is_dir() for k in ("video_inbox", "edited_inbox", "guest_inbox"))


def _owner_said(key: str):
    """A step only the owner can do and only he can confirm (e.g. phone verification): config.json <key>: true."""
    return lambda ctx: ctx.cfg().get(key) is True


def _tool_ok(rel: str, *args: str):
    """Run a team tool's own --check (exit 0 = ready)."""
    def f(ctx: Ctx) -> bool:
        tool = TEAM / rel
        if not tool.is_file() or not ctx.account:
            return False
        try:
            r = subprocess.run([py(), str(tool), "--account", ctx.account, *args], capture_output=True, timeout=120,
                               cwd=str(ctx.root), env=dict(os.environ, SMM_ROOT=str(ctx.root)))
        except (OSError, subprocess.TimeoutExpired):
            return False
        return r.returncode == 0
    return f


def _app_review(ctx: Ctx) -> bool:
    p = ctx.ig / "board" / "meta_permissions.json"
    try:
        granted = set(json.loads(p.read_text(encoding="utf-8")).get("granted", []))
    except (OSError, json.JSONDecodeError):
        return False
    return {"instagram_manage_messages", "instagram_manage_comments"} <= granted   # hashtag access: data/hashtag_budget.json "access"


def _agents(ctx: Ctx) -> bool:
    """This team's agents and skills are in .claude/, recorded for it and identical to the repo (read-only)."""
    from smm_core.install import check as _install_check
    return not _install_check(TEAM)


PROBES = {
    "claude-login": _claude_login,
    "smm-agents": _agents,
    "whisper-model": _whisper_model,
    "chromium": _chromium,
    "google-drive": _google_drive,
    "drive-folders": _drive_folders,
    "docker-compose": _docker_compose,
    "drive-api": _drive_api,
    "meta-graph": lambda c: _has(c, "IG_USER_ID", "IG_ACCESS_TOKEN"),
    "meta-app-review": _app_review,
    "postiz-stack": _postiz_stack,
    "postiz-public-url": _postiz_public_url,
    "postiz-api": lambda c: _has(c, "POSTIZ_API_URL", "POSTIZ_API_KEY"),
    "postiz-meta-app": lambda c: _stack_has("FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET")(c) or _stack_has("INSTAGRAM_APP_ID", "INSTAGRAM_APP_SECRET")(c),
    "postiz-channel-instagram": lambda c: _postiz_channel(c, "instagram"),
    "postiz-channel-youtube": lambda c: _postiz_channel(c, "youtube"),
    "google-cloud-project": lambda c: _has(c, "YT_CLIENT_ID", "YT_CLIENT_SECRET"),
    "yt-oauth": _tool_ok("tools/yt_oauth.py", "--check"),
    "youtube-verified": _owner_said("channel_verified"),
    "drive-folders-youtube": _guest_folders,
    "postiz-youtube-app": _stack_has("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET"),
    "postiz-facebook-app": _stack_has("FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET"),
    "fb-page-token": lambda c: _has(c, "FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN"),
    "fb-app-review": _tool_ok("tools/fb_token.py", "--check", "--scopes"),   # V3 C-12: done only when no scope is missing
    "postiz-linkedin-app": _stack_has("LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET"),
    "li-developer-app": lambda c: _has(c, "LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET") or _stack_has("LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET")(c),
    "li-member-token": lambda c: _has(c, "LI_MEMBER_TOKEN", "LI_MEMBER_URN"),
    "li-org-token": lambda c: _has(c, "LI_ORG_TOKEN", "LI_ORG_URN"),
    "li-token-scopes": _tool_ok("tools/li_token.py", "--check", "--scopes"),   # D-37: done only when the products are granted
    "input-sheet": lambda c: _has(c, "INPUT_SHEET_URL", "INPUT_SHEET_TOKEN"),
    "youtube-api": lambda c: _has(c, "YOUTUBE_API_KEY"),
    "news-feeds": lambda c: bool(c.cfg().get("news_feeds")),
}


def _platform_folders(ctx: Ctx) -> bool:
    """A team's video and edited inboxes (INPUT/01_VIDEO, INPUT/02_EDITED/<platform>) exist."""
    c = ctx.cfg()
    return all(c.get(k) and Path(c[k]).is_dir() for k in ("video_inbox", "edited_inbox"))


def probe_fn(pid: str):
    """A fixed probe, a generic one (postiz-channel-<platform>, drive-folders-<platform>, owner-said-<config key>), or one
    for a pinned third-party CLI / skill group of 02_Common_Teams/third_party/skills.lock.json (D-26)."""
    if pid in PROBES:
        return PROBES[pid]
    if pid.startswith("postiz-channel-"):
        return lambda c: _postiz_channel(c, pid[len("postiz-channel-"):])
    if pid.startswith("drive-folders-"):
        return _platform_folders
    if pid.startswith("owner-said-"):
        return _owner_said(pid[len("owner-said-"):].replace("-", "_"))
    from smm_core import skillfinder
    try:
        lk = skillfinder.load_lock()
    except (OSError, ValueError):
        return None
    if pid in lk.get("npm", {}):
        return lambda ctx: skillfinder.npm_status(pid)
    if pid in lk.get("groups", {}):
        return lambda ctx: skillfinder.status(pid)
    return None


def check(ctx: Ctx, tool: dict) -> bool:
    for cmd in tool["check"]:
        pre = next((x for x in PROBE_PREFIXES if cmd.startswith(x)), "")
        if pre:
            pid = cmd[len(pre):].split()[0]
            try:
                f = probe_fn(pid)
                if f is None or not f(ctx):
                    return False
            except Exception:
                return False
            continue
        try:
            r = subprocess.run(shlex.split(ctx.fmt(cmd)), capture_output=True, timeout=180, cwd=str(TEAM))
        except (OSError, subprocess.TimeoutExpired):
            return False
        if r.returncode != 0:
            return False
    return True


# ---------- install ----------

def _nid(t: dict) -> str:
    return t["id"].upper().replace("-", "_")


def _cmd_for_os(t: dict) -> str:
    """The install command for this OS: its own key, then linux_dnf on Fedora/RHEL (dnf, no apt-get), then 'any'."""
    inst = t.get("install") or {}
    o = os_name()
    if o == "linux" and inst.get("linux_dnf") and shutil.which("dnf") and not shutil.which("apt-get"):
        return inst["linux_dnf"]
    return inst.get(o) or inst.get("any", "")


def install(ctx: Ctx, tool: dict) -> tuple[bool, str]:
    inst = tool.get("install") or {}
    cmd = _cmd_for_os(tool)
    if not cmd:
        return False, "nothing to install"
    if os_name() != "macos" and (cmd.startswith("sudo ") or "|" in cmd or "sudo " in cmd):
        return False, f"owner command (needs sudo or runs a script): {cmd}"
    cwd = ctx.fmt(tool["cwd"]).strip("'") if tool.get("cwd") else str(TEAM)
    if inst.get("shell"):
        args, shell = cmd, True
    else:
        args, shell = shlex.split(ctx.fmt(cmd)), False
    ctx.out(f"  installing {tool['name']}: {cmd if shell else ' '.join(args)}")
    if os_name() == "windows" and args and not shell and args[0] == "winget" and not shutil.which("winget"):
        return False, "owner command: winget (App Installer from the Microsoft Store) is missing; install it, then run setup again"
    try:
        r = subprocess.run(args, shell=shell, cwd=cwd, timeout=3600,
                           capture_output=not (shell and ctx.interactive), text=True)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"install failed: {e.__class__.__name__}"
    if r.returncode != 0:
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-1:] if r.stdout is not None else []
        return False, f"install exited {r.returncode}" + (f": {tail[0][:160]}" if tail else "")
    return True, "installed"


def start_docker(ctx: Ctx) -> bool:
    """Docker is installed but `docker info` fails: on a Mac open Docker Desktop and wait (SMM_DOCKER_WAIT s, default 120)."""
    if os_name() != "macos" or ctx.check_only or os.environ.get("SMM_NO_BROWSER"):
        return False
    try:
        subprocess.run(["open", "-a", "Docker"], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return False
    import time
    end = time.time() + float(os.environ.get("SMM_DOCKER_WAIT", "120"))
    while time.time() < end:
        try:
            if subprocess.run(["docker", "info"], capture_output=True, timeout=20).returncode == 0:
                return True
        except (OSError, subprocess.TimeoutExpired):
            pass
        time.sleep(5)
    return False


def install_phase(ctx: Ctx, tools: list[dict], status: dict) -> None:
    for t in tools:
        if t["kind"] not in INSTALL_KINDS:
            continue
        row = status[t["id"]]
        if check(ctx, t):
            row.update(ready=True, action="ok")
            continue
        if ctx.check_only:
            row.update(action="missing", note=toolbox.need_line(t["id"], ctx.account or "<a>"))
            continue
        blocked = [r for r in t.get("requires", []) if r in status and not status[r]["ready"]]
        if blocked:
            row.update(action="need", note=f"NEED {_nid(t)}: first {', '.join(blocked)}")
            continue
        if t["id"] == "docker" and shutil.which("docker"):      # installed but the engine is not running
            if start_docker(ctx) and check(ctx, t):
                row.update(ready=True, action="ok", note="")
            else:
                row.update(action="need", note=(M("setup_tools.da6e8382") if os_name() == "macos" else
                                                 M("setup_tools.7ce6a163")))
            continue
        if not t.get("auto_install", True) or (os_name() == "linux" and t["id"] == "docker"):                # Homebrew: only with the owner's typed yes
            who = {"macos": M("setup_tools.533efb5b"), "windows": M("setup_tools.38e6b385"),
                   "linux": M("setup_tools.61723437")}.get(os_name(), "")       # L5: per OS
            if ctx.interactive and ctx.ask(M("setup_tools.eb7fc5cb", p0=t['name'], p1=who)).strip().lower() in ("y", "yes", "haan", "ha"):
                ok, note = install(ctx, t)
            else:
                row.update(action="need", note=f"NEED {_nid(t)}: install once in your terminal: {_cmd_for_os(t)}")
                continue
        else:
            ok, note = install(ctx, t)
        if t["id"] == "homebrew":
            add_brew_to_path()
        if ok and t["id"] == "docker" and not check(ctx, t):      # just installed: open Docker Desktop and wait for the engine
            start_docker(ctx)
        ready = ok and check(ctx, t)
        why = "installed, but its check still fails" if ok else ("run it once in your terminal" if note.startswith("owner command") else note)
        row.update(ready=ready, action="installed" if ready else ("need" if note.startswith("owner command") else "failed"),
                   note="" if ready else f"NEED {_nid(t)}: {why}; try by hand: {ctx.fmt(_cmd_for_os(t))}")


# ---------- logins ----------

def _open(ctx: Ctx, url: str) -> None:
    if not url or os.environ.get("SMM_NO_BROWSER"):
        return
    try:
        if os_name() == "macos" and shutil.which("open"):
            subprocess.run(["open", url], capture_output=True, timeout=20)
        else:
            import webbrowser
            webbrowser.open(url)
    except Exception:
        pass


def find_drive_inputs(ctx: Ctx) -> dict:
    """Look for INPUT/01_VIDEO, 02_EDITED, 03_PHOTO under the Drive for Desktop folder (no network)."""
    for b in drive_bases():
        for depth in ("INPUT", "*/INPUT", "*/*/INPUT", "*/*/*/INPUT"):
            for d in sorted(glob.glob(str(Path(b) / depth))):
                d = Path(d)
                found = {k: str(d / n) for k, n in (("video_inbox", "01_VIDEO"), ("edited_inbox", "02_EDITED"), ("photo_inbox", "03_PHOTO")) if (d / n).is_dir()}
                pid = platforms.active_id()
                if (d / "02_EDITED" / pid).is_dir():                  # D-21: per-platform subfolders of the owner's clips
                    found["edited_inbox"] = str(d / "02_EDITED" / pid)
                if pid == "youtube":
                    (d / "04_GUESTS").mkdir(exist_ok=True)            # the owner's own guest files (D-30)
                    found["guest_inbox"] = str(d / "04_GUESTS")
                if "video_inbox" in found:
                    return found
    return {}


def hidden(key: str) -> bool:
    """Same rule as set_secret.py: these keys are typed without echo."""
    return bool(re.search(r"TOKEN|SECRET|KEY|PASSWORD|URL|WEBHOOK", key, re.I))


def set_secret(ctx: Ctx, key: str) -> None:
    script = ctx.root / "01_Main_Manager" / "setup" / "set_secret.py"
    subprocess.run([py(), str(script), "--account", ctx.account, "--set", key], cwd=str(ctx.root))


def stack_cmd(ctx: Ctx, *args: str) -> int:
    """smm.postiz_stack in the owner's terminal (its prompts are hidden; nothing is captured here)."""
    eng = str(Path(__file__).resolve().parents[1])                 # 02_Common_Teams/engine: works from any team folder
    pp = os.pathsep.join(x for x in (eng, os.environ.get("PYTHONPATH", "")) if x)
    return subprocess.run([py(), "-m", "smm_core.postiz_stack", *args], cwd=str(TEAM), env=dict(os.environ, PYTHONPATH=pp)).returncode


def login_one(ctx: Ctx, t: dict) -> None:
    lg = t.get("login") or {}
    ctx.out(f"\n== {t['name']} ({t['priority']}) — {t['purpose']}")
    for i, s in enumerate(lg.get("steps", []), 1):
        ctx.out(f"  {i}. {s}")
    link = lg.get(f"link_{os_name()}") or lg.get("link")        # L5: Linux uses rclone, not Drive for Desktop
    if link:
        ctx.out(f"  Link: {link}")
        _open(ctx, link)
    if lg.get("command") and t["id"] == "claude-login":
        ctx.out(M("setup_tools.e6dd564d"))
        ctx.ask(M("setup_tools.951f9de8"))
    if t["id"] == "google-drive":
        ctx.ask(M("setup_tools.477a6885"))
    if t["id"] == "youtube-verified":
        if ctx.ask("  Channel phone-verified (youtube.com/verify)? [y/N] ").strip().lower() in ("y", "yes", "haan", "ha"):
            ctx.save_cfg({"channel_verified": True})
    if t["id"].startswith("owner-said-") and (t.get("login") or {}).get("ask"):
        if ctx.ask(f"  {t['login']['ask']} [y/N] ").strip().lower() in ("y", "yes", "haan", "ha"):
            ctx.save_cfg({t["id"][len("owner-said-"):].replace("-", "_"): True})
    if t["id"] in ("drive-folders", "drive-folders-youtube") or t["id"].startswith("drive-folders-"):
        found = find_drive_inputs(ctx)
        if found:
            ctx.out("  Mile: " + "; ".join(f"{k} = {v}" for k, v in found.items()))
            if ctx.ask(M("setup_tools.1768d1a9")).strip().lower() in ("", "y", "yes", "haan", "ha"):
                ctx.save_cfg(found)
        keys = {"drive-folders": ("video_inbox", "edited_inbox", "photo_inbox"), "drive-folders-youtube": ("video_inbox", "edited_inbox", "guest_inbox")}
        for k in keys.get(t["id"], ("video_inbox", "edited_inbox")):
            if not ctx.cfg().get(k):
                v = ctx.ask(M("setup_tools.28dee6db", p0=k)).strip()
                if v and Path(os.path.expanduser(v)).is_dir():
                    ctx.save_cfg({k: os.path.expanduser(v)})
    if t["id"] == "news-feeds":
        v = ctx.ask(M("setup_tools.a8a6480d")).strip()
        feeds = [u.strip() for u in v.split(",") if u.strip().startswith(("https://", "http://"))]
        if feeds:
            ctx.save_cfg({"news_feeds": feeds})
    if t["id"] == "postiz-public-url":
        v = ctx.ask(M("setup_tools.ad5bfff4")).strip()
        if v.startswith("https://"):
            stack_cmd(ctx, "set-url", v)
            stack_cmd(ctx, "up")
    keys = lg.get("stack_keys", [])
    if keys and not all(_stack_env().get(k) for k in keys):
        ctx.out(M("setup_tools.77364f37"))
        stack_cmd(ctx, "callbacks")
        for k in keys:
            if not _stack_env().get(k):
                ctx.out(f"  {k}: " + (M("setup_tools.8cb31484") if hidden(k) else "shown (Enter = skip)"))
                stack_cmd(ctx, "set-provider", k)
        if all(_stack_env().get(k) for k in keys):
            stack_cmd(ctx, "up")
    if t["id"].startswith("postiz-channel-") and ctx.env().get("POSTIZ_API_KEY"):
        ok, note = VERIFY["postiz"](ctx)
        ctx.out("  " + note)
        v = ctx.ask(M("setup_tools.1edf0041")).strip()
        if v:
            r = subprocess.run([py(), str(TEAM / "tools" / "postiz_publish.py"), "--account", ctx.account, "channels", "--save", f"{t['id'].rsplit('-', 1)[1]}={v}"],
                               cwd=str(ctx.root), capture_output=True, text=True, timeout=120, env=dict(os.environ, SMM_ROOT=str(ctx.root)))
            ctx.out("  " + ((r.stdout.strip().splitlines() or [""])[-1] or r.stderr.strip()[-150:]))
    for key in lg.get("secrets", []):
        if not ctx.env().get(key):
            ctx.out(f"  {key}: " + (M("setup_tools.c14db563") if hidden(key)
                                    else "type it in the prompt (not a secret, so it is shown; Enter = skip)"))
            set_secret(ctx, key)
    if lg.get("after") and all(ctx.env().get(k) for k in lg.get("secrets", [])):
        subprocess.run(shlex.split(ctx.fmt(lg["after"])), cwd=str(ctx.root))


def login_phase(ctx: Ctx, tools: list[dict], status: dict) -> None:
    for t in tools:
        if t["kind"] not in LOGIN_KINDS:
            continue
        row = status[t["id"]]
        if check(ctx, t):
            row.update(ready=True, action="ok")
            continue
        blocked = [r for r in t.get("requires", []) if r in status and not status[r]["ready"]]
        lg = t.get("login") or {}
        hint = owner_cmd(ctx.account or "<a>")
        if t["id"] == "meta-app-review" and not blocked and (ctx.interactive or ctx.verify_live):
            ok, note = VERIFY["meta_permissions"](ctx)          # writes board/meta_permissions.json; then re-check
            if check(ctx, t):
                row.update(ready=True, action="ok", verified=True, note=note)
                continue
        if ctx.interactive and not blocked:
            login_one(ctx, t)
            if check(ctx, t):
                row.update(ready=True, action="logged in")
                if lg.get("verify") in VERIFY:
                    ok, note = VERIFY[lg["verify"]](ctx)
                    row.update(verified=ok, note=note)
                    ctx.out(("  OK: " if ok else "  CHECK FAILED: ") + note)
                continue
        row.update(action="login_needed",
                   note=(f"NEED {_nid(t)}: " + (f"first {', '.join(blocked)}; " if blocked else "") +
                         f"owner step: {lg.get(f'link_{os_name()}') or lg.get('link') or t['name']} ({hint})"))


# ---------- live verification (only for logins; never prints a secret) ----------

def _graph(ctx: Ctx, path: str, params: dict) -> dict:
    from smm_core.platforms import hook
    graph = hook("api")
    e = ctx.env()
    e.setdefault("IG_GRAPH_HOST", "graph.facebook.com")
    e.setdefault("IG_API_VERSION", "v26.0")
    return graph.get(e, path, params)


def v_meta(ctx: Ctx) -> tuple[bool, str]:
    r = _graph(ctx, ctx.env().get("IG_USER_ID", "me"), {"fields": "username,followers_count"})
    if "error" in r:
        return False, f"Meta call failed: {r['error'][:150]}"
    return True, f"Meta OK: @{r.get('username', '?')}, {r.get('followers_count', '?')} followers"


def v_meta_permissions(ctx: Ctx) -> tuple[bool, str]:
    r = _graph(ctx, "me/permissions", {})
    if "error" in r:
        return False, f"permissions not read: {r['error'][:150]} (only with Facebook Login tokens)"
    granted = sorted(p["permission"] for p in r.get("data", []) if p.get("status") == "granted")
    f = ctx.ig / "board" / "meta_permissions.json"
    fileio.atomic_write_json(f, {"granted": granted, "checked": datetime.now(TZ).isoformat(timespec="minutes")})
    journal.note(ctx.acc_dir, f)
    return True, "granted: " + ", ".join(granted)


def _postiz_channels(ctx: Ctx) -> tuple[int, str]:
    r = subprocess.run([py(), str(TEAM / "tools" / "postiz_publish.py"), "--account", ctx.account, "channels"], cwd=str(ctx.root),
                       capture_output=True, text=True, timeout=60, env=dict(os.environ, SMM_ROOT=str(ctx.root)))
    return r.returncode, (r.stdout + r.stderr).strip()


def v_postiz(ctx: Ctx) -> tuple[bool, str]:
    rc, out = _postiz_channels(ctx)
    return rc == 0, ("Postiz channels (live API call):\n" + out[:800]) if rc == 0 else f"Postiz call failed: {out[-150:]}"


def v_postiz_channel(ctx: Ctx) -> tuple[bool, str]:
    from smm_core import publisher
    pf = platforms.active()
    c = (publisher.postiz_cfg(ctx.ig).get("channels") or {}).get(pf.id)
    cid = str(c.get("id") if isinstance(c, dict) else c or "")
    rc, out = _postiz_channels(ctx)
    if rc != 0:
        return False, f"Postiz call failed: {out[-150:]}"
    line = next((l for l in out.splitlines() if l.split("  ")[0] == cid), "")
    if not line:
        return False, f"channel {cid} is not in Postiz any more: connect {pf.name} again and save its id"
    if "DISABLED" in line:
        return False, f"{pf.name} channel is disabled in Postiz: reconnect it" + (" (Meta login)" if pf.id == "instagram" else "")
    return True, f"{pf.name} channel live in Postiz: " + line[:120]


def v_sheet(ctx: Ctx) -> tuple[bool, str]:
    r = subprocess.run([py(), str(ctx.root / "01_Main_Manager" / "scripts" / "input_master.py"), "--account", ctx.account, "pull"],
                       cwd=str(ctx.root), capture_output=True, text=True, timeout=120)
    return r.returncode == 0, "sheet pull OK" if r.returncode == 0 else f"sheet pull failed: {(r.stdout + r.stderr).strip()[-150:]}"


def _region() -> str:
    """Any valid region works for this 1-unit check; the profile's first audience region when it is a 2-letter code."""
    from smm_core import profile
    r = [str(x) for x in (profile.current().get("audience_regions") or [])]
    return r[0].upper() if r and re.fullmatch(r"[A-Za-z]{2}", r[0]) else "US"


def v_youtube(ctx: Ctx) -> tuple[bool, str]:
    key = ctx.env().get("YOUTUBE_API_KEY", "")
    url = "https://www.googleapis.com/youtube/v3/videoCategories?" + urllib.parse.urlencode({"part": "snippet", "regionCode": _region(), "key": key})
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            json.load(r)
        return True, "YouTube Data API OK (1 quota unit)"
    except Exception as e:
        return False, f"YouTube call failed: {e.__class__.__name__}"


def v_claude(ctx: Ctx) -> tuple[bool, str]:
    cb = shutil.which("claude")
    if not cb:
        return False, "claude not found"
    try:
        r = subprocess.run([cb, "-p", "Reply with the word OK only.", "--output-format", "json"], capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False, "claude did not answer in 3 minutes"
    return r.returncode == 0, "Claude Code login OK" if r.returncode == 0 else f"claude exit {r.returncode} (login again: run `claude`)"


VERIFY = {"meta": v_meta, "meta_permissions": v_meta_permissions, "postiz": v_postiz, "postiz_channel": v_postiz_channel, "sheet": v_sheet, "youtube": v_youtube, "claude": v_claude}


# ---------- status ----------

HI = {"n/a": L("setup_tools.8e89a0cb"), "later": L("setup_tools.bedf8f00"), "ok": "taiyaar", "installed": L("setup_tools.18ef1944"), "logged in": L("setup_tools.a7cc8a4b"), "missing": L("setup_tools.b09f1323"),
      "need": L("setup_tools.48b62716"), "failed": "install fail", "login_needed": L("setup_tools.5e4ceec6")}


def write_status(ctx: Ctx, tools: list[dict], status: dict) -> dict:
    now = datetime.now(TZ).isoformat(timespec="minutes")
    rows = [dict(id=t["id"], name=t["name"], kind=t["kind"], priority=t["priority"], **status[t["id"]]) for t in tools]
    must_left = [r["id"] for r in rows if r["priority"] == "must" and not r["ready"] and r["action"] != "later"]
    doc = {"time": now, "account": ctx.account, "python": py(), "ready": sum(r["ready"] for r in rows), "total": len(rows),
           "must_missing": must_left, "tools": rows}
    if ctx.account:
        b = ctx.ig / "board"
        fileio.atomic_write_json(b / "tools_status.json", doc)
        md = [f"# Tools — {ctx.account} — {now} {_tzl()}", "",
              f"{doc['ready']} / {doc['total']} tools taiyaar." + (M("setup_tools.d56be850", p0=', '.join(must_left)) if must_left else " Saare zaroori tools taiyaar."), ""]
        md += [f"- {r['name']}: {HI.get(r['action'], r['action'])}" + (f" — {r['note']}" if r.get("note") and not r["ready"] else "") for r in rows]
        fileio.atomic_write_text(b / "tools_status.md", "\n".join(md) + "\n")
        journal.note(ctx.acc_dir, b / "tools_status.json", b / "tools_status.md")   # CUE may run --check while an AI job runs
    return doc


def run(ctx: Ctx, only: str | None = None) -> dict:
    add_brew_to_path()
    tools = toolbox.load()["tools"]
    if only:
        want = set(only.split(","))
        tools = [t for t in tools if t["priority"] in want or t["id"] in want]
    status = {t["id"]: {"ready": False, "action": "", "note": ""} for t in tools}
    ctx.out(f"Tools: {len(tools)} (team/tools.json). Python: {py()}. System: {os_name()} (deploy: {host.deploy_target()}). "
            f"Platforms: {', '.join(sorted(enabled_platforms(ctx.account)))}")
    active = []
    target = host.deploy_target()
    extras = set((os.environ.get("SMM_EXTRAS") or "all").split(","))
    for t in tools:
        if (t.get("os") and os_name() not in t["os"] and not (target == "cloud" and "cloud" in t.get("deploy", []))) \
                or (t.get("deploy") and target not in t["deploy"]):
            status[t["id"]].update(ready=True, action="n/a")
        elif target == "cloud" and t.get("extra") and not ({t["extra"], "all"} & extras):
            # M1: the hourly cloud session installs only what it runs (install.py --extras); media tools stay on the PC
            status[t["id"]].update(ready=True, action="n/a", note=f"cloud: not installed (pip extra '{t['extra']}' not asked; --extras {t['extra']})")
        elif t.get("platforms") and not set(t["platforms"]) & enabled_platforms(ctx.account):
            status[t["id"]].update(action="later", note=f"later: {', '.join(t['platforms'])} team not built yet")
        else:
            active.append(t)
    install_phase(ctx, active, status)
    if ctx.account:
        login_phase(ctx, active, status)
    doc = write_status(ctx, tools, status)
    for r in doc["tools"]:
        ctx.out(("OK   " if r["ready"] else "TODO ") + f"{r['id']:<18} {r['action']}")
    for r in doc["tools"]:
        if not r["ready"] and r["note"].startswith("NEED"):
            ctx.out(r["note"])
    ctx.out(f"{doc['ready']}/{doc['total']} ready." + (f" Must still missing: {', '.join(doc['must_missing'])}" if doc["must_missing"] else " Every must tool is ready."))
    return doc


def listing() -> str:
    d = toolbox.load()
    lines = [M("setup_tools.17cc07e5")]
    for t in d["tools"]:
        how = M("setup_tools.d311c531") if t["kind"] in LOGIN_KINDS else M("setup_tools.faa6bfbd") if t.get("auto_install", True) else M("setup_tools.65088697")
        if t.get("platforms") and not set(t["platforms"]) & enabled_platforms():
            how += M("setup_tools.99cd80ff", p0=', '.join(t['platforms']))
        if t.get("os"):
            how += M("setup_tools.only_os", p0=', '.join(t['os']))
        if t.get("deploy"):
            how += f"; deploy: {', '.join(t['deploy'])}"
        lines.append(f"- {t['name']} [{t['priority']}, {how}]: {t['purpose']}")
    lines.append(M("setup_tools.644219fb") + ", ".join(j["name"] for j in d.get("jobs", [])))
    try:
        from smm_core import skillfinder
        lk = skillfinder.load_lock()
        names = [x["name"] for g in lk.get("groups", {}).values() for x in g["skills"]]
        lines.append(M("setup_tools.d8172bec", p0=', '.join(names)))
    except (OSError, ValueError, KeyError):
        pass
    return "\n".join(lines)


# ---------- the hourly job (D-15, D-22): smm.host picks launchd, systemd, cron, Task Scheduler or the cloud task ----------

def plist(ctx: Ctx) -> str:
    return host.launchd_plist(ctx.account, py(), ctx.root)


def launchd(ctx: Ctx) -> str:
    return host.install_schedule(ctx.account, ctx.root)


def systemd(ctx: Ctx) -> str:
    return host.install_schedule(ctx.account, ctx.root)


def main(argv: list[str] | None = None) -> int:
    rc, argv = platforms.reexec(list(argv if argv is not None else sys.argv[1:]), "smm_core.setup_tools")   # --platform <id> (D-27)
    if rc is not None:
        return rc
    ap = argparse.ArgumentParser(prog="smm.setup_tools", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--launchd", action="store_true")
    ap.add_argument("--timer", action="store_true", help="launchd on macOS, systemd user timer on Linux")
    ap.add_argument("--probe")
    ap.add_argument("--only", help="priorities or tool ids, comma separated: must | must,should | pillow,ffmpeg")
    a = ap.parse_args(argv)
    if a.list:
        print(listing())
        return 0
    if a.account is not None and not ACCOUNT_RE.match(a.account):
        ap.error("account name: letters, digits, _ and - only (1-40), e.g. mybrand")
    add_brew_to_path()
    ctx = Ctx(a.account, yes=a.yes, check_only=a.check)
    if a.probe:
        f = probe_fn(a.probe)
        if f is None:
            t = toolbox.by_id().get(a.probe)
            return 0 if t and check(ctx, t) else 1
        return 0 if f(ctx) else 1
    if a.launchd or a.timer:
        if not a.account:
            ap.error("--launchd/--timer needs --account")
        print(host.install_schedule(a.account, ctx.root))
        return 0
    if a.verify:
        if not a.account:
            ap.error("--verify needs --account")
        bad = 0
        ready = {t["id"]: check(ctx, t) for t in toolbox.load()["tools"]}
        for t in toolbox.load()["tools"]:
            v = (t.get("login") or {}).get("verify")
            if v in VERIFY and (ready[t["id"]] or (t["id"] == "meta-app-review" and ready.get("meta-graph"))):
                ok, note = VERIFY[v](ctx)
                bad += not ok
                print(("OK   " if ok else "FAIL ") + f"{t['id']}: {note}")
        return 1 if bad else 0
    doc = run(ctx, a.only)
    if a.account:
        w = owner_pin_warning(a.account)
        if w:
            print(w)
    return 1 if doc["must_missing"] else 0


def owner_pin_warning(account: str) -> str:
    """Round 4: the install check warns, strongly, while the owner PIN is not set (without it a process of the owner's
    user, CUE's session included, can fake a yes or re-anchor a ledger)."""
    from smm_core import owner
    out = []
    if not owner.is_on(account):
        out.append(f"WARN OWNER_PIN: no owner PIN yet. Strongly recommended before the first real approval, in your own "
                   f"terminal: python3 -m smm.approve --account {account} owner-pin")
    why = runner_user_problems()
    if why:
        out.append("WARNING SHARED_OS_USER: the runner (ledgers, keys, senders) and CUE/agents run as the SAME OS user "
                   f"(not proven otherwise: {'; '.join(why[:3])}). Until the separate runner user is set up "
                   f"({SEP_USER_REF}), a CUE or agent session running as you can roll back the full state (ledger, tip "
                   "and seal together) and undo a 'no' without detection. Set it up before unattended production use.")
    return "\n".join(out)


SEP_USER_REF = 'DEPLOY_TODO.md section 5a, item "Separate OS user for the runner"'


def runner_user_problems(root: Path | None = None) -> list[str]:
    """Round 7 FR7-L2: what is NOT proven about the separate runner user. Empty only when SMM_RUNNER_USER names an
    existing user other than the current one, that user owns the runner's key folder and every account's ledgers and
    boards, and the current user can write none of them (an environment variable alone proves nothing)."""
    import getpass
    want = os.environ.get("SMM_RUNNER_USER", "").strip()
    try:
        me = getpass.getuser()
    except Exception:
        me = ""
    if not want:
        return ["SMM_RUNNER_USER is not set"]
    if want == me:
        return [f"SMM_RUNNER_USER is the current user ({me})"]
    try:
        import pwd
    except ImportError:
        return ["this check cannot read file owners on this OS (Windows): check the task's account by hand"]
    try:
        pw = pwd.getpwnam(want)
    except KeyError:
        return [f"no OS user named {want}"]
    out = []
    home = Path(pw.pw_dir)
    paths = [home / ".config" / "smm" / "ledger"]
    acc = Path(root or root_dir()) / "accounts"
    if acc.is_dir():
        for a in sorted(x for x in acc.iterdir() if x.is_dir()):
            for b in sorted(x for x in a.iterdir() if x.is_dir() and (x / "board").is_dir()):
                paths.append(b / "board")
                paths += sorted((b / "board").glob("*.csv"))
    for q in paths:
        try:
            st = q.stat()
        except OSError:
            out.append(f"{q} is missing")
            continue
        if st.st_uid != pw.pw_uid:
            out.append(f"{q} is not owned by {want}")
        elif os.access(q, os.W_OK) or (q.is_file() and os.access(q.parent, os.W_OK)):
            out.append(f"{q} is writable by the current user ({me})")
        if len(out) >= 5:
            break
    return out


def same_os_user(root: Path | None = None) -> bool:
    """True until the separate runner user is PROVEN (runner_user_problems is empty), not merely named."""
    return bool(runner_user_problems(root))


if __name__ == "__main__":
    sys.exit(main())
