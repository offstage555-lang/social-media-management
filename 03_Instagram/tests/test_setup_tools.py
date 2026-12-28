"""smm.setup_tools: install every free tool from team/tools.json, logins one at a time, status file. No network:
missing tools are simulated with a fake PATH (fake brew), a fake python (SMM_SETUP_PYTHON) and a fake Graph API."""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from smm import setup_tools as S
from smm import toolbox

TEAM = Path(__file__).resolve().parents[1]

FAKE_PY = r'''#!{exe}
import os, sys
from pathlib import Path
state = Path(os.environ["FAKE_STATE"]); state.mkdir(parents=True, exist_ok=True)
log = state / "calls.log"
with log.open("a") as f: f.write(" ".join(sys.argv[1:]) + "\n")
inst = state / "installed"; have = set(inst.read_text().split()) if inst.exists() else set()
MOD = {{"faster-whisper": "faster_whisper", "scenedetect[opencv-headless]": "scenedetect", "opencv-python-headless": "cv2", "pillow": "PIL",
       "playwright": "playwright", "pyloudnorm": "pyloudnorm", "pytesseract": "pytesseract", "matplotlib": "matplotlib",
       "google-api-python-client": "googleapiclient"}}
a = sys.argv[1:]
if a[:3] == ["-m", "pip", "install"]:
    for x in a[3:]:
        if x.startswith("-"): continue
        have.add(MOD.get(x, "smm" if x.endswith("[all]") else x))
    inst.write_text(" ".join(sorted(have))); sys.exit(0)
if a[:1] == ["-c"]:
    code = a[1]
    if code.startswith("import sys"): sys.exit(0)
    mod = code.split("import ")[1].split(".")[0].split(";")[0].strip()
    sys.exit(0 if mod in have or mod == "smm" else 1)
if a[:3] == ["-m", "playwright", "install"]:
    p = Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"]) / "chromium-1"; p.mkdir(parents=True, exist_ok=True); sys.exit(0)
if len(a) > 1 and a[0].endswith("transcribe.py") and "--warm" in a:
    (Path(os.environ["HF_HOME"]) / "hub" / "models--Systran--faster-whisper-small").mkdir(parents=True, exist_ok=True); sys.exit(0)
sys.exit(0)
'''

FAKE_BREW = r'''#!{exe}
import os, sys
from pathlib import Path
bin_ = Path(sys.argv[0]).parent
with (Path(os.environ["FAKE_STATE"]) / "brew.log").open("a") as f: f.write(" ".join(sys.argv[1:]) + "\n")
a = sys.argv[1:]
if a == ["--version"]: print("Homebrew 4.9"); sys.exit(0)
if a and a[0] == "install":
    name = a[-1]
    made = {{"ffmpeg": ["ffmpeg", "ffprobe"], "tesseract": ["tesseract"], "claude-code": ["claude"], "python@3.12": [],
            "git": ["git"], "node": ["node", "npm"]}}.get(name, [])
    for m in made:
        p = bin_ / m; p.write_text("#!{exe}\nimport sys; sys.exit(0)\n"); p.chmod(0o755)
    if name == "google-drive": Path(os.environ["SMM_DRIVE_ROOT"]).mkdir(parents=True, exist_ok=True)
    sys.exit(0)
sys.exit(1)
'''


@pytest.fixture
def env(tmp_path, monkeypatch):
    b = tmp_path / "bin"; b.mkdir()
    st = tmp_path / "state"; st.mkdir()
    fp = tmp_path / "fakepy"; fp.write_text(FAKE_PY.format(exe=sys.executable)); fp.chmod(0o755)
    monkeypatch.setenv("PATH", str(b))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("FAKE_STATE", str(st))
    monkeypatch.setenv("SMM_SETUP_PYTHON", str(fp))
    monkeypatch.setenv("SMM_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(tmp_path / "pw"))
    monkeypatch.setenv("HF_HOME", str(tmp_path / "hf"))
    monkeypatch.setenv("SMM_DRIVE_ROOT", str(tmp_path / "drive"))
    monkeypatch.setenv("SMM_NO_BROWSER", "1")
    monkeypatch.setenv("SMM_BREW_DIRS", str(tmp_path / "opt_homebrew_bin"))
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    monkeypatch.setenv("SMM_OS", "macos")                       # the owner's MacBook (Linux has its own test)
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(tmp_path / "postiz"))
    monkeypatch.setenv("SMM_POSTIZ_LOCAL_URL", "http://127.0.0.1:9")   # nothing listens: Postiz is "down"
    monkeypatch.setenv("SMM_POSTIZ_WAIT", "0")
    monkeypatch.delenv("SMM_PLATFORMS", raising=False)
    (tmp_path / "root" / "accounts" / "demo").mkdir(parents=True)
    return tmp_path


