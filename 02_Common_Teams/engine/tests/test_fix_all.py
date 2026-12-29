"""Regressions for the fix-all pass of 29 Dec 2026 (/tmp/FIX_ALL.md): combined pack id (D-32), owner questions routed by
CUE, the sleep guard (D-31), the sheet export, the fake reviewer, Hinglish-free English text."""
import json
import re

from conftest import REPO, write_profile

from smm_core import cue


class R:
    def __init__(self, out="", rc=0):
        self.stdout, self.stderr, self.returncode = out, "", rc


def _two(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}},
                  approval_mode="pack", timezone="Europe/Berlin")


def _teams(state):
    """A fake of both teams' smm.approve: state = {platform: [(item id, sha, media)]}, pack ids digest the items."""
    calls = []

    def fake(p, module, args, extra_env=None, timeout=3600):
        calls.append((p.id, module, list(args)))
        its = state.get(p.id, [])
        if module == "smm_core.questions":
            return R(json.dumps(state.get("questions", {}).get(p.id, [])))
        if args[2] == "list" and "--pack" in args:
            if not its:
                return R("Pack 2027-01-05: no ready post waiting.\n")
            h = format(abs(hash(tuple(its))) % 16 ** 8, "08x")
            lines = [f"Pack PK-2027-01-05-{h} ({len(its)} post(s), 2027-01-05). The owner's one yes covers exactly these versions:"]
            lines += [f"  {i}  title  sha256:{s}  media:{m}" for i, s, m in its]
            return R("\n".join(lines) + "\n")
        if args[2] == "list":
            return R("".join(f"{i}  post    t (2027-W01 2027-01-05 #1)  sha256:{s}  waiting since x  pack:2027-01-05\n" for i, s, _ in its))
        if args[2] == "yes":
            return R("APPROVED")
        return R("", 1)
    return fake, calls


def test_combined_pack_has_one_id_over_every_teams_pack_and_media(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)
    state = {"instagram": [("P-aaaaaaaaaaaa", "111111111111", "aaaa0001")], "youtube": [("P-bbbbbbbbbbbb", "222222222222", "bbbb0001")]}
    fake, calls = _teams(state)
    monkeypatch.setattr(cue, "_run", fake)
    out = cue.approvals("a", "2027-01-05T09:00:00+01:00")
    cid = re.search(r"yes (CPK-2027-01-05-[0-9a-f]{12})", out).group(1)
    assert out.count("CPK-") == 1
    # the same list gives the same id; swapped media on one team = a new id
    assert re.search(r"yes (CPK-\S+)", cue.approvals("a", "2027-01-05T09:00:00+01:00")).group(1) == cid
    state["youtube"] = [("P-bbbbbbbbbbbb", "222222222222", "bbbb0002")]
    cid2 = re.search(r"yes (CPK-\S+)", cue.approvals("a", "2027-01-05T09:00:00+01:00")).group(1)
    assert cid2 != cid
    # the old id is refused (nothing recorded), the new one records each team's pack in its own ledger
    rc, msg = cue.decide("a", "yes", cid, now="2027-01-05T09:05:00+01:00")
    assert rc == 1 and "REFUSED" in msg and cid2 in msg
    assert not [c for c in calls if c[2][2:3] == ["yes"]]
    rc, msg = cue.decide("a", "yes", cid2, now="2027-01-05T09:05:00+01:00")
    assert rc == 0, msg
    yes = sorted((c[0], c[2][3:5][0]) for c in calls if c[2][2:3] == ["yes"])
    assert yes == [("instagram", "--pack"), ("youtube", "--pack")]
    log = (tmp_path / "accounts" / "a" / "board" / "cue_packs.csv").read_text()
    assert f"{cid2},yes," in log and f"{cid},refused," in log and "youtube/P-bbbbbbbbbbbb:222222222222:bbbb0002" in log


