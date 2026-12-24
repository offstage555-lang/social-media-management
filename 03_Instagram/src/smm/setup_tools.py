"""Install, check and log in every tool the team uses, from team/tools.json (one list, one order).
Run from 03_Instagram/ (works in a fresh clone too, before any pip install: the smm/ folder there points to src/smm).

    python3 -m smm.setup_tools --account A            check all; install every free missing tool; then one login at a time
    python3 -m smm.setup_tools --account A --check    check only: change nothing, ask nothing
    python3 -m smm.setup_tools --account A --yes      no questions: install what is free and automatic; logins become NEED lines
    python3 -m smm.setup_tools --account A --verify   live calls for the logins already done (Meta, Postiz, sheet, YouTube, Claude)
    python3 -m smm.setup_tools --list                 the tool list, one line each (CUE shows it when it introduces itself)
    python3 -m smm.setup_tools --account A --launchd  write (and load) the hourly launchd job for this account (D-15)
    python3 -m smm.setup_tools --account A --timer    the hourly job for this OS: launchd on macOS, a systemd user timer on Linux
    python3 -m smm.setup_tools --probe <tool id> [--account A]   exit 0 when that tool is ready (used by tools.json checks)

What happens, in order:
  1. Install phase (kinds system, python, claude-skill): check -> install if missing and free -> check again.
     Homebrew itself is installed only with the owner's typed yes (official script; it asks for the Mac password itself);
     --yes never installs it and prints a NEED line instead. Docker Desktop is the same (typed yes). The Postiz stack
     (smm.postiz_stack up) installs and starts by itself once Docker runs (D-20).
     On Linux, a command with sudo (apt-get) or a shell pipe is never run by setup: it is shown as a NEED line.
     Tools with "os" for another system are skipped (n/a); tools with "platforms" for a team that is not enabled
     (SMM_PLATFORMS, default "instagram") are listed as "later".
  2. Login phase (kinds login, api): for each one not ready, the owner gets the exact steps, the link opens in the browser,
     secrets are typed in the hidden prompt of 01_Main_Manager/setup/set_secret.py (never shown, never in chat), and a
     live call verifies it where possible.
  3. Writes accounts/A/instagram/board/tools_status.json and tools_status.md (short Hinglish summary). No secret is ever
     written there or printed. Safe to run again any time (idempotent).

Exit code: 0 when every "must" tool is ready, 1 otherwise (the NEED lines say what is left). Standard library only.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from smm import toolbox

TEAM = toolbox.TEAM
IST = ZoneInfo("Asia/Kolkata")
INSTALL_KINDS = ("system", "python", "claude-skill")
INSTALL_KINDS_NOTE = "kinds whose tools setup installs itself"
LOGIN_KINDS = ("login", "api")
PROBE_PREFIX = "{python} -m smm.setup_tools --probe "
ACCOUNT_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
OWNER_CMD = "cd 03_Instagram && python3 -m smm.setup_tools --account {a}   (or from the repo root: ./install.sh {a})"


def os_name() -> str:
    return os.environ.get("SMM_OS") or ("macos" if platform.system() == "Darwin" else "linux")


def enabled_platforms() -> set[str]:
    return {x.strip() for x in os.environ.get("SMM_PLATFORMS", "instagram").split(",") if x.strip()}


def root_dir() -> Path:
    return Path(os.environ.get("SMM_ROOT") or TEAM.parent)


def py() -> str:
    """The python that gets the pip installs: SMM_SETUP_PYTHON, else the repo's .venv (install.sh makes it), else this one."""
    if os.environ.get("SMM_SETUP_PYTHON"):
        return os.environ["SMM_SETUP_PYTHON"]
    venv = TEAM.parent / ".venv" / "bin" / "python"
    return str(venv) if venv.exists() else sys.executable


def brew_dirs() -> list[str]:
    return (os.environ.get("SMM_BREW_DIRS") or "/opt/homebrew/bin:/usr/local/bin").split(":")


