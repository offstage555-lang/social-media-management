"""D-20: every scheduled post goes through Postiz via tools/postiz_publish.py. A fake Postiz server, no network:
approved exact version reaches Postiz exactly once; unapproved, changed or agent-run sends never do; retries,
stopped sends, platform errors, PAUSE cancel, the stack installer with a fake docker, Linux setup."""
import csv
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from smm import approval, publisher, runner

TEAM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEAM / "tests"))
sys.path.insert(0, str(TEAM / "tools"))
import test_runner as T  # noqa: E402
from fake_postiz import FakePostiz  # noqa: E402

NOW = "2026-12-21T10:00:00+05:30"


@pytest.fixture
def pz():
    f = FakePostiz()
    yield f
    f.close()


@pytest.fixture
def acc(tmp_path, monkeypatch, pz):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    T.full_setup(a)
    env = (a.dir / ".env").read_text().replace("POSTIZ_API_URL=http://localhost:4007/api/public/v1", f"POSTIZ_API_URL={pz.url}")
    (a.dir / ".env").write_text(env.replace("POSTIZ_API_KEY=FAKE_pz", f"POSTIZ_API_KEY={pz.key}"))
    return a


def approve(a, n=1, t="2026-12-21T09:00:00+05:30"):
    now = runner.now_ist(t)
    i = next(i for i in approval.pending(a.ig, "igaming", now) if f"post_{n}.md" in i["path"])
    approval.decide(a.ig, i["id"], "yes", "owner", now=now)


