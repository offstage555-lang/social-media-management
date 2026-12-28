"""D-22: run anywhere. Every OS adapter (simulated with SMM_OS / SMM_DEPLOY), the Claude Code cloud mode, the installers.
No network; nothing is installed or enabled (SMM_SCHED_DIR / test folders)."""
import json
import os
import plistlib
import subprocess
import sys
from pathlib import Path

import pytest

from smm import cloud, fileio, host, runner, setup_tools

TEAM = Path(__file__).resolve().parents[1]
ROOT = TEAM.parent


@pytest.mark.parametrize("osn,deploy,want", [("macos", "local", "launchd"), ("windows", "local", "schtasks"),
                                             ("linux", "cloud", "cloud"), ("macos", "cloud", "cloud")])
def test_scheduler_is_picked_from_os_and_deploy_target(monkeypatch, osn, deploy, want):
    monkeypatch.setenv("SMM_OS", osn)
    monkeypatch.setenv("SMM_DEPLOY", deploy)
    assert host.scheduler_for() == want


def test_linux_picks_systemd_when_the_user_bus_works_else_cron(monkeypatch):
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.delenv("SMM_SYSTEMD_DIR", raising=False)
    monkeypatch.setattr(host.shutil, "which", lambda x: None)
    assert host.scheduler_for() == "cron"
    monkeypatch.setattr(host.shutil, "which", lambda x: "/bin/systemctl")
    monkeypatch.setattr(host, "_run", lambda args, **kw: subprocess.CompletedProcess(args, 0, "", ""))
    assert host.scheduler_for() == "systemd"


def test_cloud_is_detected_from_claude_code_remote(monkeypatch):
    monkeypatch.delenv("SMM_DEPLOY", raising=False)
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    assert host.is_cloud() and host.deploy_target() == "cloud"
    monkeypatch.setenv("SMM_DEPLOY", "local")
    assert not host.is_cloud()


def test_launchd_plist_parses_and_escapes_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "macos")
    p = host.launchd_plist("demo", py="/Users/a&b/repo/.venv/bin/python", root=tmp_path)
    d = plistlib.loads(p.encode())
    assert d["Label"] == "com.smm.demo" and d["ProgramArguments"][0] == "/Users/a&b/repo/.venv/bin/python"
    assert d["ProgramArguments"][-3:] == ["tick", "--account", "demo"] and d["StartCalendarInterval"] == {"Minute": 2}
    assert d["EnvironmentVariables"]["LANG"].startswith("en_US") and d["WorkingDirectory"] == str(TEAM)


