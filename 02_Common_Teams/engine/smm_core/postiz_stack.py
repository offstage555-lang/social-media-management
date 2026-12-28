"""Install, start and check the self-hosted Postiz stack (decision D-20), one per machine, outside this git repo.

    python3 -m smm.postiz_stack up            clone the official compose repo (first time), write its settings, docker compose up -d, wait healthy
    python3 -m smm.postiz_stack status        docker compose ps + health
    python3 -m smm.postiz_stack health        exit 0 when Postiz answers on its local URL
    python3 -m smm.postiz_stack set-url URL   public HTTPS address (reverse proxy / tunnel), e.g. https://postiz.example.com; then up
    python3 -m smm.postiz_stack set-provider  hidden prompts for the platform developer app keys (FACEBOOK_APP_ID ...); then up
    python3 -m smm.postiz_stack update        git pull the compose repo, docker compose pull, up -d
    python3 -m smm.postiz_stack backup        Postgres dump + uploads volume into <dir>/backups/
    python3 -m smm.postiz_stack down          stop (data volumes stay)

Where: $SMM_POSTIZ_DIR, default ~/.smm/postiz (an existing ~/.offstage/postiz is kept: host.app_home) (never inside the repo: it holds secrets). Files there:
  postiz-docker-compose/            clone of https://github.com/gitroomhq/postiz-docker-compose (AGPL-3.0), never edited
  stack.env                         generated once, owner-only (0600): JWT_SECRET, POSTGRES_PASSWORD, POSTIZ_PUBLIC_URL,
                                    provider app keys. Never printed, never copied into the repo.
  postiz-docker-compose/docker-compose.override.yml   generated from stack.env on every `up` (0600)

The override: our own JWT secret and Postgres password, public URL (MAIN_URL, FRONTEND_URL, NEXT_PUBLIC_BACKEND_URL),
DISABLE_REGISTRATION=true (only the first sign-up, the owner's admin account, is allowed), API_LIMIT=300 per hour, and
the web port bound to 127.0.0.1 only (reach it from outside through the HTTPS reverse proxy; INSTALL_GUIDE.md).
Image pin: after the first healthy `up` the running Postiz image digest is written to stack.env (POSTIZ_IMAGE) and the
override pins it, so a restart never pulls a newer Postiz whose API may differ; `update` is the deliberate upgrade (backup,
pull, up, new pin). In the Claude Code cloud the stack is refused (a cloud session is thrown away after each run): run
Postiz on a server or VPS and set POSTIZ_API_URL to its https address (INSTALL_GUIDE.md, Deploy targets).
Test hooks: SMM_POSTIZ_COMPOSE_REPO (a local folder or URL to clone), SMM_POSTIZ_WAIT (health wait seconds),
SMM_POSTIZ_LOCAL_URL (default http://localhost:4007). Docker itself comes from team/tools.json (tool "docker").
"""
from __future__ import annotations

import argparse
import getpass
import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from smm_core import fileio, host

COMPOSE_REPO = "https://github.com/gitroomhq/postiz-docker-compose.git"
REPO_ROOT = Path(__file__).resolve().parents[3]
PROVIDER_KEYS = ["FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET", "INSTAGRAM_APP_ID", "INSTAGRAM_APP_SECRET",
                 "YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET",
                 "TIKTOK_CLIENT_ID", "TIKTOK_CLIENT_SECRET"]
CALLBACK = "{url}/integrations/social/{provider}"      # docs.postiz.com/self-host/providers/*: redirect URI per provider


def base_dir() -> Path:
    d = Path(os.environ.get("SMM_POSTIZ_DIR") or host.app_home() / "postiz").expanduser().resolve()
    try:
        d.relative_to(REPO_ROOT.resolve())
        raise SystemExit(f"REFUSED: SMM_POSTIZ_DIR {d} is inside the repo (public): it would hold secrets. Use a folder outside it.")
    except ValueError:
        return d


def compose_dir() -> Path:
    return base_dir() / "postiz-docker-compose"


def local_url() -> str:
    return os.environ.get("SMM_POSTIZ_LOCAL_URL", "http://localhost:4007").rstrip("/")


def read_env(p: Path) -> dict:
    return fileio.read_env(p)


def write_private(p: Path, text: str) -> None:
    fileio.atomic_write_text(p, text, mode=0o600)          # 0600 before the first byte (no window for other users)