def with_brew(tmp):
    p = tmp / "bin" / "brew"; p.write_text(FAKE_BREW.format(exe=sys.executable)); p.chmod(0o755)


def run(yes=True, check=False, answers=None, account="demo"):
    out, asked = [], list(answers or [])
    ctx = S.Ctx(account, yes=yes, check_only=check, out=out.append, ask=lambda q: asked.pop(0) if asked else "")
    return S.run(ctx), out, ctx


def test_tools_json_has_every_audit_tool_and_required_fields():
    d = toolbox.load()
    ids = {t["id"] for t in d["tools"]}
    for need in ("ffmpeg", "faster-whisper", "scenedetect", "opencv", "pillow", "playwright", "chromium", "pyloudnorm", "tesseract",
                 "pytesseract", "matplotlib", "google-api-client", "claude-login", "meta-graph", "meta-app-review", "input-sheet",
                 "drive-folders", "youtube-api", "homebrew", "smm-agents", "docker", "postiz-stack", "postiz-api",
                 "postiz-meta-app", "postiz-channel-instagram", "postiz-public-url", "postiz-youtube-app", "postiz-linkedin-app"):
        assert need in ids, need
    for t in d["tools"]:
        assert t["kind"] in ("system", "python", "api", "claude-skill", "login")
        assert t["priority"] in ("must", "should", "nice") and t["check"] and isinstance(t["install"], dict)
        if t["kind"] in ("login", "api"):
            assert t["login"]["steps"]
    assert "buffer" not in ids                                         # D-20: Postiz replaced Buffer
    for t in d["tools"]:
        if t["id"].startswith("postiz-") and t["kind"] == "login" and t.get("platforms"):
            assert any("integrations/social/" in st or "callbacks" in st for st in t["login"]["steps"]) or t["id"].startswith("postiz-channel"), t["id"]
    banned = json.dumps(d).lower()
    for x in ("pip install instagrapi", "pip install instaloader", "pip install yt-dlp", "pip install pytrends"):
        assert x not in banned


def test_yes_installs_every_free_tool_but_never_homebrew(env):
    doc, out, _ = run(yes=True)
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["homebrew"]["action"] == "need" and "NEED HOMEBREW" in rows["homebrew"]["note"]
    assert rows["ffmpeg"]["action"] == "need"                         # needs brew first: a clear NEED, nothing guessed
    for t in ("faster-whisper", "pillow", "opencv", "scenedetect", "matplotlib", "playwright", "chromium", "whisper-model"):
        assert rows[t]["ready"], (t, rows[t])
    assert rows["pyloudnorm"]["action"] == "need" and "ffmpeg" in rows["pyloudnorm"]["note"]   # needs ffmpeg, which needs brew
    calls = (env / "state" / "calls.log").read_text()
    assert "-m pip install -q faster-whisper" in calls and "-m playwright install chromium" in calls
    assert not (env / "state" / "brew.log").exists()


def test_with_brew_system_tools_install_then_recheck(env):
    with_brew(env)
    doc, out, _ = run(yes=True)
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["homebrew"]["ready"]
    for t in ("ffmpeg", "tesseract", "claude-code", "google-drive"):
        assert rows[t]["ready"] and rows[t]["action"] == "installed", (t, rows[t])
    brew = [l for l in (env / "state" / "brew.log").read_text().splitlines() if l.startswith("install")]
    brew = "\n".join(brew)
    assert "install ffmpeg" in brew and "install --cask claude-code" in brew
    doc2, _, _ = run(yes=True)                                         # idempotent: nothing installed twice
    assert "\n".join(l for l in (env / "state" / "brew.log").read_text().splitlines() if l.startswith("install")) == brew
    assert all(r["action"] in ("ok", "need", "failed", "login_needed", "later", "n/a") for r in doc2["tools"]), {r["id"]: r["action"] for r in doc2["tools"]}