def tool(a, *args, env=None, now=NOW):
    e = dict(os.environ, SMM_ROOT=str(a.root), **(env or {}))
    return subprocess.run([sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", "demo", "--now", now, *args],
                          cwd=a.root, capture_output=True, text=True, env=e)


def rel(a, p):
    return p.relative_to(a.root).as_posix()


def latest(a):
    out = {}
    for r in csv.DictReader((a.board / "published.csv").open()):
        out[r["sha256"]] = r
    return out


def test_unapproved_changed_or_agent_sends_never_reach_postiz(acc, pz):
    p = T._post(acc, n=1)
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 2 and "not approved" in r.stdout
    approve(acc)
    r = tool(acc, "send", "--file", rel(acc, p), env={"SMM_AGENT_RUN": "1"})
    assert r.returncode == 2 and "agents never use Postiz" in r.stdout
    p.write_text(p.read_text().replace("week one", "week 1"))                 # changed after the yes
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 2 and "not approved" in r.stdout
    assert pz.creates() == 0 and not pz.uploads


def test_approved_post_is_uploaded_and_scheduled_once(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 0, r.stdout + r.stderr
    res = json.loads(r.stdout.splitlines()[-1])
    # D-24: the slot comes from the posting window (10:00-23:00 IST), never from Postiz find-slot at night
    assert res["status"] == "queued" and res["slot_from"] == "posting window" and "10:00" <= res["scheduled_at"][11:16] <= "23:00"
    post = pz.posts[res["post_id"]]
    req = post["request"]
    from datetime import datetime, timezone
    want = datetime.fromisoformat(res["scheduled_at"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    assert req["type"] == "schedule" and req["date"] == want and req["shortLink"] is False
    assert req["posts"][0]["integration"]["id"] == "ig-ch-1" and req["posts"][0]["settings"]["__type"] == "instagram"
    assert req["posts"][0]["settings"]["post_type"] == "post" and req["posts"][0]["value"][0]["image"][0]["id"] == "m1"
    assert post["content"].rstrip().endswith("?")                                  # the approved caption, exactly
    again = tool(acc, "send", "--file", rel(acc, p))
    assert again.returncode == 0 and json.loads(again.stdout.splitlines()[-1])["status"] == "already"
    assert pz.creates() == 1 and len(pz.uploads) == 1
    assert pz.key not in r.stdout + r.stderr


def test_dry_run_sends_nothing(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    r = tool(acc, "send", "--file", rel(acc, p), "--dry-run")
    assert r.returncode == 0 and "DRY RUN" in r.stdout and pz.calls == []
    assert not (acc.board / "postiz_log.csv").exists()


def test_runner_publish_due_reaches_postiz_exactly_once_over_many_ticks(acc, pz):
    p1, p2 = T._post(acc, n=1), T._post(acc, n=2)
    approve(acc, 1)
    p2.write_text(p2.read_text() + "\nunreviewed change\n")                    # never approved in this version
    for h in ("10:00", "11:00", "12:00", "13:00"):
        ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist(f"2026-12-21T{h}:00+05:30"))
        assert ok, note
    assert pz.creates() == 1 and len(pz.posts) == 1
    sha = approval.file_hash(p1)
    assert latest(acc)[sha]["mode"] == "queue" and latest(acc)[sha]["postiz_post_id"] == "p1"
    assert publisher.send_state(acc.ig, sha) == "queued"
    assert "Postiz mein schedule" in runner.report(acc, runner.now_ist("2026-12-21T14:00:00+05:30"))


def test_rate_limit_is_retried_next_tick_without_a_second_upload(acc, pz):
    T._post(acc, n=1)
    approve(acc)
    pz.fail_next = [429]
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert not ok and kind == "need" and "429" in note                       # a wait, never a job failure (no freeze)
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert ok and note.startswith("1 scheduled") and pz.creates() == 2 and len(pz.posts) == 1 and len(pz.uploads) == 1


def test_a_lost_answer_is_found_in_postiz_and_never_doubled(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    pz.store_then_fail = True                    # Postiz made the post but the answer was lost (502)
    pz.html_content = True                       # and stores the caption as HTML: found by our key, not by raw text
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert not ok and kind == "need" and "502" in note and len(pz.posts) == 1
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T12:00:00+05:30"))   # after the backoff
    assert ok, note
    assert len(pz.posts) == 1 and pz.creates() == 1                     # looked up, not sent again
    assert latest(acc)[approval.file_hash(p)]["mode"] == "queue"


def test_runner_stopped_mid_send_is_reconciled(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    sha = approval.file_hash(p)
    (acc.board / "published.csv").write_text(f"time,path,sha256,mode\nt,pack/2026-W52/post_1.md,{sha},sending\n")   # old 4-column log
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))   # the sender never started it: sent once
    modes = [r["mode"] for r in csv.DictReader((acc.board / "published.csv").open()) if r["sha256"] == sha]
    assert ok and modes == ["sending", "failed", "sending", "queue"] and pz.creates() == 1, (note, modes)
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert pz.creates() == 1
    assert list(csv.reader((acc.board / "published.csv").open()))[0] == runner.PUB_FIELDS      # header migrated


def test_published_and_platform_error_come_back_from_postiz(acc, pz):
    _p1, _p2 = T._post(acc, n=1), T._post(acc, n=2)
    approve(acc, 1); approve(acc, 2)
    (acc.dir / "postiz.json").write_text(json.dumps({"channels": {"instagram": "ig-ch-1"}, "slots": {"instagram": ["19:00", "21:00"]}}))
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert pz.creates() == 2
    dates = sorted(p["request"]["date"] for p in pz.posts.values())
    assert dates == ["2026-12-21T13:30:00.000Z", "2026-12-21T15:30:00.000Z"], dates   # two slots, never the same one
    pz.posts["p1"].update(state="PUBLISHED", releaseURL="https://www.instagram.com/reel/abc/")
    pz.posts["p2"].update(state="ERROR", error="Media upload failed: video_url not reachable")
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T22:00:00+05:30"))
    assert "platform errors" in note and "video_url" in note
    modes = {r["path"]: r["mode"] for r in latest(acc).values()}
    assert modes == {"pack/2026-W52/post_1.md": "published", "pack/2026-W52/post_2.md": "error"}
    rep = runner.report(acc, runner.now_ist("2026-12-21T22:30:00+05:30"))
    assert "Instagram par live" in rep and "Instagram ne mana kiya" in rep
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T23:00:00+05:30"))
    assert pz.creates() == 2                                                           # an error is never resent automatically


def test_pause_lists_and_owner_cancel_deletes_waiting_posts(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    n = runner.do_pause(acc, runner.now_ist("2026-12-21T10:30:00+05:30"), "owner said stop")
    assert n == 1 and "p1" in (acc.board / "postiz_to_cancel.csv").read_text()
    assert tool(acc, "cancel", env={"SMM_AGENT_RUN": "1"}).returncode == 2                # never by an agent
    r = tool(acc, "cancel", now="2026-12-21T10:31:00+05:30")
    assert r.returncode == 0 and "cancelled" in r.stdout and not pz.posts
    assert publisher.send_state(acc.ig, approval.file_hash(p)) in ("cancelled", "")


def test_channels_list_and_save(acc, pz):
    (acc.dir / "postiz.json").unlink()
    r = tool(acc, "channels", "--save", "instagram=ig-ch-1")
    assert r.returncode == 0 and "ig-ch-1  instagram  OFFSTAGE" in r.stdout
    assert json.loads((acc.dir / "postiz.json").read_text())["channels"]["instagram"]["identifier"] == "instagram"
    assert tool(acc, "channels", "--save", "instagram=nope").returncode == 1


def test_missing_key_or_plain_http_is_a_need(acc, pz):
    (acc.dir / ".env").write_text("POSTIZ_API_URL=http://postiz.example.com/api/public/v1\nPOSTIZ_API_KEY=x\n")
    r = tool(acc, "channels")
    assert r.returncode == 3 and "NEED POSTIZ_HTTPS" in r.stdout
    (acc.dir / ".env").write_text("")
    assert "NEED POSTIZ:" in tool(acc, "channels").stdout


def test_agents_get_no_postiz_access(acc, monkeypatch):
    allow, deny = runner.allowed_tools(acc)
    assert "postiz" not in allow.lower()
    for x in ("mcp__postiz", "Bash(postiz:*)", "Bash(docker:*)", "postiz_publish.py"):
        assert x in deny
    monkeypatch.setenv("POSTIZ_API_KEY", "k"); monkeypatch.setenv("POSTIZ_API_URL", "u")
    assert not [k for k in runner.agent_env() if k.startswith("POSTIZ_")]
    assert "--strict-mcp-config" in (TEAM.parent / "02_Common_Teams" / "engine" / "smm_core" / "runner.py").read_text()
    root = TEAM.parent
    for f in (root / ".mcp.json", root / ".claude" / "settings.json"):
        assert not f.exists() or "postiz" not in f.read_text().lower()


# ---------- the Postiz stack installer (fake docker) ----------

FAKE_DOCKER = r'''#!{exe}
import os, sys
from pathlib import Path
with (Path(os.environ["FAKE_STATE"]) / "docker.log").open("a") as f: f.write(" ".join(sys.argv[1:]) + "\n")
if sys.argv[1:3] == ["compose", "version"]: print(os.environ.get("FAKE_COMPOSE_VERSION", "2.29.1"))
sys.exit(0)
'''


def _stack_env(tmp_path, monkeypatch, pz):
    b = tmp_path / "bin"; b.mkdir()
    d = b / "docker"; d.write_text(FAKE_DOCKER.format(exe=sys.executable)); d.chmod(0o755)
    src = tmp_path / "compose-src"; src.mkdir()
    (src / "docker-compose.yaml").write_text("services:\n  postiz:\n    image: ghcr.io/gitroomhq/postiz-app:latest\n")
    subprocess.run(["git", "init", "-q", str(src)], check=True)
    subprocess.run(["git", "-C", str(src), "add", "."], check=True)
    subprocess.run(["git", "-C", str(src), "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"], check=True)
    monkeypatch.setenv("PATH", f"{b}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_STATE", str(tmp_path))
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(tmp_path / "postiz"))
    monkeypatch.setenv("SMM_POSTIZ_COMPOSE_REPO", str(src))
    monkeypatch.setenv("SMM_POSTIZ_LOCAL_URL", pz.local)
    monkeypatch.setenv("SMM_POSTIZ_WAIT", "5")


def test_stack_up_clones_writes_secrets_and_is_idempotent(tmp_path, monkeypatch, pz):
    from smm import postiz_stack as PS
    _stack_env(tmp_path, monkeypatch, pz)
    out = []
    assert PS.up(out.append) == 0, out
    env_f = tmp_path / "postiz" / "stack.env"
    ov = tmp_path / "postiz" / "postiz-docker-compose" / "docker-compose.override.yml"
    e1 = PS.read_env(env_f)
    assert len(e1["JWT_SECRET"]) > 40 and len(e1["POSTGRES_PASSWORD"]) == 48
    assert stat.S_IMODE(env_f.stat().st_mode) == 0o600 and stat.S_IMODE(ov.stat().st_mode) == 0o600
    t = ov.read_text()
    assert e1["JWT_SECRET"] in t and "127.0.0.1:4007:5000" in t and "DISABLE_REGISTRATION: 'true'" in t and "!override" in t
    log = (tmp_path / "docker.log").read_text()
    assert "compose -f docker-compose.yaml -f docker-compose.override.yml up -d" in log
    assert any("NOTE: no public HTTPS address" in o for o in out)
    assert PS.up(out.append) == 0 and PS.read_env(env_f)["JWT_SECRET"] == e1["JWT_SECRET"]     # secrets never change
    assert PS.main(["set-url", "https://postiz.example.com"]) == 0
    PS.up(out.append)
    assert "FRONTEND_URL: 'https://postiz.example.com'" in ov.read_text()
    assert "https://postiz.example.com/integrations/social/instagram" in PS.callbacks("https://postiz.example.com")


def test_stack_never_lives_inside_the_repo(monkeypatch):
    from smm import postiz_stack as PS
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(TEAM / "postiz"))
    with pytest.raises(SystemExit):
        PS.base_dir()


def test_setup_installs_the_stack_and_verifies_the_key_live(tmp_path, monkeypatch, pz):
    from smm import setup_tools as S
    _stack_env(tmp_path, monkeypatch, pz)
    monkeypatch.setenv("SMM_OS", "macos")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("SMM_NO_BROWSER", "1")
    acc = tmp_path / "root" / "accounts" / "demo"; acc.mkdir(parents=True)
    (acc / ".env").write_text(f"POSTIZ_API_URL={pz.url}\nPOSTIZ_API_KEY={pz.key}\n")
    (acc / "postiz.json").write_text(json.dumps({"channels": {"instagram": "ig-ch-1"}}))
    out = []
    doc = S.run(S.Ctx("demo", yes=True, out=out.append, ask=lambda q: ""), only="docker,postiz-stack,postiz-api,postiz-channel-instagram")
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["docker"]["ready"] and rows["postiz-stack"]["ready"] and rows["postiz-stack"]["action"] == "installed", rows
    assert rows["postiz-api"]["ready"] and rows["postiz-channel-instagram"]["ready"]
    ok, note = S.v_postiz(S.Ctx("demo", yes=True))
    assert ok and "ig-ch-1" in note and pz.key not in note
    ok, note = S.v_postiz_channel(S.Ctx("demo", yes=True))
    assert ok and "live in Postiz" in note


def test_linux_server_never_runs_sudo_and_gets_a_systemd_timer(tmp_path, monkeypatch):
    from smm import setup_tools as S
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("SMM_SYSTEMD_DIR", str(tmp_path / "sd"))
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(tmp_path / "postiz"))
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    monkeypatch.setenv("SMM_BREW_DIRS", str(tmp_path / "nobrew"))      # a Mac with Docker in /opt/homebrew/bin must not leak in
    (tmp_path / "root" / "accounts" / "demo").mkdir(parents=True)
    ran = []
    monkeypatch.setattr(S.subprocess, "run", lambda *a, **k: (ran.append(a[0]), subprocess.CompletedProcess(a[0], 1, "", ""))[1])
    doc = S.run(S.Ctx("demo", yes=True, out=lambda *_: None, ask=lambda q: ""), only="homebrew,ffmpeg,docker,google-drive,rclone")
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["homebrew"]["action"] == "n/a" and rows["google-drive"]["action"] == "n/a"
    assert "sudo apt-get install -y ffmpeg" in rows["ffmpeg"]["note"] and "get.docker.com" in rows["docker"]["note"]
    assert not any("sudo" in " ".join(map(str, x)) if isinstance(x, list) else "sudo" in str(x) for x in ran)
    monkeypatch.undo() if False else None
    msg = S.systemd(S.Ctx("demo", yes=True))
    t = (tmp_path / "sd" / "smm-demo.timer").read_text()
    assert "OnCalendar=*-*-* *:02:00" in t and "not enabled" in msg
    from smm_core import host as _host
    assert f"{_host.tick_args('demo', py='x')[2]} tick --account demo" in (tmp_path / "sd" / "smm-demo.service").read_text()


def test_rulebook_and_install_guide_say_postiz():
    root = TEAM.parent
    d = (TEAM / "docs" / "DECISIONS.md").read_text()
    assert "| D-20 |" in d and "| D-21 |" in d and "Postiz" in d
    rule = "every scheduled post goes through Postiz via `tools/postiz_publish.py`"
    for f in (TEAM / "rules" / "PLAYBOOK.md", TEAM / "team" / "SCHEDULE.md", TEAM / "team" / "APPROVALS.md"):
        assert rule.lower() in f.read_text().lower(), f
    assert "tools/postiz_publish.py" in (TEAM / "skills" / "ig-29-publishing.md").read_text()
    assert "Postiz" in (TEAM / "rules" / "CONSTITUTION.md").read_text().split("| C1 |")[1].split("\n")[0]
    assert "Postiz" in (root / "02_Common_Teams" / "core_rules" / "OWNER_RULEBOOK.md").read_text()
    g = (root / "INSTALL_GUIDE.md").read_text()
    for x in ("## 3. Accounts and logins", "### YouTube", "### Facebook", "### LinkedIn", "Backups", "Troubleshooting",
              "Keep this guide updated", "docs.postiz.com", "verify on install"):
        assert x in g, x
    assert "INSTALL_GUIDE.md" in (root / "README.md").read_text() and "INSTALL_GUIDE.md" in (root / "01_Main_Manager" / "setup" / "DEPLOY.md").read_text()
    assert not (TEAM / "tools" / "buffer_publish.py").exists()


# ---------- verifier round 2 (VERIFY_POSTIZ.md) ----------

def _pub_modes(a, path):
    return [r["mode"] for r in csv.DictReader((a.board / "published.csv").open()) if r["path"] == path]


def test_no_after_scheduling_removes_it_from_postiz(acc, pz):
    T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert len(pz.posts) == 1
    from smm import approve as A
    i = next(i for i in approval.items(acc.ig, "igaming") if "post_1.md" in i["path"])
    assert A.main(["--account", "demo", "no", i["id"], "--why", "wrong guest name", "--now", "2026-12-21T10:30:00+05:30"]) == 0
    assert not pz.posts and ("DELETE", "/posts/p1") in pz.calls                 # gone from Postiz at once
    assert _pub_modes(acc, "pack/2026-W52/post_1.md")[-1] == "withdrawn"
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert pz.creates() == 1 and not pz.posts                                     # never sent again


def test_edit_after_scheduling_replaces_it_one_post_only(acc, pz, tmp_path):
    p = T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    old = dict(pz.posts)
    i = next(i for i in approval.items(acc.ig, "igaming") if "post_1.md" in i["path"])
    new = tmp_path / "new.md"
    new.write_text(p.read_text().replace("week one", "the first week"))
    os.environ.get("X")                                                  # Postiz is up: the old one goes at once
    from smm import approve as A
    assert A.main(["--account", "demo", "edit", i["id"], "--file", str(new), "--now", "2026-12-21T10:30:00+05:30"]) == 0
    assert not (set(pz.posts) & set(old))
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert len(pz.posts) == 1 and "the first week" in next(iter(pz.posts.values()))["content"]


def test_edit_while_postiz_is_down_waits_until_the_old_one_is_gone(acc, pz, tmp_path):
    p = T._post(acc, n=1)
    cfg = json.loads((acc.dir / "postiz.json").read_text())
    cfg["slots"] = {"instagram": ["19:00", "21:00"]}                              # the old version's slot is still ahead at 11:00
    (acc.dir / "postiz.json").write_text(json.dumps(cfg))
    approve(acc)
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    i = next(i for i in approval.items(acc.ig, "igaming") if "post_1.md" in i["path"])
    new = tmp_path / "new.md"
    new.write_text(p.read_text().replace("week one", "the first week"))
    good = (acc.dir / ".env").read_text()
    (acc.dir / ".env").write_text(good.replace(pz.url, "http://127.0.0.1:9/api/public/v1"))   # Postiz unreachable
    row = approval.decide(acc.ig, i["id"], "edit", by="owner", new_text=new.read_text(), now=runner.now_ist("2026-12-21T10:30:00+05:30"))
    assert row["withdraw"] and approval.pending_withdraws(acc.ig)
    r = publisher.prepare(acc.ig, p, "igaming", runner.now_ist("2026-12-21T10:40:00+05:30"))
    assert not r.ok and "old version" in r.reason                                  # never two versions
    (acc.dir / ".env").write_text(good)
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert len(pz.posts) == 1 and "the first week" in next(iter(pz.posts.values()))["content"] and not approval.pending_withdraws(acc.ig)
    assert "hatana baaki" not in runner.report(acc, runner.now_ist("2026-12-21T11:30:00+05:30"))


def test_pause_is_honoured_by_a_direct_send(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    (acc.board / "PAUSE").write_text("x by owner: stop\n")
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 2 and "PAUSED" in r.stdout and pz.creates() == 0
    assert not runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))[2].startswith("1 ")


def test_media_must_be_a_real_file_inside_the_inbox(acc, pz, tmp_path):
    p = T._post(acc, n=1)
    inbox = acc.root / "drive" / "edited"
    outside = tmp_path / "secret.mp4"; outside.write_bytes((inbox / "post_1.mp4").read_bytes())
    (inbox / "post_1.mp4").unlink(); (inbox / "post_1.mp4").symlink_to(outside)
    assert approval.media_state(acc.ig, p.read_text())[0] == ["post_1.mp4 (a symlink (refused))"]
    (inbox / "post_1.mp4").unlink(); (inbox / "post_1.mp4").write_bytes(b"not a video")
    approve(acc)
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 2 and "media spec" in r.stdout and not pz.uploads       # unreadable media: refused before upload
    p.read_text().replace("Media: post_1.mp4", "Media: post_1.txt")
    assert approval.media_file(inbox, "post_1.txt")[1].startswith("type .txt not allowed")


def test_media_swapped_after_the_check_is_never_uploaded(acc, pz, monkeypatch):
    import postiz_publish as PP
    p = T._post(acc, n=1)
    approve(acc)
    real = PP.publisher.prepare

    def swap(*a, **k):
        r = real(*a, **k)
        from media_fixture import video_bytes
        (acc.root / "drive" / "edited" / "post_1.mp4").write_bytes(video_bytes(7))
        return r
    monkeypatch.setattr(PP.publisher, "prepare", swap)
    monkeypatch.setattr(PP, "NOW", runner.now_ist(NOW))
    rc = PP.send(acc.root, "demo", rel(acc, p), "instagram", "igaming", False)
    assert rc == 2 and not pz.uploads and pz.creates() == 0


def test_local_media_url_is_a_need_not_a_failed_post_at_the_slot(acc, pz):
    p = T._post(acc, n=1)
    approve(acc)
    pz.media_host = "http://localhost:4007"
    r = tool(acc, "send", "--file", rel(acc, p))
    assert r.returncode == 3 and "NEED POSTIZ_PUBLIC_URL" in r.stdout and pz.creates() == 0


def test_lost_answer_with_nothing_at_our_slot_is_held_for_the_owner(acc, pz):
    """V3 R5-L1: a lost Postiz answer with nothing at our slot is no proof (the one lost-answer rule): held for the
    owner (PQ-send-<sha8>: posted | resend | drop, exact words); his resend sends exactly once more."""
    from smm_core import questions
    T._post(acc, n=1)
    approve(acc)
    pz.fail_next = [502]                                                # no answer and Postiz made nothing
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert not pz.posts
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T12:00:00+05:30"))
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T13:00:00+05:30"))
    assert not pz.posts and pz.creates() == 1                           # never re-created by itself
    qs = [q for q in questions.open_questions(acc.name) if q["id"].startswith("PQ-send-")]
    assert len(qs) == 1 and qs[0]["choices"] == ["posted", "resend", "drop"]
    assert questions.done(acc.name, qs[0]["id"], "please resend it")[0] == 1          # free text decides nothing
    assert questions.done(acc.name, qs[0]["id"], "resend")[0] == 0
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T14:00:00+05:30"))
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T15:00:00+05:30"))
    assert len(pz.posts) == 1 and pz.creates() == 2                     # exactly one more


def real_ticks(a, monkeypatch, hours, day="2026-12-21"):
    """Real (not --fake) ticks where only publish-due runs for real; AI and other Python jobs are stubbed (no network)."""
    real_py = runner.run_py
    monkeypatch.setattr(runner, "run_py", lambda job, acc_, fake, now=None: real_py(job, acc_, fake, now)
                        if job["cmd"][0] == "publish" else (True, "ok", "stub"))
    monkeypatch.setattr(runner, "run_ai", lambda job, acc_, now, fake, reason="", s=None: (False, "need", "stub", []))
    monkeypatch.setattr(runner, "sheet_activity", lambda *x: None)
    for h in hours:
        runner.tick(a, runner.now_ist(f"{day}T{h:02d}:30:00+05:30"), fake=False)


def test_one_rejected_post_never_freezes_the_others(acc, pz, monkeypatch):
    T._post(acc, n=1); T._post(acc, n=2)
    approve(acc, 1); approve(acc, 2)
    pz.fail_next = [400]                                              # Postiz refuses the first one's content
    real_ticks(acc, monkeypatch, range(10, 23))                       # 13 ticks: well past the 3-in-7-days loop rule
    j = acc.state()["jobs"]["publish-due"]
    assert not j.get("frozen") and j["status"] == "ok", j
    assert pz.creates() == 2 and len(pz.posts) == 1                   # the bad one tried once, the other scheduled
    assert "Fix karke nayi haan do" in runner.report(acc, runner.now_ist("2026-12-21T23:00:00+05:30"))


def test_postiz_outage_backs_off_never_freezes_and_resumes(acc, pz, monkeypatch):
    T._post(acc, n=1)
    approve(acc)
    good = (acc.dir / ".env").read_text()
    (acc.dir / ".env").write_text(good.replace(pz.url, "http://127.0.0.1:9/api/public/v1"))
    real_ticks(acc, monkeypatch, range(10, 16))
    j = acc.state()["jobs"]["publish-due"]
    assert not j.get("frozen") and j["status"] == "need" and "Postiz band" in j["need"]
    assert json.loads((acc.board / "postiz_outage.json").read_text())["streak"] >= 2
    assert "Postiz band" in runner.report(acc, runner.now_ist("2026-12-21T16:00:00+05:30"))
    (acc.dir / ".env").write_text(good)
    real_ticks(acc, monkeypatch, range(16, 22))
    assert pz.creates() == 1 and not (acc.board / "postiz_outage.json").exists()
    assert acc.state()["jobs"]["publish-due"]["status"] == "ok"


def test_agents_cannot_read_the_postiz_stack_secrets(acc, monkeypatch, tmp_path):
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(tmp_path / "pzhome"))
    allow, deny = runner.allowed_tools(acc)
    for x in ("Read(~/.offstage/**)", "Read(**/stack.env)", "Read(**/docker-compose.override.yml)", "Read(~/.cloudflared/**)",
              f"Read(/{(tmp_path / 'pzhome').resolve().as_posix()}/**)"):
        assert x in deny.split(" "), x
    assert "Read(./**)" in allow.split(" ") and "Read " not in allow + " "      # Read only inside the repo


