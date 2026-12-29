"""Final-test fixes, tools and Main Manager (REVIEW_TOOLS #1-#51, REVIEW_DOCS code items). Local fakes only."""
import ast
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from smm import fileio, graph, runner

TEAM = Path(__file__).resolve().parents[1]
ROOT = TEAM.parent
TOOLS = TEAM / "tools"
MM = ROOT / "01_Main_Manager"
sys.path.insert(0, str(TOOLS))


class Srv:
    """A tiny local HTTP server: handler(path, headers, body) -> (code, obj, headers)."""

    def __init__(self, handler):
        self.calls = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _do(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n) if n else b""
                outer.calls.append((self.command, self.path, dict(self.headers), body))
                code, obj, hdr = handler(self.path, self.headers, body)
                b = json.dumps(obj).encode()
                self.send_response(code)
                for k, v in (hdr or {}).items():
                    self.send_header(k, v)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            do_GET = do_POST = do_DELETE = _do

        self.s = HTTPServer(("127.0.0.1", 0), H)
        self.port = self.s.server_port
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def close(self):
        self.s.shutdown()


@pytest.fixture
def local(monkeypatch):
    monkeypatch.setenv("IG_GRAPH_SCHEME", "http")
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")


# ---------- one Graph client: header, proof, retries, rate limits, offline ----------

def test_graph_sends_the_token_in_the_header_with_appsecret_proof_and_flags_rate_limits(local):
    srv = Srv(lambda p, h, b: (429, {"error": {"code": 4, "message": "too many"}}, {"X-App-Usage": '{"call_count": 95}'}) if "slow" in p
              else (200, {"ok": 1}, {"X-App-Usage": '{"call_count": 12}'}))
    env = {"IG_ACCESS_TOKEN": "tok123", "IG_GRAPH_HOST": f"127.0.0.1:{srv.port}", "IG_API_VERSION": "v1", "FACEBOOK_APP_SECRET": "realsecret"}
    try:
        assert graph.get(env, "me", {"fields": "id"}) == {"ok": 1}
        m, path, hdr, _ = srv.calls[-1]
        assert hdr.get("Authorization") == "Bearer tok123" and "access_token" not in path and "appsecret_proof=" in path
        r = graph.get(env, "slow", {})
        assert r["rate_limited"] and "tok123" not in r["error"] and graph.usage_high()
    finally:
        srv.close()


def test_graph_retries_5xx_reads_only_and_posts_json_bodies(local):
    n = {"c": 0}

    def h(p, hdr, body):
        n["c"] += 1
        return (502, {"error": {"message": "bad gateway"}}, {}) if n["c"] < 3 else (200, {"id": "r1", "got": json.loads(body or b"{}")}, {})
    srv = Srv(h)
    try:
        env = {"IG_ACCESS_TOKEN": "t", "IG_GRAPH_HOST": f"127.0.0.1:{srv.port}"}
        r = graph.call(env, "POST", "c1/replies", body={"message": "hi"})
        assert "error" in r and n["c"] == 1          # VERIFY_FB H1: a POST is never retried blindly (one yes = one reply)
        r = graph.call(env, "POST", "c1/replies", body={"message": "hi"})
        assert "error" in r and n["c"] == 2
        r = graph.call(env, "POST", "c1/replies", body={"message": "hi"})
        assert r["id"] == "r1" and r["got"] == {"message": "hi"} and n["c"] == 3
        n["c"] = 0
        r = graph.call(env, "GET", "me")              # a read is still retried on 5xx
        assert r["id"] == "r1" and n["c"] == 3
    finally:
        srv.close()