def add_brew_to_path() -> str | None:
    """Homebrew lives in /opt/homebrew/bin on Apple Silicon (not on macOS's default PATH) or /usr/local/bin on Intel.
    Put the one that exists on PATH for the rest of this run (what `brew shellenv` does). Returns its folder."""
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
        return self.acc_dir / "instagram"

    def fmt(self, s: str) -> str:
        return (s.replace("{python}", shlex.quote(py())).replace("{team}", shlex.quote(str(TEAM)))
                 .replace("{root}", shlex.quote(str(self.root))).replace("{account}", shlex.quote(self.account or "")))

    def env(self) -> dict:
        p = self.acc_dir / ".env"
        out = {}
        if p.exists():
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.split("=", 1)
                    out[k.strip()] = v.strip().strip('"').strip("'")
        return out

    def cfg(self) -> dict:
        p = self.ig / "config.json"
        try:
            return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        except json.JSONDecodeError:
            return {}

    def save_cfg(self, upd: dict) -> None:
        c = self.cfg()
        c.update(upd)
        self.ig.mkdir(parents=True, exist_ok=True)
        tmp = self.ig / "config.json.tmp"
        tmp.write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.ig / "config.json")


# ---------- probes: offline "is it ready" checks (no network, no secrets printed) ----------

def _has(ctx: Ctx, *keys: str) -> bool:
    e = ctx.env()
    return all(e.get(k) for k in keys)


def _claude_login(ctx: Ctx) -> bool:
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or (Path.home() / ".config/aiteam-hive/claude.env").exists():
        return True
    if (Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / ".credentials.json").exists():
        return True
    if shutil.which("security") and platform.system() == "Darwin":
        r = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials"], capture_output=True)
        return r.returncode == 0
    return False


def _whisper_model(ctx: Ctx) -> bool:
    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    return any(hub.glob("models--Systran--faster-whisper-small*")) or any(hub.glob("models--*whisper*small*"))


def _chromium(ctx: Ctx) -> bool:
    base = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or (Path.home() / ("Library/Caches/ms-playwright" if platform.system() == "Darwin" else ".cache/ms-playwright")))
    return any(base.glob("chromium*"))


def _google_drive(ctx: Ctx) -> bool:
    if os.environ.get("SMM_DRIVE_ROOT"):
        return Path(os.environ["SMM_DRIVE_ROOT"]).is_dir()
    return Path("/Applications/Google Drive.app").exists() or bool(glob.glob(str(Path.home() / "Library/CloudStorage/GoogleDrive-*")))


def _drive_folders(ctx: Ctx) -> bool:
    c = ctx.cfg()
    return all(c.get(k) and Path(c[k]).is_dir() for k in ("video_inbox", "edited_inbox"))


def _stack_env() -> dict:
    from smm import postiz_stack
    return postiz_stack.read_env(postiz_stack.base_dir() / "stack.env")


def _postiz_stack(ctx: Ctx) -> bool:
    from smm import postiz_stack
    return (postiz_stack.compose_dir() / "docker-compose.override.yml").exists() and postiz_stack.health(0)


def _postiz_public_url(ctx: Ctx) -> bool:
    e = _stack_env()
    return e.get("POSTIZ_PUBLIC_URL", "").startswith("https://") or e.get("STORAGE_PROVIDER") == "cloudflare"


def _stack_has(*keys: str):
    return lambda ctx: all(_stack_env().get(k) for k in keys)


def _postiz_channel(ctx: Ctx, platform_: str = "instagram") -> bool:
    from smm import publisher
    c = (publisher.postiz_cfg(ctx.ig).get("channels") or {}).get(platform_)
    return bool(c.get("id") if isinstance(c, dict) else c)


def _app_review(ctx: Ctx) -> bool:
    p = ctx.ig / "board" / "meta_permissions.json"
    try:
        granted = set(json.loads(p.read_text(encoding="utf-8")).get("granted", []))
    except (OSError, json.JSONDecodeError):
        return False
    return {"instagram_manage_messages", "instagram_manage_comments"} <= granted   # hashtag access: data/hashtag_budget.json "access"