def test_a_combined_id_is_only_for_one_yes(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)
    fake, _ = _teams({"instagram": [("P-aaaaaaaaaaaa", "111111111111", "x")]})
    monkeypatch.setattr(cue, "_run", fake)
    assert cue.decide("a", "no", "CPK-2027-01-05-000000000000", why="no")[0] == 2
    assert cue.decide("a", "yes", "CPK-2027-01-05-000000000000")[0] == 1          # nothing like it waiting


def test_cue_done_routes_a_question_to_the_team_that_asked_it(tmp_path, monkeypatch):
    _two(tmp_path, monkeypatch)
    state = {"questions": {"youtube": [{"id": "GQ-1234abcd", "text": "Which year did she found it?", "about": "guest jane"}]}}
    fake, calls = _teams(state)
    monkeypatch.setattr(cue, "_run", fake)
    assert "GQ-1234abcd" in cue.approvals("a")                               # answered in the same approval chat
    rc, out = cue.done("a", "GQ-1234abcd", "2019")
    sent = [c for c in calls if c[1] == "smm_core.questions" and "done" in c[2]]
    assert sent and sent[0][0] == "youtube" and sent[0][2][-2:] == ["--answer", "2019"]
    assert cue.done("a", "GQ-ffffffff")[0] == 1


# ---------- D-31 sleep guard ----------

def test_keep_awake_commands_per_os():
    from smm_core import sleep_guard as G
    have = lambda n: "/usr/bin/" + n                                             # noqa: E731
    assert G.inhibit_argv("macos", 3600, have) == ["caffeinate", "-i", "-t", "3600"]
    lin = G.inhibit_argv("linux", 3600, have)
    assert lin[0] == "systemd-inhibit" and "--what=sleep:idle" in lin and lin[-2:] == ["sleep", "3600"]
    win = G.inhibit_argv("windows", 3600, have)
    assert "SetThreadExecutionState" in win[2] and str(0x80000001) in win[2] and win[-1] == "3600"
    assert G.inhibit_argv("macos", 10, lambda n: None) is None


def test_awake_through_the_window_and_every_queued_slot(tmp_path, monkeypatch):
    from datetime import datetime, timedelta, timezone
    from smm_core import profile, sleep_guard as G
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    monkeypatch.setenv("SMM_SLEEP_GUARD_FAKE", "1")
    d = write_profile(tmp_path / "accounts" / "a", timezone="UTC", posting_window="10:00-20:00")
    prof = profile.activate(d)
    night = datetime(2027, 1, 5, 2, 0, tzinfo=timezone.utc)
    assert G.needed_until(prof, night) is None                                   # outside the window: may sleep
    noon = night.replace(hour=12)
    assert G.needed_until(prof, noon) == noon + G.RENEW
    late = noon.replace(hour=19, minute=50)
    assert G.needed_until(prof, late) == late.replace(hour=20, minute=10)       # the window's end + AFTER_SLOT
    slot = night + timedelta(hours=1)
    assert G.needed_until(prof, night, [slot]) == slot + G.AFTER_SLOT          # a queued slot keeps it awake at night too
    pids = []
    spawn = lambda argv: pids.append(argv) or 100 + len(pids)                   # noqa: E731
    st = G.ensure_awake(d, noon, [], prof, spawn=spawn, os_name="linux", which=lambda n: n)
    assert st["supported"] and st["pid"] == 101 and len(pids) == 1
    assert G.ensure_awake(d, noon + timedelta(minutes=5), [], prof, spawn=spawn, os_name="linux", which=lambda n: n)["pid"] == 101
    st = G.ensure_awake(d, noon + timedelta(minutes=5), [noon + timedelta(hours=3)], prof, spawn=spawn, os_name="linux", which=lambda n: n)
    assert st["pid"] == 102 and G.fileio.parse_time(st["until"]) == noon + timedelta(hours=3) + G.AFTER_SLOT
    assert G.hold_reason(d, noon + timedelta(hours=2), noon, prof) == ""        # inside the live keep-awake: goes
    assert G.hold_reason(d, noon + timedelta(hours=5), noon, prof)              # beyond it: held (fails closed, VERIFY_FIX S1)
    off = dict(prof, sleep_guard={"keep_awake": False})
    assert G.hold_reason(d, noon + timedelta(hours=5), noon, off) and G.hold_reason(d, noon + timedelta(minutes=60), noon, off) == ""
    assert G.hold_reason(d, noon + timedelta(hours=5), noon, dict(prof, sleep_guard={"keep_awake": False, "hold_handoff": False})) == ""