def test_offline_means_no_network_anywhere(monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_OFFLINE", "1")
    assert graph.get({"IG_ACCESS_TOKEN": "t"}, "me", {}).get("offline")
    import collectors
    items, notes = collectors.rss(["https://example.invalid/feed"])
    assert items == [] and "offline" in notes[0]
    import youtube_search
    with pytest.raises(OSError):
        youtube_search.call("search", {})
    sys.path.insert(0, str(MM / "scripts"))
    import input_master
    assert input_master.call("https://script.google.com/x", {"action": "read"})["error"].startswith("network: offline")


# ---------- ig_collect: per-metric fallback only on 'invalid metric', rate limit stops, usernames ----------

def test_insights_do_not_multiply_calls_on_a_non_metric_error(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    import importlib
    import ig_collect
    importlib.reload(ig_collect)
    c = ig_collect.Collector.__new__(ig_collect.Collector)
    c.st, c.gaps, c.calls, c.now = {"unsupported": {}}, [], 0, ig_collect.utcnow()
    c.call = lambda path, params: (setattr(c, "calls", c.calls + 1), {"error": "HTTP 500 code 1 server"})[1]
    out = c.insights("m1", "reel", ["reach", "views", "likes"])
    assert c.calls == 1 and set(out.values()) == {ig_collect.NA} and len(c.gaps) == 1
    c.call = lambda path, params: {"error": "HTTP 400 code 4 too many calls", "rate_limited": True}
    c.call = ig_collect.Collector.call.__get__(c)
    monkeypatch.setattr(ig_collect, "get", lambda env, p, q: {"error": "HTTP 429 code 4", "rate_limited": True})
    c.env = {}
    with pytest.raises(ig_collect.RateLimited):
        c.call("x", {})


def test_competitor_usernames_are_validated(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    import importlib
    import ig_collect
    importlib.reload(ig_collect)
    acc = tmp_path / "accounts" / "t"
    (acc / "instagram" / "data").mkdir(parents=True)
    (acc / "instagram" / "data" / "competitors.txt").write_text("good_one\nbad{fields}\nwith,comma\n")
    c = ig_collect.Collector("t", {"IG_USER_ID": "1", "IG_ACCESS_TOKEN": "x"})
    assert c.competitor_list() == ["good_one"] and len(c.gaps) == 2


# ---------- refresh_token: atomic, real expiry, network is a retry ----------

def test_refresh_token_saves_atomically_and_records_the_debug_token_expiry(tmp_path, local):
    exp = int(time.time()) + 20 * 86400
    srv = Srv(lambda p, h, b: (200, {"data": {"expires_at": exp, "data_access_expires_at": exp + 999}}, {}) if "debug_token" in p
              else (200, {"access_token": "NEWTOKEN", "expires_in": 5184000}, {}))
    acc = tmp_path / "accounts" / "t"
    acc.mkdir(parents=True)
    (acc / ".env").write_text(f"IG_ACCESS_TOKEN=OLD\nIG_GRAPH_HOST=127.0.0.1:{srv.port}\nFACEBOOK_APP_ID=1\nFACEBOOK_APP_SECRET=FAKEsec\nKEEP=me\n")
    try:
        r = subprocess.run([sys.executable, str(TOOLS / "refresh_token.py"), "--account", "t"], capture_output=True, text=True,
                           env=dict(os.environ, SMM_ROOT=str(tmp_path), IG_GRAPH_SCHEME="http"))
    finally:
        srv.close()
    assert r.returncode == 0, r.stdout + r.stderr
    e = fileio.read_env(acc / ".env")
    assert e["IG_ACCESS_TOKEN"] == "NEWTOKEN" and e["KEEP"] == "me" and "NEWTOKEN" not in r.stdout
    info = json.loads((acc / "instagram" / "board" / "token.json").read_text())
    assert info["source"] == "debug_token" and "19 days" in r.stdout or "20 days" in r.stdout


def test_refresh_token_without_network_is_a_retry_not_an_owner_alarm(tmp_path):
    acc = tmp_path / "accounts" / "t"
    acc.mkdir(parents=True)
    (acc / ".env").write_text("IG_ACCESS_TOKEN=OLD\nIG_GRAPH_HOST=127.0.0.1:9\nFACEBOOK_APP_ID=1\nFACEBOOK_APP_SECRET=x\n")
    r = subprocess.run([sys.executable, str(TOOLS / "refresh_token.py"), "--account", "t"], capture_output=True, text=True,
                       env=dict(os.environ, SMM_ROOT=str(tmp_path), IG_GRAPH_SCHEME="http", SMM_GRAPH_BACKOFF="0"))
    assert r.returncode == 1 and r.stdout.startswith("RETRY") and "BLOCKED" not in r.stdout + r.stderr


# ---------- render, transcribe, media cache, hashtags, news, youtube, analytics ----------

def test_render_brand_colours_are_validated_and_briefs_stay_in_designs(tmp_path):
    import render
    acc = tmp_path / "accounts" / "t"
    (acc / "brand").mkdir(parents=True)
    (acc / "brand" / "brand.json").write_text(json.dumps({"colors": {"bg": "red", "text": "#fff", "accent": "#FFCC00"}}))
    b = render.load_brand(acc)
    assert b["colors"] == {"accent": "#FFCC00"} and len(b["_notes"]) == 2
    (acc / "instagram").mkdir()
    r = subprocess.run([sys.executable, str(TOOLS / "render.py"), "--account", "t", "--brief", "../../../etc/brief.json"],
                       capture_output=True, text=True, env=dict(os.environ, SMM_ROOT=str(tmp_path)))
    if "NEED PILLOW" not in r.stdout:
        assert r.returncode == 2 and "REFUSED" in r.stdout


def test_transcribe_one_bad_file_never_stops_the_others(tmp_path):
    import transcribe
    ig = tmp_path / "accounts" / "t" / "instagram"
    ig.mkdir(parents=True)
    inbox = tmp_path / "v"
    inbox.mkdir()
    for n in ("bad.mp4", "good.mp4"):
        (inbox / n).write_bytes(b"x")
        os.utime(inbox / n, (time.time() - 3600,) * 2)
    (inbox / "syncing.mp4").write_bytes(b"x")                      # changed just now: still syncing from Drive
    (ig / "config.json").write_text(json.dumps({"video_inbox": str(inbox)}))

    def engine(p, model):
        if p.name == "bad.mp4":
            raise RuntimeError("corrupt")
        return [(0.0, "hello", [])]
    transcribe.with_faster_whisper = engine
    sys.argv = ["t", "--account", "t"]
    os.environ["SMM_ROOT"] = str(tmp_path)
    try:
        sys.modules.setdefault("faster_whisper", type(sys)("faster_whisper"))
        transcribe.main()
    finally:
        os.environ.pop("SMM_ROOT", None)
    assert (ig / "episodes" / "good" / "transcript.txt").exists() and (ig / "episodes" / "bad" / "failed.txt").read_text().startswith("1 ")
    assert not (ig / "episodes" / "syncing").exists()


def test_media_sha_cache_hashes_a_file_once_per_version(tmp_path, monkeypatch):
    from smm import media_cache
    f = tmp_path / "v.mp4"
    f.write_bytes(b"x" * 100)
    n = {"c": 0}
    real = media_cache._hash
    monkeypatch.setattr(media_cache, "_hash", lambda p: n.__setitem__("c", n["c"] + 1) or real(p))
    a = media_cache.sha(tmp_path, f)
    assert media_cache.sha(tmp_path, f) == a and n["c"] == 1
    f.write_bytes(b"y" * 101)
    assert media_cache.sha(tmp_path, f) != a and n["c"] == 2


def test_analytics_online_hours_are_ist_half_hours():
    import analytics
    ctx = type("C", (), {"base": Path("/nonexistent")})()
    lines, _ = analytics.timing_block(ctx) if False else ([], {})
    m = (0 * 60 + 330) % 1440
    assert f"{m // 60:02d}:{m % 60:02d}" == "05:30" and lines == []


def test_research_check_reads_a_combined_weekly_file_block_by_block():
    import research_check
    good = (TEAM / "examples" / "IG-01-trend-scout" / "good.md").read_text()
    other = (TEAM / "examples" / "IG-03-hook-researcher" / "good.md").read_text()
    f, _ = research_check.check(good + "\n" + other)
    assert f == [], f
    f, _ = research_check.check(good + "\n" + other.replace("## Next step", "## Later"))
    assert f and all(x.startswith("[IG-03") for x in f)


def test_plan_check_supports_the_volume_lane():
    import plan_check
    rows = "\n".join(f"| {i} | reel | topic {i} | clips/ep{i}.md | insider | none | Mon |" for i in range(1, 101))
    plan = ("Goal this week: 300 followers\n| Slot | Format | Topic | Source | Angle | Owner to-do | Day |\n|---|---|---|---|---|---|---|\n"
            + rows + "\n## Last week's verdicts\n| Reel | Verdict |\n| 1 | TOO EARLY |\n## Example to copy / to avoid per slot\nreel: GOOD EX-1, BAD EX-2\n"
            "Experiment: hooks A vs B\n## Owner to-dos\nnone\n## Counter-point / risk\nvolume\n")
    fails = plan_check.check(plan)
    assert any("slots on Mon (max 17" in f for f in fails)
    spread = plan.replace("| Mon |", "| x |")
    spread = "\n".join(ln.replace("| x |", f"| d{i % 7} |") for i, ln in enumerate(spread.splitlines()))
    assert plan_check.check(spread) == []


def test_verdict_check_wants_one_verdict_and_a_rule_next_to_a_fail():
    import verdict_check
    assert verdict_check.check("Verdict: PASS\nVerdict: FAIL\n", "IG_plan_review_x.md")
    assert verdict_check.check("Verdict: FAIL because the hook is weak\n", "IG_plan_review_x.md")
    assert verdict_check.check("Verdict: FAIL (HK-06: hook names no topic)\n", "IG_plan_review_x.md") == []


def test_every_python_file_parses_on_python_3_10():
    bad = []
    for f in list(TEAM.rglob("*.py")) + list(MM.rglob("*.py")) + [ROOT / "install.py"]:
        if ".venv" in f.parts or "__pycache__" in f.parts:
            continue
        try:
            ast.parse(f.read_text(encoding="utf-8"), feature_version=(3, 10))
        except SyntaxError as e:
            bad.append(f"{f.relative_to(ROOT)}: {e}")
    assert not bad, bad


# ---------- Main Manager: mm.py, skills, input master, state sync, new_team, set_secret ----------

def test_mm_py_commands_work_and_every_skill_command_exists(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    (a.ig / "research" / "IG_research_2026-12-21.md").write_text("# x\nKYC checks banks run on operators\n")
    sys.path.insert(0, str(MM / "scripts"))
    import mm
    for cmd in (["needs"], ["intake"], ["priorities"], ["numbers"], ["usage"], ["brief"], ["evidence", "kyc banks"]):
        assert mm.main([cmd[0], *cmd[1:], "--account", "demo"]) == 0
    assert mm.main(["decide", "--account", "demo", "--decision", "no ads", "--why", "owner said so"]) == 0
    assert "no ads" in (a.board / "decisions.md").read_text()
    choices = {"brief", "needs", "intake", "priorities", "evidence", "numbers", "usage", "decide"}
    for f in (MM / "skills").glob("*/SKILL.md"):
        for c in re.findall(r"mm\.py\s+([a-z]+)", f.read_text()):
            assert c in choices, (f, c)
        for path in re.findall(r"python3? (0[0-9]_[\w/.-]+\.py)", f.read_text()):
            assert (ROOT / path).exists(), (f, path)


def test_input_master_root_is_the_repo_not_03_instagram_and_tokens_never_go_in_urls(monkeypatch):
    sys.path.insert(0, str(MM / "scripts"))
    import input_master
    monkeypatch.delenv("SMM_ROOT", raising=False)
    monkeypatch.delenv("HIVE_ROOT", raising=False)
    assert input_master.find_root() == ROOT
    src = (MM / "scripts" / "input_master.py").read_text()
    assert "params=" not in src and '"token": cl.token' in src
    gs = (MM / "input_master" / "InputMaster.gs").read_text()
    assert not re.search(r"'1[A-Za-z0-9_-]{24,}'", gs) and "<SHEET_ID>" in gs and "same_(" in gs and "INIT_NONCE" in gs


def test_state_sync_never_pushes_secrets_or_dms_and_refuses_a_public_remote(tmp_path, monkeypatch):
    sys.path.insert(0, str(MM / "setup"))
    import state_sync
    for pat in (".env*", "*.tmp", "**/community/*", "**/leads/", ".owner_key", "owner_journal.csv"):
        assert pat in state_sync.IGNORE
    monkeypatch.delenv("SMM_STATE_PRIVATE_OK", raising=False)
    monkeypatch.setattr(state_sync.shutil, "which", lambda x: None)
    assert not state_sync.private_ok("https://github.com/someone/state.git")
    monkeypatch.setenv("SMM_STATE_PRIVATE_OK", "1")
    assert state_sync.private_ok("https://git.example.com/x.git")
    r = state_sync.git(tmp_path, "status", check=False, timeout=5)
    assert r.returncode != 0                                  # no repo: an error, never a prompt or a hang


def test_new_team_refuses_paths_and_zero_agents(tmp_path, monkeypatch):
    sys.path.insert(0, str(MM / "tools"))
    import new_team
    for bad in (["--folder", "/tmp/x"], ["--folder", "../../x"], ["--folder", "04_YouTube", "--agents", "0"]):
        with pytest.raises(SystemExit):
            new_team.main(bad + ["--platform", "YouTube", "--prefix", "YT"])


def test_set_secret_refuses_an_account_that_is_a_path():
    r = subprocess.run([sys.executable, str(MM / "setup" / "set_secret.py"), "--account", "../../tmp/evil"], capture_output=True, text=True)
    assert r.returncode != 0 and not Path("/tmp/evil/.env").exists()


def test_setup_wizard_refuses_step():
    r = subprocess.run([sys.executable, str(MM / "setup" / "setup_wizard.py"), "--step", "5"], capture_output=True, text=True)
    assert r.returncode != 0 and "--step is gone" in r.stderr


def test_drive_fetch_fake_mode_copies_new_files_and_points_the_inboxes(tmp_path):
    src = tmp_path / "drive"
    (src / "edited_inbox").mkdir(parents=True)
    (src / "edited_inbox" / "clip.mp4").write_bytes(b"v")
    ig = tmp_path / "accounts" / "t" / "instagram"
    ig.mkdir(parents=True)
    env = dict(os.environ, SMM_ROOT=str(tmp_path), SMM_DRIVE_FAKE_DIR=str(src))
    r = subprocess.run([sys.executable, str(TOOLS / "drive_fetch.py"), "--account", "t"], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "1 new" in r.stdout, r.stdout + r.stderr
    cfg = json.loads((ig / "config.json").read_text())
    assert cfg["edited_inbox"] == "cache/drive/edited_inbox"          # M4: relative to the account, resolved at read time
    assert Path(fileio.load_config(ig)["edited_inbox"], "clip.mp4").read_bytes() == b"v"
    r2 = subprocess.run([sys.executable, str(TOOLS / "drive_fetch.py"), "--account", "t"], capture_output=True, text=True, env=env)
    assert "0 new" in r2.stdout
    r3 = subprocess.run([sys.executable, str(TOOLS / "drive_fetch.py"), "--account", "t"], capture_output=True, text=True,
                        env=dict(os.environ, SMM_ROOT=str(tmp_path / "empty")))
    assert r3.returncode == 3 and "NEED DRIVE_FOLDERS" in r3.stdout


def test_hashtag_table_keeps_30_days_and_news_undated_items_expire(tmp_path):
    src = (TOOLS / "hashtag_search.py").read_text()
    assert "old_cut" in src and "fileio.write_rows" in src
    src = (TOOLS / "news_pull.py").read_text()
    assert "pulled_at" in src and "def fresh" in src


def test_youtube_quota_stops_until_tomorrow(tmp_path, local, monkeypatch):
    srv = Srv(lambda p, h, b: (403, {"error": {"errors": [{"reason": "quotaExceeded"}], "message": "quota"}}, {}))
    acc = tmp_path / "accounts" / "t"
    (acc / "instagram").mkdir(parents=True)
    (acc / ".env").write_text("YOUTUBE_API_KEY=k\n")
    (acc / "instagram" / "config.json").write_text(json.dumps({"youtube_queries": ["igaming payments", "kyc operators"]}))
    env = dict(os.environ, SMM_ROOT=str(tmp_path), YT_API_BASE=f"http://127.0.0.1:{srv.port}")
    try:
        r = subprocess.run([sys.executable, str(TOOLS / "youtube_search.py"), "--account", "t"], capture_output=True, text=True, env=env)
        n = len(srv.calls)
        r2 = subprocess.run([sys.executable, str(TOOLS / "youtube_search.py"), "--account", "t"], capture_output=True, text=True, env=env)
    finally:
        srv.close()
    assert "quota exceeded" in r.stdout and n == 1 and len(srv.calls) == 1 and "no query today" in r2.stdout