def _agents(ctx: Ctx) -> bool:
    from smm.install import target_for
    man = target_for(TEAM) / ".claude" / ".smm_install.json"
    if not man.exists():
        return False
    have = set(json.loads(man.read_text(encoding="utf-8")).get("agents", []))
    return have == {f.name for f in (TEAM / "agents").glob("*.md")} and all(
        (target_for(TEAM) / ".claude" / "agents" / f.name).read_bytes() == f.read_bytes() for f in (TEAM / "agents").glob("*.md"))


PROBES = {
    "claude-login": _claude_login,
    "smm-agents": _agents,
    "whisper-model": _whisper_model,
    "chromium": _chromium,
    "google-drive": _google_drive,
    "drive-folders": _drive_folders,
    "meta-graph": lambda c: _has(c, "IG_USER_ID", "IG_ACCESS_TOKEN"),
    "meta-app-review": _app_review,
    "postiz-stack": _postiz_stack,
    "postiz-public-url": _postiz_public_url,
    "postiz-api": lambda c: _has(c, "POSTIZ_API_URL", "POSTIZ_API_KEY"),
    "postiz-meta-app": lambda c: _stack_has("FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET")(c) or _stack_has("INSTAGRAM_APP_ID", "INSTAGRAM_APP_SECRET")(c),
    "postiz-channel-instagram": _postiz_channel,
    "postiz-youtube-app": _stack_has("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET"),
    "postiz-facebook-app": _stack_has("FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET"),
    "postiz-linkedin-app": _stack_has("LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET"),
    "input-sheet": lambda c: _has(c, "INPUT_SHEET_URL", "INPUT_SHEET_TOKEN"),
    "youtube-api": lambda c: _has(c, "YOUTUBE_API_KEY"),
    "news-feeds": lambda c: bool(c.cfg().get("news_feeds")),
}


def check(ctx: Ctx, tool: dict) -> bool:
    for cmd in tool["check"]:
        if cmd.startswith(PROBE_PREFIX):
            pid = cmd[len(PROBE_PREFIX):].split()[0]
            try:
                if not PROBES[pid](ctx):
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


def install(ctx: Ctx, tool: dict) -> tuple[bool, str]:
    inst = tool.get("install") or {}
    cmd = inst.get(os_name(), "") if os_name() != "macos" else inst.get("macos", "")
    if not cmd:
        return False, "nothing to install"
    if os_name() != "macos" and (cmd.startswith("sudo ") or "|" in cmd):
        return False, f"owner command (needs sudo or runs a script): {cmd}"
    cwd = ctx.fmt(tool["cwd"]).strip("'") if tool.get("cwd") else str(TEAM)
    if inst.get("shell"):
        args, shell = cmd, True
    else:
        args, shell = shlex.split(ctx.fmt(cmd)), False
    ctx.out(f"  installing {tool['name']}: {cmd if shell else ' '.join(args)}")
    try:
        r = subprocess.run(args, shell=shell, cwd=cwd, timeout=3600,
                           capture_output=not (shell and ctx.interactive), text=True)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"install failed: {e.__class__.__name__}"
    if r.returncode != 0:
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-1:] if r.stdout is not None else []
        return False, f"install exited {r.returncode}" + (f": {tail[0][:160]}" if tail else "")
    return True, "installed"


def _cmd_for_os(t: dict) -> str:
    inst = t.get("install") or {}
    return inst.get(os_name()) or inst.get("macos", "")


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
        if subprocess.run(["docker", "info"], capture_output=True).returncode == 0:
            return True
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
                row.update(action="need", note=("NEED DOCKER_RUNNING: Docker Desktop kholo (Applications > Docker), terms accept karo, "
                                                 "'Engine running' ka wait karo, phir dobara chalao" if os_name() == "macos" else
                                                 "NEED DOCKER_RUNNING: sudo systemctl enable --now docker; sudo usermod -aG docker $USER (phir dobara login)"))
            continue
        if not t.get("auto_install", True) or (os_name() != "macos" and t["id"] == "docker"):                # Homebrew: only with the owner's typed yes
            if ctx.interactive and ctx.ask(f"{t['name']} install nahi hai. Official script se install karein? Mac password woh khud poochega. (y/N) ").strip().lower() in ("y", "yes", "haan", "ha"):
                ok, note = install(ctx, t)
            else:
                row.update(action="need", note=f"NEED {_nid(t)}: install once in your terminal: {_cmd_for_os(t)}")
                continue
        else:
            ok, note = install(ctx, t)
        if t["id"] == "homebrew":
            add_brew_to_path()
        ready = ok and check(ctx, t)
        why = "installed, but its check still fails" if ok else ("run it once in your terminal" if note.startswith("owner command") else note)
        row.update(ready=ready, action="installed" if ready else ("need" if note.startswith("owner command") else "failed"),
                   note="" if ready else f"NEED {_nid(t)}: {why}; try by hand: {ctx.fmt(_cmd_for_os(t))}")