def test_pre_sleep_runs_every_teams_postiz_hold_and_hook_files_per_os(tmp_path, monkeypatch):
    from smm_core import sleep_guard as G
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    _two(tmp_path, monkeypatch)
    ran = []
    out = G.pre_sleep("a", tmp_path, run=lambda cmd, **kw: ran.append((kw["env"]["SMM_PLATFORM"], cmd[-3:])) or R("held x"))
    assert ran == [("instagram", ["hold", "--platform", "instagram"]), ("youtube", ["hold", "--platform", "youtube"])]
    assert out[0].startswith("[Instagram] held") and (tmp_path / "accounts" / "a" / "board" / "pre_sleep.json").exists()
    mac = G.hook_files("a", "macos", "/v/python", tmp_path)["sleep.sh"]
    assert "sleep_guard pre-sleep --account a" in mac and "sleepwatcher" in mac
    unit = G.hook_files("a", "linux", "/v/python", tmp_path)["smm-presleep-a.service"]
    assert "Before=sleep.target" in unit and "WantedBy=sleep.target" in unit
    xml = G.hook_files("a", "windows", "C:/v/python.exe", tmp_path)["smm_presleep_a.xml"]
    assert "EventID=42" in xml and "Kernel-Power" in xml and "pre-sleep --account a" in xml


# ---------- Input Master sheet: onboarding and later updates from a sheet export, never re-asked ----------

def _export(path, rows):
    import csv
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["Section", "Field", "Your answer"])
        w.writeheader()
        for (sec, field), ans in rows.items():
            w.writerow({"Section": sec, "Field": field, "Your answer": ans})


SHEET = {("0. Account profile", "Brand name"): "Sheetcast", ("0. Account profile", "Platforms we run"): "instagram, youtube",
         ("0. Account profile", "Hosts (name | keywords | hashtags)"): "Sam Lee | Sam Lee, Sam | #SamLee",
         ("0. Account profile", "Niche (one line)"): "B2B podcast about logistics",
         ("0. Account profile", "Niche rules pack"): "default", ("0. Account profile", "Audience regions"): "Europe",
         ("0. Account profile", "Owner language"): "en", ("0. Account profile", "Language"): "English",
         ("0. Account profile", "Timezone"): "Europe/Berlin", ("0. Account profile", "Posting window"): "09:00-21:00",
         ("0. Account profile", "Posts per day"): "4", ("0. Account profile", "Approval mode"): "pack",
         ("0. Platform: youtube", "Playlists"): "Episodes=PLsheetepisodes01", ("0. Account profile", "API key"): "",
         ("0. Platform: instagram", "Instagram competitors"): "@a, @b, @c"}