def test_systemd_units_cron_and_schtasks_are_complete(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_CONFIG_DIR", str(tmp_path / "cfg"))
    svc, tmr = host.systemd_units("demo", py="/srv/r/.venv/bin/python", root=tmp_path)
    mod = host.tick_args("demo", py="x")[2]                    # D-27: smm.cue once two teams are built (YouTube, D-28), else smm.runner
    assert mod == ("smm.cue" if len(host.platforms.built()) > 1 else "smm.runner")
    assert f"ExecStart=/srv/r/.venv/bin/python -m {mod} tick --account demo" in svc and "EnvironmentFile=-" in svc
    assert "OnCalendar=*-*-* *:02:00" in tmr and "Persistent=true" in tmr
    line = host.cron_line("demo", py="/srv/r/.venv/bin/python", root=tmp_path)
    assert line.startswith("2 * * * * cd ") and line.endswith("# smm demo")
    args = host.schtasks_args("demo", py=r"C:\r\.venv\Scripts\python.exe")
    assert args[:3] == ["schtasks", "/Create", "/F"] and "/XML" in args and "SMM-demo" in args
    xml = host.task_xml("demo", tmp_path)
    assert "<Interval>PT1H</Interval>" in xml and "<StartWhenAvailable>true</StartWhenAvailable>" in xml


@pytest.mark.parametrize("osn", ["macos", "linux", "windows"])
def test_install_schedule_writes_into_the_test_folder_on_every_os(monkeypatch, tmp_path, osn):
    monkeypatch.setenv("SMM_OS", osn)
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_SCHED_DIR", str(tmp_path / "sched"))
    monkeypatch.setenv("SMM_SCHEDULER", "cron")
    note = host.install_schedule("demo", tmp_path)
    files = list((tmp_path / "sched").iterdir())
    assert files and "not" in note
    if osn == "macos":
        assert plistlib.loads(files[0].read_bytes())["Label"] == "com.smm.demo"


def test_install_schedule_in_the_cloud_points_to_the_task_prompt(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    assert "CLOUD_TASK_PROMPT.md" in host.install_schedule("demo", tmp_path)


def test_setup_tools_timer_flag_uses_the_host_adapter(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "windows")
    monkeypatch.setenv("SMM_DEPLOY", "local")
    monkeypatch.setenv("SMM_SCHED_DIR", str(tmp_path / "s"))
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    assert setup_tools.main(["--account", "demo", "--timer"]) == 0
    assert list((tmp_path / "s").glob("schtasks_demo.txt"))


def test_pid_alive_and_windows_python_paths(monkeypatch):
    assert host.pid_alive(os.getpid()) and not host.pid_alive(0)
    monkeypatch.setenv("SMM_OS", "windows")
    assert host.venv_python(Path("C:/r")).as_posix().endswith(".venv/Scripts/python.exe")
    monkeypatch.setenv("SMM_OS", "linux")
    assert host.venv_python(Path("/r")).as_posix() == "/r/.venv/bin/python"


@pytest.mark.parametrize("osn,want", [("macos", "brew install ffmpeg"), ("linux", "sudo apt-get install -y ffmpeg"),
                                      ("windows", "winget install -e --id Gyan.FFmpeg")])
def test_each_os_gets_its_own_install_command(monkeypatch, osn, want):
    monkeypatch.setenv("SMM_OS", osn)
    t = next(t for t in setup_tools.toolbox.load()["tools"] if t["id"] == "ffmpeg")
    assert setup_tools._cmd_for_os(t).startswith(want)
    pip = next(t for t in setup_tools.toolbox.load()["tools"] if t["id"] == "pillow")
    assert setup_tools._cmd_for_os(pip).startswith("{python} -m pip")


def test_fedora_uses_dnf(monkeypatch):
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setattr(setup_tools.shutil, "which", lambda x: "/usr/bin/dnf" if x == "dnf" else None)
    t = next(t for t in setup_tools.toolbox.load()["tools"] if t["id"] == "tesseract")
    assert setup_tools._cmd_for_os(t) == "sudo dnf install -y tesseract"


def test_windows_never_runs_a_piped_script_itself(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "windows")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    t = next(t for t in setup_tools.toolbox.load()["tools"] if t["id"] == "claude-code")
    ok, note = setup_tools.install(setup_tools.Ctx("demo", yes=True), t)
    assert not ok and note.startswith("owner command")


def test_drive_probe_on_windows_looks_for_my_drive(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OS", "windows")
    monkeypatch.setenv("SMM_DRIVE_ROOT", str(tmp_path))
    assert setup_tools.drive_bases() == [str(tmp_path)]


def test_cloud_mode_hides_mac_only_tools_and_needs_the_drive_api(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setenv("SMM_OS", "linux")
    doc = setup_tools.run(setup_tools.Ctx("demo", check_only=True, out=lambda *a: None), only="google-drive,drive-folders,drive-api,homebrew")
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["google-drive"]["action"] == "n/a" and rows["drive-folders"]["action"] == "n/a"
    assert rows["drive-api"]["action"] != "n/a"


def test_cloud_secrets_come_from_the_task_environment_and_a_refresh_asks_for_an_update(tmp_path):
    a = runner.Account("offstage", tmp_path)
    a.dir.mkdir(parents=True)
    env = {"IG_USER_ID": "1", "IG_ACCESS_TOKEN": "general", "SMM_OFFSTAGE__IG_ACCESS_TOKEN": "mine", "POSTIZ_API_URL": "https://p.example/api/public/v1"}
    assert set(cloud.materialize_env(a, env)) == {"IG_USER_ID", "IG_ACCESS_TOKEN", "POSTIZ_API_URL"}
    assert fileio.read_env(a.dir / ".env")["IG_ACCESS_TOKEN"] == "mine"
    cloud.note_secret_update(a.dir, ["IG_ACCESS_TOKEN"], "weekly refresh", environ=env)
    need = json.loads((a.ig / "board" / "secret_update_needed.json").read_text())
    assert need["keys"] == ["IG_ACCESS_TOKEN"] and "mine" not in json.dumps(need)
    rep = runner.report(a, runner.now_ist("2026-12-21T10:00:00+05:30"))
    assert "cloud task ke environment" in rep and "--show-cloud-update" in rep
    cloud.materialize_env(a, dict(env, SMM_OFFSTAGE__IG_ACCESS_TOKEN="updated"))       # the owner updated the task
    assert not (a.ig / "board" / "secret_update_needed.json").exists()


def test_postiz_stack_is_refused_in_the_cloud(monkeypatch):
    from smm import postiz_stack
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    out = []
    assert postiz_stack.up(out.append) == 3 and "server or VPS" in out[0]


def test_drive_fetch_job_runs_only_in_the_cloud(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    runner.tick(a, runner.now_ist("2026-12-21T10:05:00+05:30"), fake=True)
    assert "drive-fetch" not in {k for k, v in a.state()["jobs"].items() if v.get("status")}


def test_installers_are_valid_and_install_py_refuses_bad_names():
    assert subprocess.run(["sh", "-n", str(ROOT / "install.sh")]).returncode == 0
    r = subprocess.run([sys.executable, str(ROOT / "install.py"), "../x"], capture_output=True, text=True)
    assert r.returncode == 2 and "letters, digits" in r.stdout
    r = subprocess.run([sys.executable, str(ROOT / "install.py")], capture_output=True, text=True)
    assert r.returncode == 2 and "install.py <account>" in r.stdout
    ps1 = (ROOT / "install.ps1").read_text()
    assert "install.py" in ps1 and "winget install -e --id Python.Python.3.12" in ps1
    sh = (ROOT / "install.sh").read_text()
    assert "exec \"$PY\" install.py" in sh and "/tmp" not in sh


def test_install_py_runs_end_to_end_with_test_hooks(tmp_path):
    """The real installer, every step, on this machine (no pip, no timer enabled, no tool really installed)."""
    import shutil
    repo = tmp_path / "repo"
    skip = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", ".claude", ".ruff_cache")
    shutil.copytree(ROOT, repo, ignore=lambda d, names: set(skip(d, names)) | ({"accounts"} if Path(d) == ROOT else set()))
    env = dict(os.environ, SMM_SETUP_PYTHON=sys.executable, SMM_SKIP_PIP="1", SMM_SCHED_DIR=str(tmp_path / "sched"), SMM_NO_BROWSER="1",
               SMM_DEPLOY="local", SMM_ROOT=str(repo), PATH=os.environ.get("PATH", ""), SMM_BREW_DIRS=str(tmp_path / "nobrew"))
    r = subprocess.run([sys.executable, str(repo / "install.py"), "demo", "--yes"], capture_output=True, text=True, env=env, timeout=600, stdin=subprocess.DEVNULL)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out[-1500:]
    for step in ("1/7", "2/7", "3/7", "4/7", "5/7", "6/7", "7/7"):
        assert step in out
    assert (repo / ".claude" / "agents" / "writer.md").exists() and (repo / "accounts" / "demo" / "PROFILE.md").exists()
    assert list((tmp_path / "sched").iterdir())


def test_no_hard_coded_tmp_or_library_paths_in_runtime_code():
    bad = []
    for f in list((TEAM / "src" / "smm").glob("*.py")) + list((ROOT / "02_Common_Teams" / "engine" / "smm_core").glob("*.py")) + list((TEAM / "tools").glob("*.py")) + list((ROOT / "01_Main_Manager").rglob("*.py")):
        t = f.read_text(encoding="utf-8")
        for pat in ('"/tmp', "'/tmp", "~/Library"):
            if pat in t:
                bad.append(f"{f.name}: {pat}")
    assert not bad, bad


def test_state_repo_round_trip_over_a_file_remote_keeps_secrets_out(tmp_path):
    """Cloud sessions: init, push, a fresh clone, pull. .env and DMs never reach the state repo."""
    bare = tmp_path / "state.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    root = tmp_path / "root"
    acc = root / "accounts" / "demo"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "instagram" / "community").mkdir()
    (acc / ".env").write_text("IG_ACCESS_TOKEN=secret\n")
    (acc / "instagram" / "board" / "approvals.csv").write_text("id\nP-1\n")
    (acc / "instagram" / "community" / "dms_new.csv").write_text("message_id,text\n1,hi\n")
    env = dict(os.environ, SMM_ROOT=str(root), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")
    env.pop("SMM_STATE_PRIVATE_OK", None)
    ss = [sys.executable, str(ROOT / "01_Main_Manager" / "setup" / "state_sync.py"), "--account", "demo"]
    r = subprocess.run(ss + ["init", "--remote", f"file://{bare}"], env=env, capture_output=True, text=True)
    assert "STATE REPO READY" in r.stdout, r.stdout + r.stderr
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(bare), str(clone)], check=True)
    assert (clone / "instagram" / "board" / "approvals.csv").exists()
    assert not (clone / ".env").exists() and not (clone / "instagram" / "community" / "dms_new.csv").exists()
    (acc / "instagram" / "board" / "approvals.csv").write_text("id\nP-1\nP-2\n")
    assert subprocess.run(ss + ["push"], env=env, capture_output=True, text=True).returncode == 0
    subprocess.run(["git", "-C", str(clone), "pull", "-q"], check=True, env=env)
    assert "P-2" in (clone / "instagram" / "board" / "approvals.csv").read_text()


def test_install_py_in_the_cloud_writes_the_task_secrets_before_the_tool_checks(tmp_path):
    import shutil
    repo = tmp_path / "repo"
    skip = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", ".claude", ".ruff_cache")
    shutil.copytree(ROOT, repo, ignore=lambda d, names: set(skip(d, names)) | ({"accounts"} if Path(d) == ROOT else set()))
    env = dict(os.environ, SMM_SETUP_PYTHON=sys.executable, SMM_SKIP_PIP="1", SMM_DEPLOY="cloud", SMM_ROOT=str(repo),
               SMM_NO_BROWSER="1", SMM_DEMO__IG_USER_ID="1784", IG_ACCESS_TOKEN="tok-from-task", SMM_OFFLINE="1")
    r = subprocess.run([sys.executable, str(repo / "install.py"), "demo", "--yes", "--no-timer", "--extras", "youtube"],
                       capture_output=True, text=True, env=env, timeout=600, stdin=subprocess.DEVNULL)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out[-1500:]
    assert "cloud: 2 secret(s)" in out and "tok-from-task" not in out
    e = fileio.read_env(repo / "accounts" / "demo" / ".env")
    assert e["IG_ACCESS_TOKEN"] == "tok-from-task" and e["IG_USER_ID"] == "1784"


def test_drive_api_fetch_follows_pages_and_keeps_drive_modified_time(tmp_path, monkeypatch):
    """Drive API backend with a fake client: every page is read, files land whole, and the copy keeps Drive's
    modifiedTime (else transcribe would see each session's fresh download as 'still syncing' for ever)."""
    import hashlib
    import types
    sys.path.insert(0, str(TEAM / "tools"))
    import drive_fetch
    files = {f"id{i}": (f"v{i}.mp4", f"video {i}".encode()) for i in range(7)}

    class Req:
        def __init__(self, v):
            self.v = v

        def execute(self):
            return self.v

    class Files:
        def list(self, q, fields, pageSize, pageToken, **kw):
            ids = sorted(files)
            s = int(pageToken or 0)
            page = ids[s:s + 3]
            out = {"files": [{"id": i, "name": files[i][0], "md5Checksum": hashlib.md5(files[i][1]).hexdigest(),
                              "modifiedTime": "2026-12-01T10:00:00Z"} for i in page]}
            if s + 3 < len(ids):
                out["nextPageToken"] = str(s + 3)
            return Req(out)

        def get_media(self, fileId, **kw):
            return files[fileId][1]

    class DL:
        def __init__(self, fh, data, chunksize):
            self.fh, self.data = fh, data

        def next_chunk(self):
            self.fh.write(self.data)
            return None, True

    disc = types.SimpleNamespace(build=lambda *a, **k: types.SimpleNamespace(files=lambda: Files()))
    monkeypatch.setitem(sys.modules, "googleapiclient", types.ModuleType("googleapiclient"))
    monkeypatch.setitem(sys.modules, "googleapiclient.discovery", disc)
    monkeypatch.setitem(sys.modules, "googleapiclient.http", types.SimpleNamespace(MediaIoBaseDownload=DL))
    monkeypatch.setattr(drive_fetch, "_creds", lambda raw: object())
    dest = tmp_path / "v"
    dest.mkdir()
    state = {}
    assert drive_fetch.fetch_api("{}", "FOLDER", "video_inbox", dest, 60, state) == 7
    got = sorted(p.name for p in dest.iterdir())
    assert got == [f"v{i}.mp4" for i in range(7)]
    from datetime import datetime, timezone
    assert int((dest / "v3.mp4").stat().st_mtime) == int(datetime(2026, 12, 1, 10, tzinfo=timezone.utc).timestamp())
    assert drive_fetch.fetch_api("{}", "FOLDER", "video_inbox", dest, 60, state) == 0        # unchanged md5: nothing again


def test_fresh_cloud_session_creates_the_media_folders_before_the_needs_checks(tmp_path, monkeypatch):
    """E2E v2 finding: in a fresh session cache/drive/ did not exist yet, so transcribe stayed NEED VIDEO_INBOX for ever."""
    acc = tmp_path / "accounts" / "demo"
    (acc / "instagram").mkdir(parents=True)
    cache = acc / "cache" / "drive"
    cfg = {"video_inbox": str(cache / "video_inbox"), "edited_inbox": str(cache / "edited_inbox"),
           "photo_inbox": str(tmp_path / "elsewhere"), "drive_folders": {"video_inbox": "F1", "edited_inbox": "F2", "photo_inbox": "F3"}}
    (acc / "instagram" / "config.json").write_text(json.dumps(cfg))
    assert sorted(cloud.prepare_inboxes(acc)) == ["edited_inbox", "video_inbox"]
    assert (cache / "video_inbox").is_dir() and not (tmp_path / "elsewhere").exists()     # only inside cache/drive/
    src = tmp_path / "drive" / "video_inbox"
    src.mkdir(parents=True)
    (src / "ep.mp4").write_bytes(b"x")
    env = dict(os.environ, SMM_ROOT=str(tmp_path), SMM_DRIVE_FAKE_DIR=str(tmp_path / "drive"), SMM_DEPLOY="cloud",
               IG_ACCESS_TOKEN="t-from-env")
    r = subprocess.run([sys.executable, "-m", "smm.cloud", "prepare", "--account", "demo"], env=env, capture_output=True,
                       text=True, cwd=str(TEAM))
    assert r.returncode == 0, r.stdout + r.stderr
    assert (cache / "video_inbox" / "ep.mp4").exists() and "t-from-env" not in r.stdout
    assert fileio.read_env(acc / ".env")["IG_ACCESS_TOKEN"] == "t-from-env"