# ---------- logins ----------

def _open(ctx: Ctx, url: str) -> None:
    if not url or os.environ.get("SMM_NO_BROWSER"):
        return
    try:
        if shutil.which("open"):
            subprocess.run(["open", url], capture_output=True, timeout=20)
        else:
            import webbrowser
            webbrowser.open(url)
    except Exception:
        pass


def find_drive_inputs(ctx: Ctx) -> dict:
    """Look for INPUT/01_VIDEO, 02_EDITED, 03_PHOTO under the Drive for Desktop folder (no network)."""
    bases = [os.environ["SMM_DRIVE_ROOT"]] if os.environ.get("SMM_DRIVE_ROOT") else glob.glob(str(Path.home() / "Library/CloudStorage/GoogleDrive-*"))
    for b in bases:
        for depth in ("INPUT", "*/INPUT", "*/*/INPUT", "*/*/*/INPUT"):
            for d in sorted(glob.glob(str(Path(b) / depth))):
                d = Path(d)
                found = {k: str(d / n) for k, n in (("video_inbox", "01_VIDEO"), ("edited_inbox", "02_EDITED"), ("photo_inbox", "03_PHOTO")) if (d / n).is_dir()}
                if (d / "02_EDITED" / "instagram").is_dir():          # D-21: per-platform subfolders of the owner's clips
                    found["edited_inbox"] = str(d / "02_EDITED" / "instagram")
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
    return subprocess.run([py(), "-m", "smm.postiz_stack", *args], cwd=str(TEAM)).returncode


def login_one(ctx: Ctx, t: dict) -> None:
    lg = t.get("login") or {}
    ctx.out(f"\n== {t['name']} ({t['priority']}) — {t['purpose']}")
    for i, s in enumerate(lg.get("steps", []), 1):
        ctx.out(f"  {i}. {s}")
    if lg.get("link"):
        ctx.out(f"  Link: {lg['link']}")
        _open(ctx, lg["link"])
    if lg.get("command") and t["id"] == "claude-login":
        ctx.out("  Ek naye terminal tab mein `claude` chalao aur login karo; phir yahan Enter dabao.")
        ctx.ask("  Login ho gaya? (Enter) ")
    if t["id"] == "google-drive":
        ctx.ask("  Drive app mein sign in ho gaya? (Enter) ")
    if t["id"] == "drive-folders":
        found = find_drive_inputs(ctx)
        if found:
            ctx.out("  Mile: " + "; ".join(f"{k} = {v}" for k, v in found.items()))
            if ctx.ask("  Yahi sahi hain? (Y/n) ").strip().lower() in ("", "y", "yes", "haan", "ha"):
                ctx.save_cfg(found)
        for k in ("video_inbox", "edited_inbox", "photo_inbox"):
            if not ctx.cfg().get(k):
                v = ctx.ask(f"  {k} folder ka path (Enter = baad mein): ").strip()
                if v and Path(os.path.expanduser(v)).is_dir():
                    ctx.save_cfg({k: os.path.expanduser(v)})
    if t["id"] == "news-feeds":
        v = ctx.ask("  RSS links (comma se alag; Enter = baad mein): ").strip()
        feeds = [u.strip() for u in v.split(",") if u.strip().startswith(("https://", "http://"))]
        if feeds:
            ctx.save_cfg({"news_feeds": feeds})
    if t["id"] == "postiz-public-url":
        v = ctx.ask("  Postiz ka public https address (jaise https://postiz.offstage.in; Enter = baad mein): ").strip()
        if v.startswith("https://"):
            stack_cmd(ctx, "set-url", v)
            stack_cmd(ctx, "up")
    keys = lg.get("stack_keys", [])
    if keys and not all(_stack_env().get(k) for k in keys):
        ctx.out("  Callback URLs (developer app mein yahi daalo):")
        stack_cmd(ctx, "callbacks")
        for k in keys:
            if not _stack_env().get(k):
                ctx.out(f"  {k}: " + ("hidden prompt (Postiz stack.env mein jaata hai, repo mein nahi; Enter = skip)" if hidden(k) else "shown (Enter = skip)"))
                stack_cmd(ctx, "set-provider", k)
        if all(_stack_env().get(k) for k in keys):
            stack_cmd(ctx, "up")
    if t["id"] == "postiz-channel-instagram" and ctx.env().get("POSTIZ_API_KEY"):
        ok, note = VERIFY["postiz"](ctx)
        ctx.out("  " + note)
        v = ctx.ask("  Instagram channel ka id upar ki list se (shown; Enter = baad mein): ").strip()
        if v:
            r = subprocess.run([py(), str(TEAM / "tools" / "postiz_publish.py"), "--account", ctx.account, "channels", "--save", f"instagram={v}"],
                               cwd=str(ctx.root), capture_output=True, text=True, timeout=120, env=dict(os.environ, SMM_ROOT=str(ctx.root)))
            ctx.out("  " + ((r.stdout.strip().splitlines() or [""])[-1] or r.stderr.strip()[-150:]))
    for key in lg.get("secrets", []):
        if not ctx.env().get(key):
            ctx.out(f"  {key}: " + ("hidden prompt (screen par nahi dikhega; Enter = skip)" if hidden(key)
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
        hint = OWNER_CMD.format(a=ctx.account or "<a>")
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
                         f"owner step: {lg.get('link') or t['name']} ({hint})"))