def test_onboarding_and_updates_from_a_sheet_export_and_sheet_answers_are_never_asked(tmp_path, monkeypatch, capsys):
    import json
    import subprocess
    import sys
    from smm_core import onboard
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    bank = {q["id"]: q for q in onboard.bank()}
    sheet = dict(SHEET)
    # field names in the export follow the question bank (the sheet rows InputMaster.gs writes)
    names = {q["sheet"]["field"]: q["id"] for q in bank.values()}
    for (_sec, field) in list(sheet):
        assert field in names or field == "API key", field
    exp = tmp_path / "brief.csv"
    _export(exp, sheet)
    d = tmp_path / "accounts" / "s"
    assert onboard.main(["--account", "s", "--sheet-file", str(exp), "--status"]) == 0
    cfg = json.loads((d / "config.json").read_text())
    assert cfg["brand_name"] == "Sheetcast" and cfg["posting_window"] == "09:00-21:00"
    assert cfg["platforms"]["youtube"]["playlists"] == {"Episodes": "PLsheetepisodes01"}
    asked = set()
    for _ in range(40):                                  # the chat loop: --next, then his answer, until DONE
        capsys.readouterr()
        onboard.main(["--account", "s", "--next", "--json"])
        out = capsys.readouterr().out.strip().splitlines()[-1]
        nxt = json.loads(out)
        if nxt.get("done"):
            break
        assert nxt["id"] not in asked and bank[nxt["id"]]["sheet"]["field"] not in {f for _, f in sheet}, nxt
        asked.add(nxt["id"])
        val = {"handle": "@sheetcast", "list": "none", "text": "x"}.get(bank[nxt["id"]]["type"], "")
        if nxt["id"] == "ig_account_type":
            val = "Business"
        if nxt["id"] == "goal_90d":
            val = "500 subscribers"
        onboard.main(["--account", "s", "--answer", f"{nxt['id']}={val}"])
    assert nxt.get("done") and asked                     # only what the sheet did not answer was asked, each once
    # an answer given in chat stands when the sheet first shows another value; a later change in the sheet is an update
    onboard.main(["--account", "s", "--answer", "posts_per_day=6"])
    sheet[("0. Account profile", "Posts per day")] = "4"
    _export(exp, sheet)
    onboard.main(["--account", "s", "--sheet-file", str(exp), "--status"])
    assert json.loads((d / "config.json").read_text())["posts_per_day"] == 6
    sheet[("0. Account profile", "Posting window")] = "08:00-20:00"
    sheet[("0. Account profile", "Posts per day")] = "8"
    _export(exp, sheet)
    capsys.readouterr()
    onboard.main(["--account", "s", "--sheet-file", str(exp), "--next"])
    out = capsys.readouterr().out
    cfg = json.loads((d / "config.json").read_text())
    assert cfg["posting_window"] == "08:00-20:00" and cfg["posts_per_day"] == 8 and "updated from the Input Master sheet" in out
    assert "DONE" in out and "08:00-20:00" in (d / "PROFILE.md").read_text()
    # the same through input_master.py (JSON export, the shape of the web app's read)
    j = tmp_path / "brief.json"
    j.write_text(json.dumps({"Account Brief": [{"Section": s_, "Field": f, "Your answer": v} for (s_, f), v in sheet.items()],
                             "Strategy": [{"Topic": "t", "Current decision": "weekly"}]}))
    r = subprocess.run([sys.executable, str(onboard.BANK.parents[2] / "01_Main_Manager" / "scripts" / "input_master.py"),
                        "--root", str(tmp_path), "--account", "s", "import", "--file", str(j)], capture_output=True, text=True)
    assert r.returncode == 0 and "Account Brief" in r.stdout, r.stderr
    cache = json.loads((d / "cache" / "input_master.json").read_text())
    assert cache["source"] == "file:brief.json" and cache["Strategy"]


def test_a_secret_in_a_sheet_export_is_dropped(tmp_path):
    from smm_core import onboard
    d = tmp_path / "accounts" / "s"
    d.mkdir(parents=True)
    exp = tmp_path / "b.csv"
    _export(exp, {("0. Account profile", "Brand name"): "sk-abcdefghijklmnopqrstuvwxyz"})
    onboard.import_sheet_export(d, exp)
    assert onboard.sheet_answers(d) == {}


# ---------- LOW items and the architecture sweep ----------

def test_skills_lock_never_leaves_stars_or_last_commit_blank():
    import json
    lock = json.loads((REPO / "02_Common_Teams" / "third_party" / "skills.lock.json").read_text())
    entries = list(lock["groups"].values()) + list(lock["npm"].values()) + list(lock["not_added"])
    for e in entries:
        assert str(e.get("stars", "")).strip() and str(e.get("last_commit", "")).strip(), e.get("repo") or e.get("name")
        assert e["stars"] not in ("n", "n/r") and (e["last_commit"] == "unknown" or re.fullmatch(r"20\d\d-\d\d-\d\d", e["last_commit"]))