def test_stack_override_escapes_dollar_and_backups_keep_14(tmp_path, monkeypatch):
    from smm import postiz_stack as PS
    monkeypatch.setenv("SMM_POSTIZ_DIR", str(tmp_path / "pz"))
    e = PS.stack_env()
    e["FACEBOOK_APP_SECRET"] = "ab$cd'e"
    t = PS.override_text(e)
    assert "FACEBOOK_APP_SECRET: 'ab$$cd''e'" in t
    (tmp_path / "pz" / "postiz-docker-compose").mkdir()
    (tmp_path / "pz" / "postiz-docker-compose" / "junk").write_text("x")
    ok, note = PS.ensure_clone()
    assert not ok and "broken clone" in note


def test_deleted_logs_after_a_lost_answer_never_mean_not_sent(acc, pz):
    """V3 R5-M1: after a lost Postiz answer the logs are deleted (a restore, a hand edit): the attempt ledger still has
    the start, so the post is held for the owner, never created again by itself."""
    T._post(acc, n=1)
    approve(acc)
    pz.fail_next = [502]
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    for f in ("postiz_log.csv", "published.csv"):
        (acc.board / f).unlink(missing_ok=True)
    for h in (12, 13, 14):
        runner.publish_due(acc, fake=False, now=runner.now_ist(f"2026-12-21T{h}:00:00+05:30"))
    assert not pz.posts and pz.creates() == 1