def test_logins_are_need_lines_in_yes_mode_and_status_has_no_secrets(env):
    with_brew(env)
    acc = env / "root" / "accounts" / "demo"
    (acc / ".env").write_text("IG_USER_ID=1784\nIG_ACCESS_TOKEN=supersecretvalue\n")
    doc, out, _ = run(yes=True)
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["meta-graph"]["ready"]
    assert rows["postiz-api"]["action"] == "login_needed" and "install.py demo" in rows["postiz-api"]["note"]
    assert "cd 03_Instagram && python3 -m smm.setup_tools --account demo" in rows["postiz-api"]["note"]
    assert rows["docker"]["action"] == "need" and "NEED DOCKER" in rows["docker"]["note"]          # Docker Desktop: owner's typed yes
    assert rows["postiz-youtube-app"]["action"] == "later" and "postiz-youtube-app" not in doc["must_missing"]
    st = (acc / "instagram" / "board" / "tools_status.json").read_text() + (acc / "instagram" / "board" / "tools_status.md").read_text()
    assert "supersecretvalue" not in st and "\n".join(out).count("supersecretvalue") == 0
    assert "taiyaar" in (acc / "instagram" / "board" / "tools_status.md").read_text()
    assert "postiz-api" in doc["must_missing"] and "postiz-stack" in doc["must_missing"]


def test_check_only_changes_nothing(env):
    with_brew(env)
    doc, out, _ = run(yes=False, check=True)
    assert "install" not in (env / "state" / "brew.log").read_text() and not (env / "state" / "calls.log").read_text().count("pip install")
    assert {r["action"] for r in doc["tools"]} <= {"ok", "missing", "login_needed", "later", "n/a"}


def test_interactive_homebrew_needs_a_typed_yes(env, monkeypatch):
    ran = []
    monkeypatch.setattr(S, "install", lambda ctx, t: (ran.append(t["id"]), (False, "x"))[1])
    run(yes=False, answers=["n"] + [""] * 50)
    assert "homebrew" not in ran
    ran.clear()
    run(yes=False, answers=["y"] + [""] * 50)
    assert ran[0] == "homebrew"


def test_interactive_login_walks_drive_folders_and_secrets(env, monkeypatch):
    with_brew(env)
    drive = env / "drive" / "My Drive" / "OFFSTAGE" / "INPUT"
    for d in ("01_VIDEO", "02_EDITED", "03_PHOTO"):
        (drive / d).mkdir(parents=True)
    asked_keys = []

    def fake_secret(ctx, key):
        asked_keys.append(key)
        envf = ctx.acc_dir / ".env"
        envf.write_text(envf.read_text() + f"{key}=FAKE_{key}\n" if envf.exists() else f"{key}=FAKE_{key}\n")
    monkeypatch.setattr(S, "set_secret", fake_secret)
    monkeypatch.setitem(S.VERIFY, "meta", lambda ctx: (True, "Meta OK: @demo"))
    monkeypatch.setitem(S.VERIFY, "postiz", lambda ctx: (True, "Postiz channels: ch1"))
    monkeypatch.setitem(S.VERIFY, "sheet", lambda ctx: (True, "sheet pull OK"))
    monkeypatch.setitem(S.VERIFY, "youtube", lambda ctx: (True, "ok"))
    monkeypatch.setitem(S.VERIFY, "meta_permissions", lambda ctx: (False, "not granted yet"))
    monkeypatch.setattr(S.subprocess, "run", _passthrough(S.subprocess.run))
    answers = ["n",                       # homebrew already there: not asked; first question = Docker Desktop install (no)
               "",                        # claude login Enter
               ] + ["", "y"] + [""] * 40   # Drive sign-in Enter, Drive folders "y"
    doc, out, ctx = run(yes=False, answers=answers)
    cfg = json.loads((ctx.ig / "config.json").read_text())
    assert cfg["video_inbox"].endswith("01_VIDEO") and cfg["photo_inbox"].endswith("03_PHOTO")
    assert "IG_ACCESS_TOKEN" in asked_keys and "INPUT_SHEET_URL" in asked_keys
    assert "POSTIZ_API_KEY" not in asked_keys            # Postiz is not running (Docker declined): its key waits, a clear NEED
    assert {r["id"]: r for r in doc["tools"]}["postiz-api"]["note"].startswith("NEED POSTIZ_API: first postiz-stack")
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["meta-graph"]["ready"] and rows["meta-graph"].get("verified") is True