def test_the_platform_template_has_the_youtube_teams_layout_and_new_team_fills_it(tmp_path):
    import shutil
    import subprocess
    import sys
    tpl, yt = REPO / "02_Common_Teams" / "platform_template", REPO / "04_YouTube"
    for rel in ("CLAUDE.md", "CHANGELOG.md", "pyproject.toml", ".gitignore", "platform.json", "accounts/_template/.env.example",
                "accounts/_template/PROFILE.md", "rules/CONSTITUTION.md", "rules/PLATFORM_FACTS.md", "rules/PLAYBOOK.md",
                "team/jobs.json", "team/roster.json", "team/tools.json", "team/src/roster_src.py", "tools/_common.py",
                "tools/postiz_publish.py", "workflows/WEEKLY_CYCLE.md", "templates/knowledge/README.md", "tests/conftest.py"):
        assert (tpl / rel).exists(), rel
        yrel = rel
        assert (yt / yrel).exists() or rel in ("tests/conftest.py",) or (yt / yrel).parent.exists(), rel
    (tmp_path / "01_Main_Manager" / "tools").mkdir(parents=True)
    shutil.copy(REPO / "01_Main_Manager" / "tools" / "new_team.py", tmp_path / "01_Main_Manager" / "tools")
    shutil.copytree(tpl, tmp_path / "02_Common_Teams" / "platform_template")
    r = subprocess.run([sys.executable, str(tmp_path / "01_Main_Manager" / "tools" / "new_team.py"), "--folder", "06_LinkedIn",
                        "--platform", "LinkedIn", "--prefix", "LI"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    t = tmp_path / "06_LinkedIn"
    assert (t / "src" / "li" / "li_jobs.py").exists() and (t / "agents" / "linkedin-manager.md").exists()
    left = [f.relative_to(t).as_posix() for f in t.rglob("*") if f.is_file()
            and re.search(r"PLATFORM_ID|PLATFORM_NAME|\bPKG\b|\bPX\b", f.read_text(encoding="utf-8"))]
    assert not left, left
    assert '"built": false' in (t / "platform.json").read_text() and '"LI"' in (t / "platform.json").read_text()


def test_postiz_provider_and_media_pull_come_from_platform_json():
    from smm_core import postiz_publish as pp
    assert pp.pulls_media("instagram") is True and pp.pulls_media("youtube") is False
    assert pp.provider("youtube") == "youtube" and pp.provider("tiktok") == "tiktok" and pp.pulls_media("tiktok")


def test_an_agent_left_running_by_a_killed_tick_is_stopped_by_the_next_one(tmp_path, monkeypatch):
    import subprocess
    import sys
    import time
    from smm_core import fileio, host, runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "o", platforms={"instagram": {"enabled": True}})
    acc = runner.Account("o", tmp_path)
    acc.board.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    fileio.atomic_write_json(acc.board / runner.AGENT_PID, {"pid": p.pid, "job": "captions", "start": host.proc_start(p.pid) or ""})
    note = runner.stop_orphan_agent(acc)
    assert "captions" in note and not (acc.board / runner.AGENT_PID).exists()
    for _ in range(50):
        if p.poll() is not None:
            break
        time.sleep(0.05)
    assert p.poll() is not None
    assert runner.stop_orphan_agent(acc) == ""
    r = runner.run_agent(acc, "x", [sys.executable, "-c", "print('ok')"], 30, dict(__import__("os").environ))
    assert r.returncode == 0 and r.stdout.strip() == "ok" and not (acc.board / runner.AGENT_PID).exists()
    assert runner.run_agent(acc, "x", [sys.executable, "-c", "import time; time.sleep(30)"], 1, dict(__import__("os").environ)) is None


def test_the_hourly_jobs_log_is_account_level_not_instagrams():
    from smm_core import host
    assert host.logs_dir("a", REPO).as_posix().endswith("accounts/a/logs")


# ---------- VERIFY_FIX (/tmp/VERIFY_FIX.md) ----------

def test_a_keep_awake_that_dies_at_once_fails_closed(tmp_path, monkeypatch):
    """S1: a keep-awake that exits at once (polkit refused it) is not 'kept awake': just-in-time hand-off only, and CUE is told."""
    from datetime import datetime, timedelta, timezone
    from smm_core import profile, sleep_guard as G
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    monkeypatch.delenv("SMM_SLEEP_GUARD_FAKE", raising=False)
    d = write_profile(tmp_path / "accounts" / "a", timezone="UTC", posting_window="09:00-22:00")
    prof = profile.activate(d)
    now = datetime(2027, 1, 5, 12, 0, tzinfo=timezone.utc)
    st = G.ensure_awake(d, now, [], prof, os_name="linux", which=lambda n: n,
                        spawn=lambda argv: G._spawn(["sh", "-c", "exit 3"]))
    assert st["supported"] is False and "stopped right after it started" in st["why"] and "exit 3" in st["why"]
    assert G.awake_until(d, now) is None
    assert G.hold_reason(d, now + timedelta(hours=3), now, prof)              # hours ahead: held
    assert G.hold_reason(d, now + timedelta(minutes=60), now, prof) == ""     # just in time: goes


def test_a_keep_awake_that_dies_later_is_not_trusted_before_a_hand_off(tmp_path, monkeypatch):
    import subprocess
    import sys
    from datetime import datetime, timedelta, timezone
    from smm_core import profile, sleep_guard as G
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    monkeypatch.delenv("SMM_SLEEP_GUARD_FAKE", raising=False)
    d = write_profile(tmp_path / "accounts" / "a", timezone="UTC", posting_window="09:00-22:00")
    prof = profile.activate(d)
    now = datetime(2027, 1, 5, 12, 0, tzinfo=timezone.utc)
    st = G.ensure_awake(d, now, [], prof, os_name="linux", which=lambda n: n,
                        spawn=lambda argv: G._spawn([sys.executable, "-c", "import time; time.sleep(30)"]))
    assert st["supported"] is True
    assert G.hold_reason(d, now + timedelta(minutes=85), now, prof) == ""      # alive and covering the slot
    G._PROCS[st["pid"]].kill()
    G._PROCS[st["pid"]].wait()
    assert G.awake_until(d, now) is None                                        # polled before the hand-off
    assert G.hold_reason(d, now + timedelta(minutes=85), now, prof)             # beyond the JIT minimum: held
    subprocess.run(["true"])


def test_stopping_the_old_keep_awake_never_hits_a_reused_pid(tmp_path, monkeypatch):
    """S2: the old keep-awake is stopped only while its time runs and the pid is still that process."""
    import subprocess
    import sys
    from smm_core import fileio, host, sleep_guard as G
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        later = (fileio.utcnow() + __import__("datetime").timedelta(hours=1)).isoformat()
        G._stop(p.pid, {"until": "2000-01-01T00:00:00+00:00", "start": host.proc_start(p.pid) or ""})   # its time ran out
        G._stop(p.pid, {"until": later, "start": "not-this-process"})                                  # pid reused
        assert p.poll() is None
        G._stop(p.pid, {"until": later, "start": host.proc_start(p.pid) or ""})
        assert p.wait(timeout=5) is not None
    finally:
        p.kill()


def test_a_combined_yes_is_all_or_nothing_even_if_a_team_refuses_while_recording(tmp_path, monkeypatch):
    """C1: if a team's pack changes between the check and its write, the teams already recorded are taken back."""
    _two(tmp_path, monkeypatch)
    state = {"instagram": [("P-aaaaaaaaaaaa", "111111111111", "a1")], "youtube": [("P-bbbbbbbbbbbb", "222222222222", "b1")]}
    fake, calls = _teams(state)

    def racing(p, module, args, extra_env=None, timeout=3600):
        if args[2] == "yes" and p.id == "youtube":
            return R("REFUSED: the pack changed since it was listed", 1)
        if args[2] == "undo":
            calls.append((p.id, module, list(args)))
            return R("UNDONE 1 post(s)")
        return fake(p, module, args, extra_env, timeout)
    monkeypatch.setattr(cue, "_run", racing)
    cid = re.search(r"yes (CPK-\S+)", cue.approvals("a", "2027-01-05T09:00:00+01:00")).group(1)
    rc, msg = cue.decide("a", "yes", cid, now="2027-01-05T09:05:00+01:00")
    assert rc == 1 and "NOT recorded" in msg
    undone = [c for c in calls if c[2][2:3] == ["undo"]]
    assert [c[0] for c in undone] == ["instagram"]


def test_undo_pack_ends_the_yes_and_offers_the_posts_again(tmp_path, monkeypatch):
    from datetime import datetime, timedelta, timezone
    from smm_core import approval
    ig = tmp_path / "ig"
    (ig / "board").mkdir(parents=True)
    t = datetime(2027, 1, 5, 9, 0, tzinfo=timezone.utc)
    approval._write(ig, {"at": t.isoformat(), "id": "P-x", "kind": "post", "path": "pack/w/post_1.md", "sha256": "s1", "decision": "yes",
                         "by": "owner", "expires_at": (t + timedelta(hours=48)).isoformat(), "why": "pack PK-2027-01-05-aaaaaaaa"})
    assert approval.valid_yes(ig, "s1", t + timedelta(minutes=1))
    rows = approval.undo_pack(ig, "PK-2027-01-05-aaaaaaaa", by="cue", why="CPK incomplete", now=t + timedelta(minutes=1))
    assert len(rows) == 1 and not approval.valid_yes(ig, "s1", t + timedelta(minutes=2))


def test_deploy_todo_keeps_the_guest_permission_with_the_owner_and_proposals_live_in_examples():
    t = (REPO / "02_Common_Teams" / "DEPLOY_TODO.md").read_text()
    assert "guest_permission_by" in t and "D-10" in t
    assert not (REPO / "02_Common_Teams" / "knowledge" / "proposals").exists()
    assert (REPO / "examples" / "accounts" / "offstage" / "history" / "RESEARCH_PROPOSALS_A_F.md").exists()
    for f in (REPO / "02_Common_Teams" / "knowledge").rglob("*.md"):            # account-specific research is labelled
        text = f.read_text(encoding="utf-8")
        if re.search(r"offstage", text, re.I):
            assert "D-27" in "\n".join(text.splitlines()[:8]) or f.name == "README.md", f


def test_english_docs_name_the_english_report_sections():
    for rel in ("01_Main_Manager/setup/CLOUD_TASK_PROMPT.md", "01_Main_Manager/setup/DEPLOY.md", "INSTALL_GUIDE.md",
                "01_Main_Manager/setup/state_sync.py", "02_Common_Teams/engine/smm_core/runner.py", "03_Instagram/docs/DECISIONS.md",
                "01_Main_Manager/skills/mm-skill-finder/SKILL.md"):
        text = (REPO / rel).read_text(encoding="utf-8")
        assert not re.search(r"\bDikkat\b|Karna hai|koi skill", text), rel


def test_new_owner_lines_follow_the_owner_language(tmp_path, monkeypatch):
    from smm_core import messages, profile
    keys = ["cue.q_unknown", "cue.cpk_changed", "cue.nothing_recorded", "cue.cpk_not_recorded", "questions.agent", "questions.unknown",
            "yt_jobs.q_answered", "yt_jobs.q_cleared", "sleep_guard.held"]
    d = write_profile(tmp_path / "accounts" / "h", owner_language="hinglish")
    profile.activate(d)
    for k in keys:
        e = messages.catalogue()[k]
        assert e["hinglish"] and e["hinglish"] != e["en"], k
        assert messages.M(k) == e["hinglish"], k                                  # unformatted: the hinglish template itself