# ---------- live verification (only for logins; never prints a secret) ----------

def _graph(ctx: Ctx, path: str, params: dict) -> dict:
    sys.path.insert(0, str(TEAM / "tools"))
    import ig_collect
    e = ctx.env()
    e.setdefault("IG_GRAPH_HOST", "graph.facebook.com")
    e.setdefault("IG_API_VERSION", "v26.0")
    return ig_collect.get(e, path, params)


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
    (ctx.ig / "board").mkdir(parents=True, exist_ok=True)
    (ctx.ig / "board" / "meta_permissions.json").write_text(json.dumps({"granted": granted, "checked": datetime.now(IST).isoformat(timespec="minutes")}, indent=1))
    return True, "granted: " + ", ".join(granted)


def _postiz_channels(ctx: Ctx) -> tuple[int, str]:
    r = subprocess.run([py(), str(TEAM / "tools" / "postiz_publish.py"), "--account", ctx.account, "channels"], cwd=str(ctx.root),
                       capture_output=True, text=True, timeout=60, env=dict(os.environ, SMM_ROOT=str(ctx.root)))
    return r.returncode, (r.stdout + r.stderr).strip()


def v_postiz(ctx: Ctx) -> tuple[bool, str]:
    rc, out = _postiz_channels(ctx)
    return rc == 0, ("Postiz channels (live API call):\n" + out[:800]) if rc == 0 else f"Postiz call failed: {out[-150:]}"


def v_postiz_channel(ctx: Ctx) -> tuple[bool, str]:
    from smm import publisher
    c = (publisher.postiz_cfg(ctx.ig).get("channels") or {}).get("instagram")
    cid = str(c.get("id") if isinstance(c, dict) else c or "")
    rc, out = _postiz_channels(ctx)
    if rc != 0:
        return False, f"Postiz call failed: {out[-150:]}"
    line = next((l for l in out.splitlines() if l.split("  ")[0] == cid), "")
    if not line:
        return False, f"channel {cid} is not in Postiz any more: connect Instagram again and save its id"
    if "DISABLED" in line:
        return False, "Instagram channel is disabled in Postiz: reconnect it (Meta login)"
    return True, "Instagram channel live in Postiz: " + line[:120]