def stack_env() -> dict:
    """stack.env, made once with random secrets (re-running never changes them: the database keeps its password)."""
    p = base_dir() / "stack.env"
    e = read_env(p)
    changed = False
    for k, make in (("JWT_SECRET", lambda: secrets.token_urlsafe(48)), ("POSTGRES_PASSWORD", lambda: secrets.token_hex(24)),
                    ("POSTIZ_PUBLIC_URL", local_url)):
        if not e.get(k):
            e[k] = make()
            changed = True
    if changed or not p.exists():
        save_env(e)
    return e


def save_env(e: dict) -> None:
    lines = ["# Postiz stack settings for this machine (smm.postiz_stack). Secrets: never commit, never paste in chat."]
    lines += [f"{k}={v}" for k, v in e.items()]
    write_private(base_dir() / "stack.env", "\n".join(lines) + "\n")


def _q(v: str) -> str:
    """YAML single-quoted, with $ doubled (Compose would read $X as a variable)."""
    return "'" + str(v).replace("'", "''").replace("$", "$$") + "'"


def override_text(e: dict) -> str:
    url = e["POSTIZ_PUBLIC_URL"].rstrip("/")
    env = {"MAIN_URL": url, "FRONTEND_URL": url, "NEXT_PUBLIC_BACKEND_URL": f"{url}/api", "JWT_SECRET": e["JWT_SECRET"],
           "DATABASE_URL": f"postgresql://postiz-user:{e['POSTGRES_PASSWORD']}@postiz-postgres:5432/postiz-db-local",
           "DISABLE_REGISTRATION": "true", "API_LIMIT": e.get("API_LIMIT", "300"), "STORAGE_PROVIDER": e.get("STORAGE_PROVIDER", "local")}
    for k in PROVIDER_KEYS + ["CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_ACCESS_KEY", "CLOUDFLARE_SECRET_ACCESS_KEY", "CLOUDFLARE_BUCKETNAME",
                              "CLOUDFLARE_BUCKET_URL", "CLOUDFLARE_REGION"]:
        if e.get(k):
            env[k] = e[k]
    if not url.startswith("https://") and "localhost" not in url and "127.0.0.1" not in url:
        env["NOT_SECURED"] = "true"            # plain http on a LAN address: login cookies need it (docs: configuration reference)
    bind = e.get("POSTIZ_BIND", "127.0.0.1")
    lines = ["# Generated by smm.postiz_stack from ../stack.env. Do not edit: run `python3 -m smm.postiz_stack up` again.",
             "services:", "  postiz:", "    environment:"]
    lines += [f"      {k}: {_q(v)}" for k, v in env.items()]
    if e.get("POSTIZ_IMAGE"):
        lines.insert(3, f"    image: {_q(e['POSTIZ_IMAGE']).replace('$$', '$')}")       # pinned: no surprise upgrade
    lines += ["    ports: !override", f"      - \"{bind}:4007:5000\"",
              "  postiz-postgres:", "    environment:", f"      POSTGRES_PASSWORD: {_q(e['POSTGRES_PASSWORD'])}", ""]
    return "\n".join(lines)


def run(args: list[str], cwd: Path | None = None, timeout: int = 1800) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", f"{' '.join(args[:3])} did not finish in {timeout} s")
    except OSError as e:
        return subprocess.CompletedProcess(args, 127, "", f"{args[0]}: {e.__class__.__name__}")


def docker_ok() -> tuple[bool, str]:
    if not shutil.which("docker"):
        return False, "NEED DOCKER: docker is not installed (cd 03_Instagram && python3 -m smm.setup_tools --account <a> --only docker)"
    r = run(["docker", "info"], timeout=60)
    if r.returncode != 0:
        return False, ("NEED DOCKER_RUNNING: Docker is installed but not running. Mac: open Docker Desktop once (accept its terms), "
                       "wait for 'Engine running'. Linux: sudo systemctl enable --now docker")
    r = run(["docker", "compose", "version"], timeout=60)
    if r.returncode != 0:
        return False, ("NEED DOCKER_COMPOSE: `docker compose` (v2.24+) is missing (Linux: Docker's official packages, "
                       "curl -fsSL https://get.docker.com | sudo sh; INSTALL_GUIDE.md)")
    return True, "docker ok"