def _passthrough(real):
    def run(args, *a, **k):                  # input_master init (after the sheet URL) is not run in tests
        if isinstance(args, list) and any("input_master.py" in str(x) for x in args):
            class R: returncode, stdout, stderr = 0, "", ""
            return R()
        return real(args, *a, **k)
    return run


def test_find_drive_inputs(env):
    assert S.find_drive_inputs(S.Ctx("demo", yes=True)) == {}
    (env / "drive" / "Shared drives" / "Team" / "INPUT" / "01_VIDEO").mkdir(parents=True)
    f = S.find_drive_inputs(S.Ctx("demo", yes=True))
    assert f["video_inbox"].endswith("INPUT/01_VIDEO") and "edited_inbox" not in f


def test_launchd_plist_uses_the_setup_python_and_hourly(env, monkeypatch):
    monkeypatch.setenv("SMM_LAUNCHD_DIR", str(env / "la"))
    msg = S.launchd(S.Ctx("demo", yes=True))
    p = env / "la" / "com.smm.demo.plist"
    t = p.read_text()
    assert p.exists() and "not loaded" in msg
    assert os.environ["SMM_SETUP_PYTHON"] in t and "<string>tick</string>" in t and "<key>Minute</key><integer>2</integer>" in t
    assert "/opt/homebrew/bin" in t and ".local/bin" in t


def test_list_and_probe_cli(env):
    assert "Ye tools hum use karte hain" in S.listing() and "Meta Graph API" in S.listing()
    assert S.main(["--probe", "meta-graph", "--account", "demo"]) == 1
    (env / "root" / "accounts" / "demo" / ".env").write_text("IG_USER_ID=1\nIG_ACCESS_TOKEN=FAKE\n")
    assert S.main(["--probe", "meta-graph", "--account", "demo"]) == 0