def v_sheet(ctx: Ctx) -> tuple[bool, str]:
    r = subprocess.run([py(), str(ctx.root / "01_Main_Manager" / "scripts" / "input_master.py"), "--account", ctx.account, "pull"],
                       cwd=str(ctx.root), capture_output=True, text=True, timeout=120)
    return r.returncode == 0, "sheet pull OK" if r.returncode == 0 else f"sheet pull failed: {(r.stdout + r.stderr).strip()[-150:]}"


def v_youtube(ctx: Ctx) -> tuple[bool, str]:
    key = ctx.env().get("YOUTUBE_API_KEY", "")
    url = "https://www.googleapis.com/youtube/v3/videoCategories?" + urllib.parse.urlencode({"part": "snippet", "regionCode": "IN", "key": key})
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

HI = {"n/a": "is system par zaroorat nahi", "later": "us platform ki team bante waqt", "ok": "taiyaar", "installed": "abhi install hua", "logged in": "login ho gaya", "missing": "nahi hai",
      "need": "aapka ek kadam chahiye", "failed": "install fail", "login_needed": "aapka login chahiye"}


def write_status(ctx: Ctx, tools: list[dict], status: dict) -> dict:
    now = datetime.now(IST).isoformat(timespec="minutes")
    rows = [dict(id=t["id"], name=t["name"], kind=t["kind"], priority=t["priority"], **status[t["id"]]) for t in tools]
    must_left = [r["id"] for r in rows if r["priority"] == "must" and not r["ready"] and r["action"] != "later"]
    doc = {"time": now, "account": ctx.account, "python": py(), "ready": sum(r["ready"] for r in rows), "total": len(rows),
           "must_missing": must_left, "tools": rows}
    if ctx.account:
        b = ctx.ig / "board"
        b.mkdir(parents=True, exist_ok=True)
        (b / "tools_status.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
        md = [f"# Tools — {ctx.account} — {now} IST", "",
              f"{doc['ready']} / {doc['total']} tools taiyaar." + (f" Zaroori baaki: {', '.join(must_left)}." if must_left else " Saare zaroori tools taiyaar."), ""]
        md += [f"- {r['name']}: {HI.get(r['action'], r['action'])}" + (f" — {r['note']}" if r.get("note") and not r["ready"] else "") for r in rows]
        (b / "tools_status.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return doc


def run(ctx: Ctx, only: str | None = None) -> dict:
    add_brew_to_path()
    tools = toolbox.load()["tools"]
    if only:
        want = set(only.split(","))
        tools = [t for t in tools if t["priority"] in want or t["id"] in want]
    status = {t["id"]: {"ready": False, "action": "", "note": ""} for t in tools}
    ctx.out(f"Tools: {len(tools)} (team/tools.json). Python: {py()}. System: {os_name()}. Platforms: {', '.join(sorted(enabled_platforms()))}")
    active = []
    for t in tools:
        if t.get("os") and os_name() not in t["os"]:
            status[t["id"]].update(ready=True, action="n/a")
        elif t.get("platforms") and not set(t["platforms"]) & enabled_platforms():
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
    lines = ["Ye tools hum use karte hain (team/tools.json):"]
    for t in d["tools"]:
        how = "login aap karoge" if t["kind"] in LOGIN_KINDS else "khud install hoga" if t.get("auto_install", True) else "aapki haan se install"
        if t.get("platforms") and not set(t["platforms"]) & enabled_platforms():
            how += f"; {', '.join(t['platforms'])} team ke saath, baad mein"
        if t.get("os"):
            how += f"; sirf {', '.join(t['os'])}"
        lines.append(f"- {t['name']} [{t['priority']}, {how}]: {t['purpose']}")
    lines.append("Python jobs (repo mein, 0 tokens): " + ", ".join(j["name"] for j in d.get("jobs", [])))
    return "\n".join(lines)


# ---------- launchd (D-15) ----------

def plist(ctx: Ctx) -> str:
    logs = ctx.ig / "logs"
    path = ":".join([str(Path(py()).parent), str(Path.home() / ".local/bin"), "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.offstage.smm.{ctx.account}</string>
  <key>WorkingDirectory</key><string>{TEAM}</string>
  <key>ProgramArguments</key><array>
    <string>{py()}</string><string>-m</string><string>smm.runner</string>
    <string>tick</string><string>--account</string><string>{ctx.account}</string>
  </array>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>{path}</string></dict>
  <key>StartCalendarInterval</key><dict><key>Minute</key><integer>2</integer></dict>
  <key>StandardOutPath</key><string>{logs}/tick.log</string>
  <key>StandardErrorPath</key><string>{logs}/tick.err</string>
</dict></plist>
"""


def launchd(ctx: Ctx) -> str:
    d = Path(os.environ.get("SMM_LAUNCHD_DIR") or Path.home() / "Library" / "LaunchAgents")
    d.mkdir(parents=True, exist_ok=True)
    (ctx.ig / "logs").mkdir(parents=True, exist_ok=True)
    f = d / f"com.offstage.smm.{ctx.account}.plist"
    f.write_text(plist(ctx), encoding="utf-8")
    if platform.system() == "Darwin" and not os.environ.get("SMM_LAUNCHD_DIR") and shutil.which("launchctl"):
        subprocess.run(["launchctl", "unload", str(f)], capture_output=True)
        r = subprocess.run(["launchctl", "load", "-w", str(f)], capture_output=True, text=True)
        return f"{f} loaded" if r.returncode == 0 else f"{f} written; launchctl load failed: {r.stderr.strip()[:120]}"
    return f"{f} written (not loaded: not macOS or test folder)"


def systemd(ctx: Ctx) -> str:
    """Linux server: an hourly systemd user timer (minute 2), the same tick as the launchd job."""
    d = Path(os.environ.get("SMM_SYSTEMD_DIR") or Path.home() / ".config" / "systemd" / "user")
    d.mkdir(parents=True, exist_ok=True)
    (ctx.ig / "logs").mkdir(parents=True, exist_ok=True)
    name = f"offstage-smm-{ctx.account}"
    (d / f"{name}.service").write_text(f"""[Unit]
Description=OFFSTAGE social media tick ({ctx.account})

[Service]
Type=oneshot
WorkingDirectory={TEAM}
Environment=PATH={Path(py()).parent}:{Path.home() / '.local/bin'}:/usr/local/bin:/usr/bin:/bin
ExecStart={py()} -m smm.runner tick --account {ctx.account}
StandardOutput=append:{ctx.ig / 'logs' / 'tick.log'}
StandardError=append:{ctx.ig / 'logs' / 'tick.err'}
""", encoding="utf-8")
    (d / f"{name}.timer").write_text(f"""[Unit]
Description=Hourly OFFSTAGE social media tick ({ctx.account})

[Timer]
OnCalendar=*-*-* *:02:00
Persistent=true

[Install]
WantedBy=timers.target
""", encoding="utf-8")
    if not os.environ.get("SMM_SYSTEMD_DIR") and shutil.which("systemctl"):
        subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)
        r = subprocess.run(["systemctl", "--user", "enable", "--now", f"{name}.timer"], capture_output=True, text=True)
        return (f"{d}/{name}.timer enabled (keep it running after logout: sudo loginctl enable-linger $USER)" if r.returncode == 0
                else f"{d}/{name}.timer written; enable failed: {r.stderr.strip()[:120]}")
    return f"{d}/{name}.timer written (not enabled: test folder or no systemctl)"


def main(argv: list[str] | None = None) -> int:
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
        ap.error("account name: letters, digits, _ and - only (1-40), e.g. offstage")
    add_brew_to_path()
    ctx = Ctx(a.account, yes=a.yes, check_only=a.check)
    if a.probe:
        f = PROBES.get(a.probe)
        if f is None:
            t = toolbox.by_id().get(a.probe)
            return 0 if t and check(ctx, t) else 1
        return 0 if f(ctx) else 1
    if a.launchd or a.timer:
        if not a.account:
            ap.error("--launchd/--timer needs --account")
        print(systemd(ctx) if a.timer and os_name() != "macos" else launchd(ctx))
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
    return 1 if doc["must_missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