def ensure_clone() -> tuple[bool, str]:
    d = compose_dir()
    if (d / "docker-compose.yaml").exists() or (d / "docker-compose.yml").exists():
        return True, f"compose repo at {d}"
    if d.exists() and any(d.iterdir()):
        return False, (f"{d} exists but has no docker-compose.yaml (a broken clone?). Move it away "
                       f"(mv {d} {d}.broken), then run `python3 -m smm.postiz_stack up` again")
    d.parent.mkdir(parents=True, exist_ok=True)
    src = os.environ.get("SMM_POSTIZ_COMPOSE_REPO", COMPOSE_REPO)
    if not shutil.which("git"):
        return False, "NEED GIT: git is missing (Mac: xcode-select --install; Linux: sudo apt-get install -y git)"
    r = run(["git", "clone", "--depth", "1", src, str(d)], timeout=600)
    if r.returncode != 0:
        return False, f"clone of {src} failed: {(r.stderr or r.stdout).strip()[-160:]}"
    return True, f"cloned {src} into {d}"


def health(wait: float = 0) -> bool:
    deadline = time.time() + wait
    while True:
        try:
            with urllib.request.urlopen(local_url() + "/", timeout=10) as r:
                if r.status < 500:
                    return True
        except urllib.error.HTTPError as e:
            if e.code < 500:
                return True
        except Exception:
            pass
        if time.time() >= deadline:
            return False
        time.sleep(min(5, max(0.2, deadline - time.time())))


def compose(*args: str, timeout: int = 1800) -> subprocess.CompletedProcess:
    d = compose_dir()
    f = "docker-compose.yaml" if (d / "docker-compose.yaml").exists() else "docker-compose.yml"
    return run(["docker", "compose", "-f", f, "-f", "docker-compose.override.yml", *args], cwd=d, timeout=timeout)


def pin_image(e: dict) -> str:
    """The digest of the Postiz image that is running now (so the next `up` uses exactly it)."""
    ref = ""
    for img in ("ghcr.io/gitroomhq/postiz-app:latest", "ghcr.io/gitroomhq/postiz-app"):
        q = run(["docker", "image", "inspect", "--format", "{{index .RepoDigests 0}}", img], timeout=60)
        if q.returncode == 0 and "@sha256:" in q.stdout:
            ref = q.stdout.strip()
            break
    return ref


def up(out=print) -> int:
    if host.is_cloud():
        out("REFUSED: no Postiz inside a Claude Code cloud session (it is thrown away after every run). Run Postiz on a server "
            "or VPS (INSTALL_GUIDE.md, Deploy targets: Linux server) and set POSTIZ_API_URL=https://<postiz host>/api/public/v1")
        return 3
    ok, note = docker_ok()
    if not ok:
        out(note)
        return 3
    ok, note = ensure_clone()
    out(note)
    if not ok:
        return 1
    e = stack_env()
    write_private(compose_dir() / "docker-compose.override.yml", override_text(e))
    out("starting Postiz (first time: images download, a few minutes) ...")
    r = compose("up", "-d")
    if r.returncode != 0:
        out(f"docker compose up failed: {(r.stderr or r.stdout).strip()[-300:]}")
        return 1
    wait = float(os.environ.get("SMM_POSTIZ_WAIT", "420"))
    if not health(wait):
        out(f"Postiz did not answer on {local_url()} within {int(wait)} s; check: python3 -m smm.postiz_stack status")
        return 1
    url = e["POSTIZ_PUBLIC_URL"]
    if not e.get("POSTIZ_IMAGE"):
        ref = pin_image(e)
        if ref:
            e["POSTIZ_IMAGE"] = ref
            save_env(e)
            out(f"Postiz image pinned: {ref[:80]} (update with: python3 -m smm.postiz_stack update)")
    out(f"Postiz is up: {local_url()} (public address: {url})")
    out(f"API for set_secret.py: POSTIZ_API_URL={local_url()}/api/public/v1")
    if not url.startswith("https://"):
        out("NOTE: no public HTTPS address yet. Instagram (Meta) fetches the media from Postiz and Meta needs HTTPS callbacks: "
            "set one with `python3 -m smm.postiz_stack set-url https://postiz.<your-domain>` (INSTALL_GUIDE.md, HTTPS).")
    return 0


