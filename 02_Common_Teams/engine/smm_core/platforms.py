"""The platform interface (D-27): a platform team is a numbered folder at the repo root with a `platform.json`.

    {
      "id": "instagram",                 platform id (also the accounts/<a>/<data_dir>/ folder name by default)
      "name": "Instagram", "prefix": "IG",
      "built": true,                     false = a placeholder folder (README only): CUE skips it
      "data_dir": "instagram",           accounts/<a>/<data_dir>/
      "python_path": "src",              added to sys.path so the team's own package (hooks) imports
      "team": {"jobs": "team/jobs.json", "roster": "team/roster.json", "tools": "team/tools.json"},
      "agents": "agents", "skills": "skills", "tools_dir": "tools",
      "postiz": {"provider": "instagram", "pull_media": true},
      "hooks": {"community": "smm.community", "api": "smm.graph", "media_spec": "smm.media_spec"}
    }

A new platform = copy 02_Common_Teams/platform_template/ to 0N_<Name>/ and fill it in; nothing in the engine changes.
The engine reaches platform-specific code only through hooks: `hook("community")` (or "api", "media_spec", "jobs") returns a lazy proxy that loads
the ACTIVE platform's module (null_hooks when the platform has none). The active platform is SMM_PLATFORM
(default instagram); CUE runs each platform's tick in its own process with SMM_PLATFORM set.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]          # 02_Common_Teams/engine
COMMON = ENGINE.parent                                # 02_Common_Teams
REPO = COMMON.parent                                  # repo root
DEFAULT = "instagram"
REQUIRED = ("id", "name", "prefix", "built", "data_dir", "team", "agents", "postiz")


@dataclass(frozen=True)
class Platform:
    id: str
    name: str
    prefix: str
    folder: Path
    built: bool
    data_dir: str
    postiz_provider: str
    raw: dict = field(default_factory=dict, compare=False, hash=False)

    def path(self, key: str) -> Path:
        """team/jobs.json, roster, tools, agents, skills, tools_dir as absolute paths."""
        team = self.raw.get("team", {})
        rel = team.get(key) or self.raw.get(key) or {"tools_dir": "tools", "skills": "skills", "agents": "agents"}.get(key, key)
        return self.folder / rel

    @property
    def hooks(self) -> dict:
        return dict(self.raw.get("hooks") or {})


def validate(raw: dict) -> list[str]:
    """Problems with one platform.json (empty = fine)."""
    out = [f"missing key: {k}" for k in REQUIRED if k not in raw]
    if "team" in raw and not all(k in raw["team"] for k in ("jobs", "roster", "tools")):
        out.append("team needs jobs, roster and tools")
    if raw.get("id") and not str(raw["id"]).isidentifier():
        out.append("id: letters, digits and _ only")
    return out


def load(folder: Path) -> Platform:
    raw = json.loads((folder / "platform.json").read_text(encoding="utf-8"))
    bad = validate(raw)
    if bad:
        raise ValueError(f"{folder.name}/platform.json: " + "; ".join(bad))
    return Platform(id=raw["id"], name=raw["name"], prefix=raw["prefix"], folder=folder.resolve(), built=bool(raw["built"]),
                    data_dir=raw["data_dir"], postiz_provider=(raw.get("postiz") or {}).get("provider", raw["id"]), raw=raw)


_CACHE: dict = {}
_BROKEN: dict = {}


def discover(repo: Path | None = None) -> dict[str, Platform]:
    """Every numbered platform folder with a platform.json, by id (sorted by folder number)."""
    repo = Path(repo or os.environ.get("SMM_CODE_ROOT") or REPO)
    key = str(repo)
    if key not in _CACHE:
        found, bad = {}, {}
        for d in sorted(repo.glob("[0-9][0-9]_*")):
            if (d / "platform.json").is_file():
                try:
                    p = load(d)
                    miss = [k for k in ("jobs", "tools") if p.built and not p.path(k).is_file()]
                    if miss:
                        raise ValueError(f"built: true but {', '.join(p.raw['team'][k] for k in miss)} missing")
                except (ValueError, OSError, KeyError, TypeError) as e:
                    bad[d.name] = str(e)[:200]          # a half-built team (e.g. YouTube in progress) never stops the others
                    continue
                found[p.id] = p
        _CACHE[key] = found
        _BROKEN[key] = bad
    return dict(_CACHE[key])


def broken(repo: Path | None = None) -> dict[str, str]:
    """Folders whose platform.json could not be loaded: {folder: why} (CUE reports them; E2E 28 Dec 2026)."""
    repo = Path(repo or os.environ.get("SMM_CODE_ROOT") or REPO)
    discover(repo)
    return dict(_BROKEN.get(str(repo), {}))


def built(repo: Path | None = None) -> list[Platform]:
    return [p for p in discover(repo).values() if p.built]


def no_fetch_host(url: str, repo: Path | None = None) -> bool:
    """True when a URL's host is one of the built teams' logged-in sites (platform.json "no_fetch_domains", D-30): no
    Python fetch of an owner-configured URL (a news feed) may go there either, only the official APIs."""
    import urllib.parse
    host = (urllib.parse.urlparse(str(url)).hostname or "").lower().rstrip(".")
    if not host:
        return False
    for p in built(repo):
        for d in p.raw.get("no_fetch_domains") or []:
            d = str(d).lower()
            if host == d.lstrip("*.") or (d.startswith("*.") and host.endswith(d[1:])):
                return True
    return False


def no_fetch(repo: Path | None = None) -> list[str]:
    """WebFetch denies for every built team's logged-in sites (platform.json "no_fetch_domains"): no agent of any team
    fetches them (D-30; VERIFY_FB M5). Data from those sites comes only from the Python API tools."""
    out: list[str] = []
    for p in built(repo):
        for d in p.raw.get("no_fetch_domains") or []:
            if isinstance(d, str) and d and f"WebFetch(domain:{d})" not in out:
                out.append(f"WebFetch(domain:{d})")
    return out


def get(pid: str | None = None) -> Platform:
    pid = (pid or active_id()).lower()
    found = discover()
    if pid not in found:
        raise SystemExit(f"unknown platform {pid!r}: known {', '.join(found) or 'none'} (a folder with platform.json)")
    return found[pid]


def active_id() -> str:
    return (os.environ.get("SMM_PLATFORM") or DEFAULT).strip().lower()


def active() -> Platform:
    return get(active_id())


def _import(p: Platform, dotted: str):
    pp = str(p.folder / p.raw.get("python_path", "src"))
    if pp not in sys.path:
        sys.path.insert(0, pp)
    return importlib.import_module(dotted)


class _Hook:
    """A lazy stand-in for a platform module: attribute access loads the active platform's hook module."""

    def __init__(self, name: str):
        self._name = name

    def _module(self):
        p = active()
        dotted = p.hooks.get(self._name)
        if dotted:
            return _import(p, dotted)
        from smm_core import null_hooks
        return getattr(null_hooks, self._name)

    def __getattr__(self, attr):
        return getattr(self._module(), attr)

    def __repr__(self):
        return f"<platform hook {self._name!r} of {active_id()}>"


def hook(name: str) -> _Hook:
    return _Hook(name)


def reexec(argv: list[str], module: str):
    """`--platform <id>` on a command line: the platform team is chosen at import time (SMM_PLATFORM), so a different
    one re-runs the module in a new process. Returns (exit code or None, argv without the option)."""
    if "--platform" not in argv:
        return None, argv
    i = argv.index("--platform")
    want = argv[i + 1].lower() if i + 1 < len(argv) else ""
    rest = argv[:i] + argv[i + 2:]
    if not want or want == active_id():
        return None, rest
    get(want)
    import subprocess
    env = dict(os.environ, SMM_PLATFORM=want)
    return subprocess.run([sys.executable, "-m", module, *rest], env=env, cwd=str(ENGINE)).returncode, rest