class Graph(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        body = {"username": "offstage_demo", "followers_count": 120} if "/1784?" in self.path else \
            {"data": [{"permission": "instagram_manage_messages", "status": "granted"}, {"permission": "instagram_manage_comments", "status": "granted"}]}
        b = json.dumps(body).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


def test_verify_meta_live_call_against_a_fake_graph(env, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Graph); threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        monkeypatch.setenv("IG_GRAPH_SCHEME", "http")
        (env / "root" / "accounts" / "demo" / ".env").write_text(f"IG_USER_ID=1784\nIG_ACCESS_TOKEN=tok_secret\nIG_GRAPH_HOST=127.0.0.1:{srv.server_port}\n")
        ctx = S.Ctx("demo", yes=True)
        ok, note = S.v_meta(ctx)
        assert ok and "@offstage_demo" in note and "tok_secret" not in note
        ok, note = S.v_meta_permissions(ctx)
        assert ok and S._app_review(ctx)
    finally:
        srv.shutdown(); srv.server_close()


def test_need_line_points_to_setup(monkeypatch):
    monkeypatch.setenv("SMM_OS", "macos")
    line = toolbox.need_line("ffmpeg", "demo")
    assert line.startswith("NEED FFMPEG:") and "python3 -m smm.setup_tools --account demo" in line and "brew install ffmpeg" in line


def test_install_sh_is_valid_bash_and_bootstrap_wrapper_runs():
    root = TEAM.parent
    assert subprocess.run(["bash", "-n", str(root / "install.sh")]).returncode == 0
    r = subprocess.run([sys.executable, str(root / "01_Main_Manager" / "setup" / "bootstrap.py"), "--list"], capture_output=True, text=True)
    assert r.returncode == 0 and "Claude Code" in r.stdout


def test_brew_in_opt_homebrew_is_found_and_added_to_path(env):
    d = env / "opt_homebrew_bin"; d.mkdir()
    p = d / "brew"; p.write_text(FAKE_BREW.format(exe=sys.executable)); p.chmod(0o755)
    assert str(d) not in os.environ["PATH"]
    doc, out, _ = run(yes=True)
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["homebrew"]["ready"] and rows["ffmpeg"]["ready"] and str(d) in os.environ["PATH"].split(os.pathsep)[0]


def test_brew_installed_during_the_run_is_used_for_the_rest(env, monkeypatch):
    d = env / "opt_homebrew_bin"

    def fake_install(ctx, t):
        if t["id"] == "homebrew":                     # the official script puts brew in /opt/homebrew/bin, not on PATH
            d.mkdir(exist_ok=True)
            p = d / "brew"; p.write_text(FAKE_BREW.format(exe=sys.executable)); p.chmod(0o755)
            return True, "installed"
        return real(ctx, t)
    real = S.install
    monkeypatch.setattr(S, "install", fake_install)
    doc, out, _ = run(yes=False, answers=["y"] + [""] * 60)
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["homebrew"]["action"] == "installed" and rows["ffmpeg"]["action"] == "installed"


def test_only_secret_keys_are_called_hidden():
    assert S.hidden("IG_ACCESS_TOKEN") and S.hidden("INPUT_SHEET_URL") and S.hidden("POSTIZ_API_KEY") and S.hidden("FACEBOOK_APP_SECRET")
    assert not S.hidden("IG_USER_ID")
    src = (TEAM.parent / "01_Main_Manager" / "setup" / "set_secret.py").read_text()
    assert "URL|WEBHOOK" in src


def test_app_review_becomes_ready_from_the_live_permission_check(env, monkeypatch):
    (env / "root" / "accounts" / "demo" / ".env").write_text("IG_USER_ID=1784\nIG_ACCESS_TOKEN=FAKE\n")

    def perms(ctx):
        (ctx.ig / "board").mkdir(parents=True, exist_ok=True)
        (ctx.ig / "board" / "meta_permissions.json").write_text(json.dumps({"granted": ["instagram_manage_messages", "instagram_manage_comments"]}))
        return True, "granted"
    monkeypatch.setitem(S.VERIFY, "meta_permissions", perms)
    monkeypatch.setitem(S.VERIFY, "meta", lambda ctx: (True, "ok"))
    monkeypatch.setattr(S, "set_secret", lambda ctx, key: None)
    doc, _, _ = run(yes=False, answers=["n"] + [""] * 60)
    assert {r["id"]: r for r in doc["tools"]}["meta-app-review"]["ready"]


def test_bad_account_names_are_refused(env):
    for bad in ("../x", "r&d", "a/b", ""):
        with pytest.raises(SystemExit):
            S.main(["--account", bad, "--check"])


def test_fresh_clone_runs_without_pip_or_pythonpath(env):
    clean = {"PATH": "/usr/bin:/bin", "HOME": str(env / "home"), "SMM_ROOT": str(env / "root")}
    r = subprocess.run([sys.executable, "-m", "smm.setup_tools", "--list"], cwd=TEAM, env=clean, capture_output=True, text=True)
    assert r.returncode == 0 and ("Ye tools hum use karte hain" in r.stdout or "The tools we use" in r.stdout), r.stderr
    r = subprocess.run([sys.executable, "-m", "smm.setup_tools", "--account", "fresh", "--check"], cwd=TEAM, env=clean, capture_output=True, text=True)
    assert "ready." in r.stdout and "No module named" not in r.stderr
    assert (env / "root" / "accounts" / "fresh" / "instagram" / "board" / "tools_status.json").exists()


def test_every_installable_tool_has_a_command_for_each_os():
    """macOS, Linux and Windows (or one 'any' command): a tool limited by "os" only needs its own systems (tools #1)."""
    for t in toolbox.load()["tools"]:
        inst = t.get("install") or {}
        if t["kind"] in ("login", "api") or not inst or t["id"] == "claude-login":
            continue
        for o in t.get("os") or ("macos", "linux", "windows"):
            assert inst.get(o) or inst.get("any"), (t["id"], o)