def callbacks(url: str) -> list[str]:
    url = url.rstrip("/")
    return [CALLBACK.format(url=url, provider=p) for p in ("instagram", "instagram-standalone", "facebook", "youtube", "linkedin", "linkedin-page", "tiktok")]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="smm.postiz_stack", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["up", "down", "status", "health", "set-url", "set-provider", "update", "backup", "callbacks"])
    ap.add_argument("value", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "up":
        return up()
    if a.cmd == "health":
        ok = health(float(os.environ.get("SMM_POSTIZ_WAIT", "0")) if a.value is None else float(a.value))
        print("Postiz OK" if ok else f"Postiz not answering on {local_url()}")
        return 0 if ok else 1
    if a.cmd == "status":
        if not compose_dir().exists():
            print("Postiz not installed yet: python3 -m smm.postiz_stack up")
            return 1
        r = compose("ps", timeout=120)
        print(r.stdout.strip() or r.stderr.strip())
        ok = health(0)
        print("Postiz OK" if ok else f"Postiz not answering on {local_url()}")
        return 0 if ok else 1
    if a.cmd == "set-url":
        if not a.value or not a.value.startswith(("https://", "http://")):
            ap.error("set-url needs https://<host> (http:// only for a trusted private network)")
        e = stack_env()
        e["POSTIZ_PUBLIC_URL"] = a.value.rstrip("/")
        save_env(e)
        print("public URL saved. Run `python3 -m smm.postiz_stack up`. Callback URLs for the developer apps:")
        print("\n".join("  " + c for c in callbacks(e["POSTIZ_PUBLIC_URL"])))
        return 0
    if a.cmd == "callbacks":
        print("\n".join(callbacks(stack_env()["POSTIZ_PUBLIC_URL"])))
        return 0
    if a.cmd == "set-provider":
        e = stack_env()
        keys = [a.value] if a.value else PROVIDER_KEYS
        for k in keys:
            if k not in PROVIDER_KEYS:
                ap.error(f"unknown key {k}; one of {', '.join(PROVIDER_KEYS)}")
            v = (getpass.getpass if "SECRET" in k else input)(f"{k} ({'set' if e.get(k) else 'empty'}; Enter = keep): ").strip()
            if v:
                e[k] = v
                print(f"  saved {k} ({len(v)} characters)")
        save_env(e)
        print("Now run: python3 -m smm.postiz_stack up   (Postiz restarts with the new keys)")
        return 0
    if a.cmd == "update":
        e = stack_env()
        if e.pop("POSTIZ_IMAGE", None):                    # the deliberate upgrade: unpin, pull, up, pin the new one
            save_env(e)
        r = run(["git", "-C", str(compose_dir()), "pull", "--ff-only"], timeout=300)
        print(r.stdout.strip() or r.stderr.strip())
        r = compose("pull")
        if r.returncode != 0:
            print(f"docker compose pull failed: {r.stderr.strip()[-200:]}")
            return 1
        return up()
    if a.cmd == "backup":
        d = base_dir() / "backups"
        d.mkdir(parents=True, exist_ok=True)
        t = datetime.now().strftime("%Y%m%d-%H%M")
        dump = d / f"postiz-db-{t}.sql"
        r = run(["docker", "exec", "postiz-postgres", "pg_dump", "-U", "postiz-user", "postiz-db-local"], timeout=1800)
        if r.returncode != 0:
            print(f"pg_dump failed: {r.stderr.strip()[-200:]}")
            return 1
        write_private(dump, r.stdout)
        r = run(["docker", "run", "--rm", "-v", "postiz-docker-compose_postiz-uploads:/u:ro", "-v", f"{d}:/b", "alpine",
                 "tar", "czf", f"/b/postiz-uploads-{t}.tgz", "-C", "/u", "."], timeout=3600)
        keep = int(os.environ.get("SMM_POSTIZ_BACKUPS_KEEP", "14"))
        for pat in ("postiz-db-*.sql", "postiz-uploads-*.tgz"):              # keep the newest 14 of each
            for old in sorted(d.glob(pat))[:-keep]:
                old.unlink()
        print(f"database: {dump}" + ("" if r.returncode == 0 else f"; uploads backup failed: {r.stderr.strip()[-160:]}")
              + ("" if r.returncode else f"; uploads: {d}/postiz-uploads-{t}.tgz") + "; stack.env: copy it to your password manager / safe place")
        return 0 if r.returncode == 0 else 1
    r = compose("down", timeout=600)
    print(r.stdout.strip() or r.stderr.strip() or "stopped")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
