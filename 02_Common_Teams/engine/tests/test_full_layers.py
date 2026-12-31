"""Regressions from the full 5-layer test of v0.18 (30 Dec 2026): static, unit, contracts, integration, security.
Each test names the failure it pins down."""
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
ENGINE = REPO / "02_Common_Teams" / "engine"
TEAMS = ["03_Instagram", "04_YouTube", "05_Facebook", "06_LinkedIn"]


def _py(args, cwd, **env):
    import os
    e = dict(os.environ, PYTHONPATH=str(ENGINE), **env)
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, timeout=120, env=e)


@pytest.mark.parametrize("mod", ["checker", "publisher", "queue", "install"])
def test_l1_every_engine_cli_answers_help_with_exit_0(mod):
    """L1: `--help` gave exit 1-2 (checker read '--help' as a file and crashed)."""
    p = _py(["-m", f"smm_core.{mod}", "--help"], REPO / "03_Instagram")
    assert p.returncode == 0, p.stderr[-300:]
    assert p.stdout.strip()


def test_l1_root_installer_help_exits_0():
    p = _py(["install.py", "--help"], REPO)
    assert p.returncode == 0 and "One-command install" in p.stdout


def test_l1_youtube_analytics_runs_on_its_own():
    """L1: 04_YouTube/tools/analytics.py had no `import _common`, so it failed outside the runner (no smm_core)."""
    import os
    e = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    p = subprocess.run([sys.executable, "tools/analytics.py"], cwd=REPO / "04_YouTube", capture_output=True, text=True, env=e)
    assert p.returncode == 0, p.stderr[-300:]


def test_l1_install_check_is_read_only_and_fails_on_drift(tmp_path):
    """L1: the YT/FB/LI tools.json check `smm_core.install <team> --check` ran a full install and always exited 0, so a
    missing or stale agent could never show as NEED. --check now writes nothing and exits 1 on any missing/stale file."""
    import shutil
    from smm_core import install
    for d in ("01_Main_Manager", "06_LinkedIn"):
        shutil.copytree(REPO / d, tmp_path / d, ignore=shutil.ignore_patterns("tests", "__pycache__"))
    team = tmp_path / "06_LinkedIn"
    assert install.check(team) and not (tmp_path / ".claude").exists()          # read-only
    install.install(team)
    assert install.check(team) == []
    sk = tmp_path / ".claude" / "skills" / "li-01-trend-scout" / "SKILL.md"
    sk.write_text(sk.read_text() + "x")
    assert install.check(team) == ["skills/li-01-trend-scout"]
    assert install.main(["install", str(team), "--check"]) == 1


def test_l1_cue_start_has_every_step_in_order():
    """L1: v0.16 lost CUE's Start steps 2 (install) and 3 (logins): step 1 ran on into the tail of step 3, so a fresh
    deploy had no install step and no login list for CUE to follow."""
    import re
    text = (REPO / "01_Main_Manager" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.split("## Start", 1)[1].split("\n## ", 1)[0]
    nums = [int(m) for m in re.findall(r"^(\d+)\. ", start, re.M)]
    assert nums == list(range(1, 9)), nums
    assert "**Install, once per machine.**" in start and "**Logins, one at a time**" in start
    assert not re.search(r'time\."\w', start)
    for team in ("facebook", "linkedin", "youtube"):
        assert team in start.lower()


def test_l1_cue_agent_names_every_built_manager():
    from smm_core import platforms
    cue = (REPO / "01_Main_Manager" / "agents" / "cue.md").read_text(encoding="utf-8")
    for p in platforms.built(REPO):
        assert p.raw["manager_agent"] in cue.split("---")[1], p.id          # the description line too
        assert f"`{p.raw['manager_agent']}`" in cue


def test_l1_core_rules_point_only_to_files_that_exist():
    import re
    for f in (REPO / "02_Common_Teams" / "core_rules").glob("*.md"):
        for ref in re.findall(r"\*Detail:\*\s*([0-9A-Za-z_./-]+\.md)", f.read_text(encoding="utf-8")):
            assert (REPO / ref).exists() or (f.parent / ref).exists(), (f.name, ref)


DECISIONS = {"FQ-collab-1": ["yes", "no"], "FQ-autoshare": ["yes", "no"], "FQ-send-1": ["posted", "resend", "drop"],
             "YQ-send-1": ["posted", "resend", "drop"], "YQ-retry-1": ["retry", "drop"], "LQ-guest-1": ["yes", "no"],
             "LQ-org-1": ["yes", "no"], "LQ-send-1": ["posted", "resend", "drop"], "LQ-hand-1": ["posted", "drop"]}
NOT_WORDS = ["", "y", "haan", "ok", "yes please", "yes.", "no!", "posted it", "re-send", "drop it", "sure", "YES PLEASE", "1"]


def test_l3_every_documented_decision_word_is_accepted_and_nothing_else(monkeypatch):
    """L3: each DECISION question (01_Main_Manager/CLAUDE.md, Facebook / YouTube / LinkedIn) takes exactly one of its
    words (trimmed, any case) and nothing else: no free text, no 'haan', no 'yes please' (V3)."""
    from types import SimpleNamespace

    from smm_core import questions
    got = []
    hook = SimpleNamespace(owner_questions=lambda acc: [{"id": k, "text": k, "choices": v} for k, v in DECISIONS.items()],
                           answer_question=lambda acc, qid, text, by: got.append((qid, text)) or "recorded")
    monkeypatch.setattr(questions, "hooks", lambda: hook)
    monkeypatch.setattr(questions, "postiz_held", lambda acc: [])
    from smm_core import runner
    monkeypatch.setattr(runner, "Account", lambda name: SimpleNamespace(name=name, platform=SimpleNamespace(name="T")))
    for qid, words in DECISIONS.items():
        for w in words + [w.upper() for w in words] + [f"  {w} " for w in words]:
            assert questions.done("a", qid, w)[0] == 0, (qid, w)
        for w in NOT_WORDS:
            assert questions.done("a", qid, w)[0] == 1, (qid, w)
    assert all(t.strip().lower() in DECISIONS[q] for q, t in got)
    assert len(got) == sum(3 * len(v) for v in DECISIONS.values())


def test_l3_combined_id_takes_only_yes():
    from smm_core import cue
    for cmd in ("no", "edit"):
        assert cue.decide("a", cmd, "CPK-2027-01-05-0123456789ab")[0] == 2
    assert cue.decide("a", "yes", "CPK-2027-01-05-0123456789ab", packs="PK-2027-01-05-01234567")[0] == 2


@pytest.mark.parametrize("where", [".", "03_Instagram"])
@pytest.mark.parametrize("mod", ["smm.runner", "smm.cue", "smm.onboard", "smm_core.sleep_guard", "smm_core.setup_tools", "smm_core.install"])
def test_l4_documented_module_commands_work_in_a_fresh_clone(where, mod):
    """L4: INSTALL_GUIDE / DEPLOY_TODO tell the owner to type `python3 -m smm_core.sleep_guard status ...` and CUE runs
    `python3 -m smm.* ` "from 03_Instagram/ or the repo root": in a fresh clone (no pip install) smm_core was found from
    neither folder and smm not from the root (ModuleNotFoundError). -S: no site-packages, like a new machine."""
    import os
    e = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    p = subprocess.run([sys.executable, "-S", "-m", mod, "--help"], cwd=REPO / where, capture_output=True, text=True, env=e, timeout=60)
    assert p.returncode == 0, (where, mod, p.stderr[-300:])


SPACED = "/home/Ravi Kumar/social media"


def test_l4_linux_units_survive_a_path_with_spaces(tmp_path, monkeypatch):
    """L4: systemd splits Environment= and ExecStart= on spaces: under /home/First Last/... the tick service set a broken
    PATH and the pre-sleep unit ran '/home/First' (systemd-analyze: 'Invalid environment assignment', 'not executable')."""
    import shlex
    import shutil
    from smm_core import host, sleep_guard
    monkeypatch.setenv("SMM_OS", "linux")
    root = tmp_path / "Ravi Kumar" / "sm"
    py = root / ".venv" / "bin" / "python"
    py.parent.mkdir(parents=True)
    shutil.copy("/bin/true" if Path("/bin/true").exists() else sys.executable, py)
    (root / "02_Common_Teams" / "engine").mkdir(parents=True)
    (root / "accounts" / "a1" / "logs").mkdir(parents=True)
    svc, timer = host.systemd_units("a1", str(py), root)
    hook = sleep_guard.hook_files("a1", "linux", str(py), root)["smm-presleep-a1.service"]
    for unit in (svc, hook):
        env = [ln for ln in unit.splitlines() if ln.startswith("Environment=")]
        assert all(ln.startswith('Environment="') and ln.endswith('"') for ln in env if " " in ln), env
        ex = next(ln for ln in unit.splitlines() if ln.startswith("ExecStart="))[len("ExecStart="):]
        assert shlex.split(ex)[0] == str(py)
    if shutil.which("systemd-analyze"):
        for name, body in (("smm-a1.service", svc), ("smm-a1.timer", timer), ("smm-presleep-a1.service", hook.replace("User=", "#User="))):
            (tmp_path / name).write_text(body)
        p = subprocess.run(["systemd-analyze", "verify", "--man=no", *[str(tmp_path / n) for n in ("smm-a1.service", "smm-a1.timer",
                                                                                                    "smm-presleep-a1.service")]],
                           capture_output=True, text=True)
        assert "Invalid environment assignment" not in p.stderr and "not executable" not in p.stderr, p.stderr


def test_l4_macos_sleep_hook_quotes_every_path():
    import shlex
    from smm_core import sleep_guard
    body = sleep_guard.hook_files("a1", "macos", "/Users/o'brien x/.venv/bin/python", Path("/Users/o'brien x/sm"))["sleep.sh"]
    line = body.strip().splitlines()[-1]
    toks = shlex.split(line)
    assert toks[1] == "/Users/o'brien x/sm/02_Common_Teams/engine" and "/Users/o'brien x/.venv/bin/python" in toks


def test_l4_windows_presleep_task_is_written_in_the_encoding_it_declares(tmp_path, monkeypatch):
    """L4: the pre-sleep task XML says encoding="UTF-16" but was written as UTF-8, which schtasks /XML refuses."""
    import json
    import xml.etree.ElementTree as ET
    from smm_core import sleep_guard
    monkeypatch.setenv("SMM_OS", "windows")
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a1").mkdir(parents=True)
    (tmp_path / "accounts" / "a1" / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata"}))
    assert sleep_guard.main(["hooks", "--account", "a1"]) == 0
    raw = (tmp_path / "accounts" / "a1" / "host" / "smm_presleep_a1.xml").read_bytes()
    assert raw[:2] in (b"\xff\xfe", b"\xfe\xff")                       # UTF-16 with a BOM
    ET.fromstring(raw)                                                 # parses as declared


def test_l3_cue_session_cannot_send_or_write_a_ledger(tmp_path, monkeypatch):
    """L3: CUE's own session (no tools: line, the owner's chat) had no deny for the senders or the ledgers: it could run
    postiz_publish.py / community_send.py / li_host_yes.py itself or edit board/approvals.csv. setup now denies them."""
    import json
    from smm_core import skillfinder
    monkeypatch.setenv("SMM_CLAUDE_DIR", str(tmp_path / ".claude"))
    d = skillfinder.session_deny()
    for rule in ("Bash(*postiz_publish.py *)", "Bash(*community_send.py *)", "Bash(*li_host_yes.py *)", "Bash(*yt_upload.py* send-due*)",
                 "mcp__postiz", "Write(accounts/**/board/approvals.csv)", "Edit(accounts/**/board/send_attempts.csv)",
                 "Write(accounts/**/owner_journal.csv)", "WebFetch(domain:linkedin.com)", "WebFetch(domain:facebook.com)",
                 "WebFetch(domain:instagram.com)"):
        assert rule in d, rule
    p = skillfinder.write_settings()
    assert set(d) <= set(json.loads(p.read_text())["permissions"]["deny"]) and skillfinder.settings_ok()


def test_l4_a_late_pack_review_after_midnight_is_for_its_slots_day(monkeypatch):
    """L4 (21-day run): the pack review that ran at 00:02 (budget, sleep) was named for the NEW day and reviewed none of
    the posts of the day it was for (verdict_check FAIL, retry). Per-day jobs keep their slot's date (like daily-update)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from smm_core import runner
    job = {"id": "pack", "kind": "ai", "time": "16:35", "output": "checks/X_pack_{date}.md"}
    late = datetime(2027, 1, 18, 0, 2, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert runner.out_patterns(job, None, late) == ["checks/X_pack_2027-01-17.md"]
    on_time = datetime(2027, 1, 18, 17, 2, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert runner.out_patterns(job, None, on_time) == ["checks/X_pack_2027-01-18.md"]
    for other in ({"id": "news-round", "kind": "ai", "time": "16:35", "output": "research/n_{date}.md"},
                  {"id": "packaging", "kind": "ai", "time": "14:15", "output": "pack/{week}/{date}/post_*.md"}):
        assert runner.out_patterns(other, None, late)[0].endswith(("n_2027-01-18.md", "2027-01-18/post_*.md")), other
        # packaging late after midnight makes the NEW day's posts (dating it back made no_output -> loop, final run)


def test_l4_a_damaged_runner_state_is_restored_reported_and_never_reopens_the_cap(tmp_path, monkeypatch):
    """L4 (21-day run, 'a team broken'): a damaged board/runner_state.json silently became {}: the team lost every job's
    history and first-run state (no pack for 6 days: packaging waited for a weekly plan it believed never ran) and the
    day's AI count (the account passed ai_runs_per_day: 22 of 20). Now: the last good copy is used, the damaged file is
    kept, CUE's report says so, and the day's count never drops below logs/runs.csv."""
    import json
    from smm_core import cue, fileio, runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a").mkdir(parents=True)
    (tmp_path / "accounts" / "a" / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "ai_runs_per_day": 20,
                                                                          "platforms": {"instagram": {"enabled": True}}}))
    a = runner.Account("a", tmp_path)
    a.board.mkdir(parents=True)
    good = {"jobs": {"weekly-plan": {"status": "ok", "last_ok": "2027-01-17T10:05:00+05:30"}}, "runs_today": {"2027-01-19": 9}}
    a.save(dict(good))
    a.state_file.write_text("{ this is not json")
    s = a.state()
    assert s["jobs"]["weekly-plan"]["status"] == "ok" and s["state_restored"]["from"] == "backup"
    assert list(a.board.glob("runner_state.corrupt-*.json")) and "state_damaged" in (a.board / "errors.csv").read_text()
    assert "board/runner_state.json.bak" in runner.PROTECTED
    # no good copy at all: the first-run chain again, said in the errors
    runner.backup_of(a.state_file).unlink()
    a.state_file.write_text("garbage")
    s2 = a.state()
    assert s2["first_run_pending"] == list(runner.FIRST_RUN) and s2["state_restored"]["from"] == "first run"
    # the day's AI count: never below the append-only run log, whatever the state says
    (a.ig / "logs").mkdir(parents=True, exist_ok=True)
    for i in range(12):
        fileio.append_row(a.ig / "logs" / "runs.csv", runner.RUN_FIELDS, {"time": f"2027-01-19T0{i % 10}:02+05:30", "job": "x", "kind": "ai",
                                                                            "ok": 1, "fail_kind": "", "note": ""})
    a.save({"runs_today": {"2027-01-19": 0}})
    assert cue.budget("a", runner.now_ist("2027-01-19T12:00:00+05:30"))["used"] == 12


# ---------- V3 final (independent checks A and C) ----------

def _row(sha="ab" * 32, decision="yes"):
    return {"at": "2027-01-04T10:00:00+00:00", "id": "P-" + sha[:12], "kind": "post", "path": "pack/w/d/post_1.md", "sha256": sha,
            "media_sha256": "", "decision": decision, "by": "owner-chat", "expires_at": "2027-01-06T10:00:00+00:00", "why": ""}


def test_v3_a_ledger_row_not_written_by_an_owner_command_is_no_decision(tmp_path):
    """V3 final (A, 'same idea for any approval file'): a yes appended to board/approvals.csv by any shell (echo >>, an
    editor, a copied file) used to count. Rows now carry an HMAC under the account's ledger key (.env, owner side only)."""
    import csv
    from smm_core import approval
    ig = tmp_path / "accounts" / "a" / "instagram"
    (ig / "board").mkdir(parents=True)
    approval._write(ig, _row("cd" * 32))                               # smm.approve's own write: signed
    with open(ig / "board" / "approvals.csv", "a", newline="") as f:  # a shell's forged yes
        csv.writer(f).writerow([_row().get(k, "") for k in approval.FIELDS if k != "mac"] + ["deadbeef"])
    t = __import__("smm_core.fileio", fromlist=["x"]).parse_time("2027-01-04T12:00:00+00:00")
    assert approval.valid_yes(ig, "cd" * 32, t) and not approval.valid_yes(ig, "ab" * 32, t)
    assert [r["sha256"] for r in approval.unsigned_rows(ig)] == ["ab" * 32]
    assert approval.key_file(ig).is_file() and not (tmp_path / "accounts" / "a" / ".env").exists()


def test_v3_b_the_ledger_key_is_outside_the_account_tree_and_no_agent_or_cue_can_read_it(tmp_path, monkeypatch):
    """V3 final B: SMM_LEDGER_KEY sat in accounts/<a>/.env, which CUE's session could read: its signatures proved nothing
    against CUE. It now lives in ~/.config/smm/ledger/<account>.key (0600): never in the account tree or the repo, never
    in an agent's environment, denied to agents' file tools and to CUE's session (Read, cat, .config/smm, python -c)."""
    import os
    import stat
    from smm_core import approval, runner, skillfinder
    ig = tmp_path / "accounts" / "keymove" / "instagram"
    (ig / "board").mkdir(parents=True)
    (ig.parent / ".env").write_text("SMM_LEDGER_KEY=" + "ab" * 32 + "\n")          # an older/cloud .env: moved out at once
    approval._KEYS.clear()
    k = approval._key(ig)
    kf = approval.key_file(ig)
    assert k == bytes.fromhex("ab" * 32) and kf.read_text().strip() == "ab" * 32
    assert "ab" * 32 not in (ig.parent / ".env").read_text()
    assert not str(kf.resolve()).startswith(str(tmp_path.resolve())) and stat.S_IMODE(kf.stat().st_mode) == 0o600
    monkeypatch.setenv("SMM_LEDGER_KEY", "ab" * 32)
    assert "SMM_LEDGER_KEY" not in runner.agent_env()                           # *_KEY never reaches an agent
    assert "Read(~/.config/smm/**)" in runner.secret_read_denies()             # agents' file tools
    deny = skillfinder.session_deny()                                          # CUE's own session
    for rule in ("Read(~/.config/smm/**)", "Bash(*ledger/*.key*)", "Bash(*.config/smm*)", "Read(**/.env)", "Bash(python3 -c*)"):
        assert rule in deny, rule
    monkeypatch.setenv("SMM_AGENT_RUN", "1")                                   # inside an agent run no key is made or moved
    approval._KEYS.clear()
    os.unlink(kf)
    assert approval._key(ig) == b"" and not kf.exists()


def test_v3_a_an_unsigned_owner_resend_never_opens_another_create(tmp_path):
    from smm_core import fileio, lost_answer
    d = tmp_path / "accounts" / "a" / "facebook"
    (d / "board").mkdir(parents=True)
    k = lost_answer.post_key("ef" * 32)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    assert not lost_answer.may_send(d, k)
    for f in (lost_answer.LEDGER, lost_answer.LEDGER_COPY):           # forged by a shell: no signature
        fileio.append_row(d / f, lost_answer.LEDGER_FIELDS, {"time": "2027-01-04T10:00:00+00:00", "key": k, "sender": "owner",
                                                              "event": "owner_resend", "note": "x"})
    assert not lost_answer.may_send(d, k)
    lost_answer.record(d, k, "owner", "owner_resend", "owner (owner-chat): resend")      # his word through the command
    assert lost_answer.may_send(d, k)


@pytest.mark.parametrize("text,hit", [("#OffstagePodcast", True), ("@offstage_connect", True), ("Off Stage", True), ("OFF-STAGE", True),
                                      ("\u041eFFST\u0410GE", True), ("0FFSTAGE", True), ("O.F.F.S.T.A.G.E", True),
                                      ("\uff2f\uff46\uff46\uff53\uff54\uff41\uff47\uff45", True), ("the kickoff stage", False),
                                      ("off the stage", False), ("green leaf kitchen", True)])
def test_v3_a_brand_variants_are_caught(text, hit):
    """V3 final F-L2: case, spacing, punctuation, look-alike letters, fullwidth and hashtag/handle forms of an example
    account's brand all fail the gate; ordinary words that merely contain the letters do not."""
    from smm_core import checker, profile
    profile._ACTIVE.update(profile={"brand_name": "Acme Talks"})
    assert bool(checker.brand_problems(text)) == hit, (text, checker.foreign_brands(text))


def test_v3_a_senders_refuse_from_cue_and_agent_sessions_whatever_the_wrapper(tmp_path):
    """V3 final F-L4: the CUE session's deny list matched script names only (`python -m`, `python -c`, env/sh -c went
    through). Each sender now refuses in-process; the hourly tick's own jobs (SMM_RUNNER_PY=1) and the owner's terminal
    are the callers."""
    import os
    e = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "SMM_AGENT_RUN", "SMM_RUNNER_PY", "SMM_RUNNER_TOKEN")}
    e.update(SMM_ROOT=str(tmp_path), PYTHONPATH=f"{ENGINE}{os.pathsep}{REPO / '05_Facebook' / 'src'}{os.pathsep}{REPO / '06_LinkedIn' / 'src'}")
    cases = [([sys.executable, str(REPO / "05_Facebook" / "tools" / "fb_publish_api.py"), "--account", "a", "send-due"], REPO / "05_Facebook"),
             ([sys.executable, "-m", "smm_core.postiz_publish", "--account", "a", "send", "--file", "x.md"], REPO / "03_Instagram"),
             ([sys.executable, "-c", "import sys; from fb import community; sys.exit(community.main_send(['--account', 'a']))"],
              REPO / "05_Facebook"),
             (["env", sys.executable, str(REPO / "06_LinkedIn" / "tools" / "li_publish_api.py"), "--account", "a", "send-due"],
              REPO / "06_LinkedIn"),
             (["sh", "-c", f"'{sys.executable}' '{REPO / '04_YouTube' / 'tools' / 'yt_upload.py'}' --account a send-due"], REPO / "04_YouTube")]
    for env_extra in ({"CLAUDECODE": "1"}, {"SMM_AGENT_RUN": "1"}):
        for cmd, cwd in cases:
            p = subprocess.run(cmd, cwd=cwd, env=dict(e, **env_extra), capture_output=True, text=True, timeout=60)
            assert p.returncode == 2 and "REFUSED" in p.stdout, (env_extra, cmd[:3], p.stdout[-200:], p.stderr[-200:])
    from smm_core import sendguard
    os.environ.pop("SMM_AGENT_RUN", None)
    assert sendguard.why_refused() == ""                               # the owner's terminal / the tests


def test_v3_c_cloud_mode_has_the_linkedin_keys_and_the_ledger_key():
    from smm_core import cloud
    for k in ("LI_MEMBER_TOKEN", "LI_MEMBER_URN", "LI_ORG_TOKEN", "LI_ORG_URN", "LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET",
              "LI_HOST_PIN_PUBKEY", "SMM_LEDGER_KEY"):
        assert k in cloud.SECRET_ENV, k
    assert "LI_HOST_PIN_VERIFIER" not in cloud.SECRET_ENV              # answering needs the host's own terminal: never cloud


def test_v3_b_after_a_night_asleep_yesterdays_update_and_pack_are_due_first_and_never_dropped(tmp_path, monkeypatch):
    """V3 final B F-M1/F-M2: the PC slept 20:05-08:05. At wake an unprotected job took a run before the protected updates,
    IG's update (slot 20:00, 12 h window ended 08:00) left no trace and LI's was skipped. Now a daily-update / pack stays
    due for 30 h (runner.late_slot), CUE reserves it first (protected_due_slots counts yesterday's), the report says it is
    still open, and one that never ran in 30 h is said too."""
    import json
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from smm_core import cue, platforms, runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    ist = ZoneInfo("Asia/Kolkata")
    job = next(j for j in runner.jobs() if j["id"] == "daily-update")
    wake = datetime(2027, 1, 17, 8, 5, tzinfo=ist)
    ls = runner.late_slot(job, wake)
    assert ls is not None and ls.date().isoformat() == "2027-01-16" and runner.current_slot(job, wake) is None
    state = {"started": "2027-01-10T09:00:00+05:30",
             "jobs": {"daily-update": {"status": "ok", "last_ok": "2027-01-15T20:02:00+05:30", "last_run": "2027-01-15T20:02:00+05:30"}}}
    (acc / "instagram" / "board" / "runner_state.json").write_text(json.dumps(state))
    cue._STATE.clear()
    p = platforms.get("instagram")
    assert ("daily-update" in [j for _, j in cue.yesterday_open("a", p, wake)])
    assert any(q == "instagram" and t < 0 for t, q in cue.protected_due_slots("a", [p], wake))   # reserved, oldest first
    later = datetime(2027, 1, 18, 9, 5, tzinfo=ist)                          # 30 h later it was never run: told once
    cue._STATE.clear()
    assert ("daily-update", "2027-01-16") in cue.protected_dropped("a", p, later)


# ---------- full system round 2 (A-MEDIUM replay, A-LOWs, C) ----------

def _ig(tmp_path, name="r2"):
    from smm_core import approval
    ig = tmp_path / "accounts" / name / "instagram"
    (ig / "board").mkdir(parents=True)
    approval._KEYS.clear()
    approval._CACHE.clear()
    return ig


def _raw_append(path, fields, row):
    import csv
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([row.get(k, "") for k in fields])


def test_r2_an_old_signed_yes_appended_again_after_the_no_is_no_decision(tmp_path):
    """Round 2 A-MEDIUM: a signed yes copied to the end of board/approvals.csv after the owner's no (CUE's Bash could do
    it) counted again: each row had its own MAC. Rows are now links of a hash chain (seq, prev, mac); a re-appended row
    breaks the chain, decides nothing and is reported."""
    from smm_core import approval, fileio
    ig = _ig(tmp_path)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, _row("ab" * 32, "yes"))
    yes = dict(approval.rows(ig)[0])
    approval._write(ig, dict(_row("ab" * 32, "no"), at="2027-01-04T11:00:00+00:00"))
    assert not approval.valid_yes(ig, "ab" * 32, t)
    _raw_append(approval.ledger_path(ig), approval.FIELDS, yes)                  # the replay
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)
    assert approval.latest(ig, "ab" * 32)["decision"] == "no"
    assert [r["seq"] for r in approval.unsigned_rows(ig)] == ["1"]
    approval._write(ig, dict(_row("cd" * 32, "yes")))                            # the chain goes on after the bad row
    assert approval.valid_yes(ig, "cd" * 32, t) and approval.rows(ig)[-1]["seq"] == "3"


def test_r2_duplicate_out_of_order_and_cut_back_ledgers_decide_nothing_until_the_owner_confirms(tmp_path):
    from smm_core import approval, fileio
    ig = _ig(tmp_path)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    for s in ("a1", "b2", "c3"):
        approval._write(ig, _row(s * 32))
    p = approval.ledger_path(ig)
    rows = fileio.read_rows(p)
    fileio.write_rows(p, approval.FIELDS, [rows[1], rows[0], rows[2]])          # out of order
    approval._CACHE.clear()
    assert approval.blocked(ig) and not approval.valid_yes(ig, "a1" * 32, t)
    fileio.write_rows(p, approval.FIELDS, rows[:2])                              # cut back to before the last row
    approval._CACHE.clear()
    assert "LEDGER BLOCKED" in approval.blocked(ig)
    assert not approval.valid_yes(ig, "a1" * 32, t)
    probs = approval.ledger_problems(ig.parent)
    assert len(probs) == 1 and "ledger-confirm" in probs[0]
    with pytest.raises(approval.Refused):
        approval._write(ig, _row("d4" * 32))
    out = approval.confirm_ledger(ig, "owner-terminal")                           # the owner checked it
    assert out == {"instagram/board/approvals.csv": 2} and not approval.blocked(ig)
    assert approval.valid_yes(ig, "a1" * 32, t) and not approval.ledger_problems(ig.parent)
    fileio.write_rows(p, approval.FIELDS, rows[:2] + [rows[1]])                 # a duplicate row: no decision, reported
    approval._CACHE.clear()
    assert not approval.blocked(ig) and len(approval.unsigned_rows(ig)) == 1


def test_r2_a_deleted_anchor_or_key_blocks_and_is_said_loudly(tmp_path):
    from smm_core import approval, chain, fileio, runner
    ig = _ig(tmp_path)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, _row())
    for f in chain.keydir().glob(f"{approval._acct(ig)}.*.tip"):                   # anchor gone (truncate + delete tip)
        f.unlink()
    approval._CACHE.clear()
    assert "anchor" in approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)
    approval.confirm_ledger(ig, "owner")
    assert approval.valid_yes(ig, "ab" * 32, t)
    approval.key_file(ig).unlink()                                               # the key lost
    approval._KEYS.clear()
    approval._CACHE.clear()
    assert "NEED LEDGER_KEY" in approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)
    with pytest.raises(approval.Refused):
        approval._write(ig, _row("cd" * 32))                                      # never a fresh key in silence
    assert not approval.key_file(ig).exists()
    probs = approval.ledger_problems(ig.parent)
    from smm_core.messages import M
    assert len(probs) == 1 and "NEED LEDGER_KEY" in probs[0] and "STOP" in M("runner.ledger_blocked", p0=probs[0])
    assert "approval.todo_top(acc.dir, now)" in Path(runner.__file__).read_text()       # first in the report's To do
    approval.new_key(ig, "owner")                                                 # his own command: start again
    assert not approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)  # earlier decisions void (asked again)
    approval._write(ig, _row("cd" * 32))
    assert approval.valid_yes(ig, "cd" * 32, t)


def test_r2_ledger_confirm_and_new_key_refuse_from_cue_and_without_a_terminal(tmp_path, monkeypatch):
    import os
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    e = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "SMM_AGENT_RUN")}
    (tmp_path / "accounts" / "a").mkdir(parents=True)
    for cmd in ("ledger-confirm", "ledger-new-key"):
        for extra in ({}, {"CLAUDECODE": "1"}, {"SMM_AGENT_RUN": "1"}):
            p = subprocess.run([sys.executable, "-m", "smm_core.approve", "--account", "a", cmd], cwd=REPO / "03_Instagram",
                               env=dict(e, PYTHONPATH=str(ENGINE), **extra), capture_output=True, text=True, timeout=60,
                               stdin=subprocess.DEVNULL)
            assert p.returncode == 2 and "REFUSED" in p.stdout, (cmd, extra, p.stdout, p.stderr[-300:])
    p = subprocess.run([sys.executable, "-m", "smm_core.approve", "--account", "a", "ledger-status"], cwd=REPO / "03_Instagram",
                       env=dict(e, PYTHONPATH=str(ENGINE)), capture_output=True, text=True, timeout=60)
    assert p.returncode == 0 and "decide normally" in p.stdout, p.stderr[-300:]
    from smm_core import skillfinder
    deny = skillfinder.session_deny()
    for rule in ("Bash(*approvals.csv*)", "Bash(*send_attempts.csv*)", "Bash(*smm.approve* ledger-confirm*)"):
        assert rule in deny


def test_r2_two_first_writers_make_one_key(tmp_path):
    """Round 2 C: the first key was made with a plain write; two owner processes at once could each make one, and the
    loser's rows would never verify. O_EXCL: the second reads the first's key."""
    code = ("import sys; sys.path.insert(0, %r); from pathlib import Path; from smm_core import approval;"
            "print(approval._key(Path(%r), create=True).hex())")
    ig = tmp_path / "accounts" / "race" / "instagram"
    (ig / "board").mkdir(parents=True)
    import os
    ps = [subprocess.Popen([sys.executable, "-c", code % (str(ENGINE), str(ig))], stdout=subprocess.PIPE, text=True,
                           env=dict(os.environ)) for _ in range(8)]
    keys = {p.communicate(timeout=60)[0].strip() for p in ps}
    assert len(keys) == 1 and len(keys.pop()) == 64


def test_r2_the_mac_encoding_is_length_safe():
    """Round 2 C: fields joined with '|' let 'a|b','' and 'a','b|' sign the same bytes; now a JSON list."""
    from smm_core import chain
    f = ["x", "y", "mac"]
    assert chain.canon(f, {"x": "a|b", "y": ""}) != chain.canon(f, {"x": "a", "y": "b"})
    assert chain.canon(f, {"x": "a\",\"b"}) != chain.canon(f, {"x": "a", "y": "b"})
    assert chain.mac(b"k" * 32, f, {"x": "a|b", "y": ""}) != chain.mac(b"k" * 32, f, {"x": "a", "y": "b"})


def test_r2_an_old_owner_resend_appended_again_opens_nothing(tmp_path):
    from smm_core import approval, lost_answer
    d = _ig(tmp_path, "r2la").parent / "facebook"
    (d / "board").mkdir(parents=True)
    k = lost_answer.post_key("ef" * 32)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    lost_answer.record(d, k, "owner", "owner_resend", "owner (owner-chat): resend")
    assert lost_answer.may_send(d, k)
    old = {f: [r for r in approval.fileio.read_rows(d / f) if r["event"] == "owner_resend"][0]
           for f in (lost_answer.LEDGER, lost_answer.LEDGER_COPY)}
    lost_answer.record(d, k, "postiz", "start")                                  # the one create it allowed ...
    lost_answer.record(d, k, "postiz", "lost")                                   # ... and its answer was lost again
    assert not lost_answer.may_send(d, k)
    for f, r in old.items():                                                     # the replay, in both copies
        _raw_append(d / f, lost_answer.LEDGER_FIELDS, r)
    assert not lost_answer.may_send(d, k)
    lost_answer.record(d, k, "postiz", "taken_back", "x")                         # only the sender's signed row reopens
    assert lost_answer.may_send(d, k)


def test_r2_a_sender_under_a_claude_process_is_refused_whatever_its_environment(tmp_path):
    """Round 2 A-LOW: sendguard trusted CLAUDECODE / SMM_RUNNER_PY, which a shell can unset or set. It now walks the
    parent processes: a Claude Code ancestor refuses, unless a runner holding a genuine token sits below it."""
    import os
    fake = tmp_path / "bin" / "claude"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\n\"$@\"\n")                                        # a child, not exec: it stays an ancestor
    fake.chmod(0o755)
    e = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "SMM_AGENT_RUN", "SMM_RUNNER_PY", "SMM_RUNNER_TOKEN")}
    e["PYTHONPATH"] = str(ENGINE)
    check = "from smm_core import sendguard; print('WHY=' + sendguard.why_refused())"
    p = subprocess.run([str(fake), sys.executable, "-c", check], env=dict(e, SMM_RUNNER_PY="1"), capture_output=True, text=True, timeout=60)
    assert "WHY=under a Claude Code process" in p.stdout, p.stdout + p.stderr
    p = subprocess.run([str(fake), sys.executable, "-c", check], env=dict(e, SMM_RUNNER_TOKEN="1:forged"), capture_output=True,
                       text=True, timeout=60)
    assert "WHY=under a Claude Code process" in p.stdout, p.stdout + p.stderr
    tick = ("import os, subprocess, sys; from smm_core import sendguard; t = sendguard.runner_token();"
            "r = subprocess.run([sys.executable, '-c', %r], env=dict(os.environ, SMM_RUNNER_TOKEN=t), capture_output=True, text=True);"
            "print(r.stdout)") % check
    p = subprocess.run([str(fake), sys.executable, "-c", tick], env=e, capture_output=True, text=True, timeout=60)
    assert "WHY=\n" in p.stdout, p.stdout + p.stderr                              # the tick's own job, under CUE: allowed
    agent = ("import os, subprocess, sys; from smm_core import sendguard; t = sendguard.runner_token();"
             "r = subprocess.run([%r, sys.executable, '-c', %r], env=dict(os.environ, SMM_RUNNER_TOKEN=t), capture_output=True,"
             " text=True); print(r.stdout)") % (str(fake), check)
    p = subprocess.run([sys.executable, "-c", agent], env=e, capture_output=True, text=True, timeout=60)
    assert "WHY=under a Claude Code process" in p.stdout, p.stdout + p.stderr      # an agent's claude below the runner
    assert sendguard_is_in_every_sender()


def sendguard_is_in_every_sender() -> bool:
    for f in ("05_Facebook/tools/fb_publish_api.py", "06_LinkedIn/tools/li_publish_api.py", "04_YouTube/tools/yt_upload.py",
              "02_Common_Teams/engine/smm_core/postiz_publish.py", "06_LinkedIn/tools/li_host_yes.py"):
        if "sendguard" not in (REPO / f).read_text():
            return False
    return True


def test_r2_a_forged_row_in_any_signed_ledger_is_told(tmp_path):
    from smm_core import approval, lost_answer
    d = _ig(tmp_path, "r2f").parent / "facebook"
    (d / "board").mkdir(parents=True)
    k = lost_answer.post_key("aa" * 32)
    lost_answer.record(d, k, "postiz", "start")                                  # unsigned by design: not told
    lost_answer.record(d, k, "owner", "owner_resend", "x")
    r = [x for x in approval.fileio.read_rows(d / lost_answer.LEDGER) if x["event"] == "owner_resend"][0]
    _raw_append(d / lost_answer.LEDGER, lost_answer.LEDGER_FIELDS, r)              # replayed
    assert approval.foreign_rows(d.parent) == {"facebook/board/send_attempts.csv": 1}


def test_r2b_a_wake_after_more_than_30_hours_reports_every_dropped_day_and_runs_today(tmp_path, monkeypatch):
    """Round 2 B LOW: the PC was off from Friday 20:05 to Sunday 10:05 (38 h), and once to Monday 03:05 (55 h). Friday's
    daily update ran. At 38 h Saturday's is still inside its 30 h window: open and run first. At 55 h Saturday's window
    has passed: told as dropped (never silent), and Sunday's is the open one. The day that ran is never run again."""
    import json
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from smm_core import cue, platforms, runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    ist = ZoneInfo("Asia/Kolkata")
    job = next(j for j in runner.jobs() if j["id"] == "daily-update")
    state = {"started": "2027-01-10T09:00:00+05:30",
             "jobs": {"daily-update": {"status": "ok", "last_ok": "2027-01-15T20:02:00+05:30", "last_run": "2027-01-15T20:02:00+05:30"}}}
    (acc / "instagram" / "board" / "runner_state.json").write_text(json.dumps(state))
    p = platforms.get("instagram")
    for wake, open_day, dropped_day in ((datetime(2027, 1, 17, 10, 5, tzinfo=ist), "2027-01-16", None),
                                        (datetime(2027, 1, 18, 3, 5, tzinfo=ist), "2027-01-17", "2027-01-16")):
        cue._STATE.clear()
        ls = runner.late_slot(job, wake)
        assert ls is not None and ls.date().isoformat() == open_day, (wake, ls)
        assert "daily-update" in [j for _, j in cue.yesterday_open("a", p, wake)]
        dropped = [d for j, d in cue.protected_dropped("a", p, wake) if j == "daily-update"]
        assert (dropped_day in dropped) if dropped_day else not dropped, (wake, dropped)
        assert "2027-01-15" not in dropped


# ---------- full system round 3 (A: owner PIN signatures; C; B) ----------

OWNER_PIN = "owner-test-pin-7"
OWNER_PIN2 = "second-owner-pin-9"


def _owner_acc(tmp_path, name="r3"):
    from smm_core import approval, owner
    acc = tmp_path / "accounts" / name
    ig = acc / "instagram"
    (ig / "board").mkdir(parents=True)
    approval._KEYS.clear()
    approval._CACHE.clear()
    owner.lock()
    return acc, ig


def test_r3_the_hmac_key_alone_never_grants_a_yes_in_owner_mode(tmp_path):
    """Round 3 FR3-M1: CUE's session can run Python as the owner's user, read the ledger key and write a perfectly
    chained yes. Grants now also need the owner's Schnorr signature (his PIN, typed in his terminal; never stored). A
    yes CUE records is a request until `smm.approve sign`."""
    from smm_core import approval, chain, fileio, owner
    acc, ig = _owner_acc(tmp_path)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    assert owner.set_pin(acc, OWNER_PIN) == "set"
    assert any(r["kind"] == "owner_key" for r in fileio.read_rows(approval.ledger_path(ig)))      # the marker row
    owner.lock()
    approval._write(ig, dict(_row("ab" * 32), kind="reply"))                      # CUE's recorded chat word
    assert not approval.valid_yes(ig, "ab" * 32, t)
    req = approval.requests(acc, t)
    assert [r["row"]["sha256"] for r in req] == ["ab" * 32]
    key = approval._key(ig)                                                       # a forger with the HMAC key
    rows = fileio.read_rows(approval.ledger_path(ig))
    forged = dict(_row("cd" * 32), kind="reply", okey=owner.fp("r3"), osig="1.2", seq=str(len(rows) + 1), prev=rows[-1]["mac"])
    forged["mac"] = chain.mac(key, approval.FIELDS, forged, approval._ident(approval.ledger_path(ig)))
    _raw_append(approval.ledger_path(ig), approval.FIELDS, forged)
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "cd" * 32, t)                               # chained, HMAC-valid, still no yes
    assert not owner.unlock("r3", "wrong-pin-123")
    assert owner.unlock("r3", OWNER_PIN)
    items = approval.requests(acc, t)
    assert {i["row"]["sha256"] for i in items} == {"ab" * 32, "cd" * 32}           # the owner SEES the forged one too
    out = approval.sign_requests(acc, [i for i in items if i["row"]["sha256"] == "ab" * 32], t)
    assert any(x.startswith("SIGNED") for x in out), out
    assert approval.valid_yes(ig, "ab" * 32, t)["by"] == owner.BY
    owner.lock()
    approval._write(ig, _row("ab" * 32, "no"))                                    # a no needs no PIN (safe direction)
    assert not approval.valid_yes(ig, "ab" * 32, t)


def test_r3_a_reanchor_or_a_new_key_needs_the_owners_pin(tmp_path):
    from smm_core import approval, fileio, owner
    acc, ig = _owner_acc(tmp_path, "r3b")
    owner.set_pin(acc, OWNER_PIN)
    for s in ("a1", "b2"):
        approval._write(ig, _row(s * 32))
    p = approval.ledger_path(ig)
    rows = fileio.read_rows(p)
    fileio.write_rows(p, approval.FIELDS, rows[:-1])                              # cut back
    approval._CACHE.clear()
    assert approval.blocked(ig)
    owner.lock()
    with pytest.raises(approval.Refused, match="PIN"):
        approval.confirm_ledger(ig, "cue")                                         # CUE's Python: refused
    with pytest.raises(approval.Refused, match="PIN"):
        approval.key_file(ig).write_text("")
        approval._KEYS.clear()
        approval.new_key(ig, "cue")
    assert owner.unlock("r3b", OWNER_PIN)
    approval.new_key(ig, "owner")                                                 # corrupt key: guided recovery
    assert list(approval.key_file(ig).parent.glob("r3b.key.bad-*"))


def test_r3_an_empty_key_file_is_reported_and_recoverable(tmp_path):
    """Round 3 C3-2: a crash left the key file empty: every decision blocked and ledger-new-key refused ('exists')."""
    from smm_core import approval
    acc, ig = _owner_acc(tmp_path, "r3c")
    approval._write(ig, _row())
    approval.key_file(ig).write_text("")
    approval._KEYS.clear()
    approval._CACHE.clear()
    assert approval.key_state(ig) == "corrupt" and "NEED LEDGER_KEY" in approval.blocked(ig)
    assert any("empty or unreadable" in x for x in approval.ledger_problems(acc))
    approval.new_key(ig, "owner")                                                 # no owner PIN set: the terminal guard
    assert approval.key_state(ig) == "ok" and not approval.blocked(ig)


def test_r3_a_deleted_owner_key_blocks_instead_of_falling_back(tmp_path):
    from smm_core import approval, owner
    acc, ig = _owner_acc(tmp_path, "r3d")
    owner.set_pin(acc, OWNER_PIN)
    owner.key_path("r3d").unlink()
    owner.lock()
    approval._CACHE.clear()
    assert "OWNER KEY MISSING" in approval.blocked(ig)
    assert any("OWNER KEY MISSING" in x for x in approval.todo_top(acc))


def test_r3_an_owner_resend_needs_his_pin_in_owner_mode(tmp_path):
    from smm_core import approval, lost_answer, owner
    acc, _ = _owner_acc(tmp_path, "r3e")
    d = acc / "facebook"
    (d / "board").mkdir(parents=True)
    owner.set_pin(acc, OWNER_PIN)
    owner.lock()
    k = lost_answer.post_key("ef" * 32)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    lost_answer.record(d, k, "owner", "owner_resend", "owner (owner-chat): resend")    # CUE's word only
    assert not lost_answer.may_send(d, k)
    assert [r["key"] for r in lost_answer.resend_requests(d)] == [k]
    owner.unlock("r3e", OWNER_PIN)
    approval.sign_requests(acc, approval.requests(acc))
    assert lost_answer.may_send(d, k) and not lost_answer.resend_requests(d)


def test_r3_cutting_the_unsigned_start_rows_is_caught(tmp_path):
    """FR3-M1: start/lost rows were plain rows; deleting them from both copies made a lost post look never tried."""
    from smm_core import approval, fileio, lost_answer
    acc, _ = _owner_acc(tmp_path, "r3f")
    d = acc / "facebook"
    (d / "board").mkdir(parents=True)
    k = lost_answer.post_key("aa" * 32)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    for f in (lost_answer.LEDGER, lost_answer.LEDGER_COPY):
        fileio.write_rows(d / f, lost_answer.LEDGER_FIELDS, [])
    assert not lost_answer.may_send(d, k) or lost_answer.ledger_state(d, k) != ""
    assert any("send_attempts" in x and "BLOCKED" in x for x in approval.ledger_problems(acc))


def test_r3_compact_never_drops_a_decision_written_while_it_runs(tmp_path):
    """FR3-L2 / C3-1: compact read the ledger before taking the lock; an owner 'no' appended meanwhile was lost."""
    import threading
    from smm_core import approval, chain, fileio
    acc, ig = _owner_acc(tmp_path, "r3g")
    old = "2026-10-01T10:00:00+00:00"
    approval._write(ig, dict(_row("11" * 32), at=old, expires_at="2026-10-03T10:00:00+00:00"))
    approval._write(ig, dict(_row("ab" * 32), at="2027-01-04T10:00:00+00:00"))
    p = approval.ledger_path(ig)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    lock = chain._Lock(p)
    lock.__enter__()
    res = {}
    th = threading.Thread(target=lambda: res.setdefault("n", approval.compact(ig, t)))
    th.start()
    __import__("time").sleep(0.3)
    key = approval._key(ig)                                         # the owner's no, written while compact waits
    good, _, (sq, last) = chain.verify(key, approval.FIELDS, fileio.read_rows(p), None, approval._ident(p))
    no = {k: "" for k in approval.FIELDS} | _row("ab" * 32, "no") | {"at": "2027-01-04T11:00:00+00:00", "seq": str(sq + 1), "prev": last}
    no["mac"] = chain.mac(key, approval.FIELDS, no, approval._ident(p))
    fileio.append_row(p, approval.FIELDS, no)
    chain.tip_write(approval._acct(ig), approval._chain_name(p), sq + 1, no["mac"])
    lock.__exit__()
    th.join(30)
    approval._CACHE.clear()
    assert res.get("n") == 1 and not approval.blocked(ig)
    assert approval.latest(ig, "ab" * 32)["decision"] == "no" and not approval.valid_yes(ig, "ab" * 32, t)


def test_r3_a_chain_copied_to_another_platform_never_verifies_even_in_cloud(tmp_path, monkeypatch):
    import shutil
    from smm_core import approval, fileio
    acc, ig = _owner_acc(tmp_path, "r3h")
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, _row())
    li = acc / "linkedin"
    (li / "board").mkdir(parents=True)
    shutil.copy(approval.ledger_path(ig), approval.ledger_path(li))
    approval._CACHE.clear()
    assert approval.valid_yes(ig, "ab" * 32, t) and not approval.valid_yes(li, "ab" * 32, t)
    approval._write(ig, _row("ab" * 32, "no"))                                      # cloud: a cut-back is caught too
    rows = fileio.read_rows(approval.ledger_path(ig))
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, rows[:1])
    approval._CACHE.clear()
    assert approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)
    assert (acc / ".ledger_tips").is_dir()


def test_r3_a_lost_key_with_only_attempt_rows_is_never_replaced_in_silence(tmp_path):
    """C3-3: _has_signed_rows looked at four files; a lost key with only signed attempt rows was silently replaced."""
    from smm_core import approval, lost_answer
    acc, _ = _owner_acc(tmp_path, "r3i")
    d = acc / "facebook"
    (d / "board").mkdir(parents=True)
    lost_answer.record(d, lost_answer.post_key("aa" * 32), "postiz", "start")
    approval.key_file(d).unlink()
    approval._KEYS.clear()
    assert approval._has_signed_rows(d) and approval._key(d, create=True) == b""


def test_r3_an_agent_run_never_gets_the_key_or_writes_a_signed_row(tmp_path, monkeypatch):
    from smm_core import approval, chain
    acc, ig = _owner_acc(tmp_path, "r3j")
    approval._write(ig, _row())                                                     # key exists, cached
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    assert approval._key(ig) == b""
    with pytest.raises(PermissionError):
        chain.append(approval.ledger_path(ig), approval.FIELDS, _row("cd" * 32), b"k" * 32, "x", "y")


def test_r3_a_dead_writers_lock_is_broken_and_a_timeout_is_a_refusal(tmp_path, monkeypatch):
    """C3-6, as changed by round 4 (C4-2/C4-7): the lock is held by the OS on an open handle; a dead writer's lock file
    never blocks, and a lock another holder keeps past the wait is a refusal (no traceback)."""
    from smm_core import approval, chain
    acc, ig = _owner_acc(tmp_path, "r3k")
    approval._write(ig, _row())
    lk = Path(str(approval.ledger_path(ig)) + ".lock")
    lk.write_text("999999")                                                          # what a dead writer left
    import time
    t0 = time.time()
    approval._write(ig, _row("cd" * 32))
    assert time.time() - t0 < 5
    import threading                                                                 # round 7: the lock is re-entrant
    held = chain._Lock(approval.ledger_path(ig))                                     # in ONE thread, so the other
    go, done = threading.Event(), threading.Event()                                  # holder is another thread

    def hold():
        with held:
            go.set()
            done.wait(30)
    th = threading.Thread(target=hold)
    th.start()
    go.wait(10)
    real = chain.time.time
    step = [0]

    def later():                                                                     # each look is 100 s later:
        step[0] += 100                                                               # the 60 s wait is over at once
        return real() + step[0]
    monkeypatch.setattr(chain.time, "time", later)
    try:
        with pytest.raises(approval.Refused):
            approval._write(ig, _row("ef" * 32))
    finally:
        monkeypatch.setattr(chain.time, "time", real)
        done.set()
        th.join(10)


def test_r3_the_stop_lines_open_every_to_do(tmp_path, monkeypatch):
    """C3-7: the docs say To do STARTS with STOP; runner put 'Sends REFUSED' first, CUE put it under a team heading."""
    from smm_core import approval, messages
    acc, ig = _owner_acc(tmp_path, "r3l")
    approval._write(ig, _row())
    approval.key_file(ig).unlink()
    approval._KEYS.clear()
    approval._CACHE.clear()
    top = approval.todo_top(acc)
    assert top and "STOP" in top[0] and messages.M("runner.owner_pin_unset", p0="r3l") in top
    src = Path(approval.__file__).with_name("runner.py").read_text()
    i = src.index('lines += ["", "## " + M("report.todo")]')
    assert src.index("approval.todo_top(acc.dir, now)", i) < src.index("SEND_REFUSED", i)
    assert "top + [" in Path(approval.__file__).with_name("cue.py").read_text()


def test_r3_sendguard_binds_the_token_to_the_runners_start_time_and_refuses_orphans(tmp_path):
    import os
    fake = tmp_path / "bin" / "claude"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\n\"$@\"\n")
    fake.chmod(0o755)
    e = {k: v for k, v in os.environ.items() if k not in ("SMM_RUNNER_TOKEN", "SMM_RUNNER_PY", "SMM_AGENT_RUN", "CLAUDECODE")}
    e["PYTHONPATH"] = str(ENGINE)
    check = "from smm_core import sendguard; print('WHY=' + sendguard.why_refused())"
    forge = ("import os, subprocess, sys; from smm_core import sendguard; d = sendguard._token_dir(); d.mkdir(parents=True, exist_ok=True);"
             "(d / f'{os.getpid()}.token').write_text('abc 1');"
             "r = subprocess.run([sys.executable, '-c', %r], env=dict(os.environ, SMM_RUNNER_TOKEN=f'{os.getpid()}:abc'),"
             " capture_output=True, text=True); print(r.stdout)") % check
    p = subprocess.run([str(fake), sys.executable, "-c", forge], env=e, capture_output=True, text=True, timeout=60)
    assert "WHY=under a Claude Code" in p.stdout, p.stdout + p.stderr              # wrong start time: no runner
    orphan = ("import os, subprocess, sys, time; r = subprocess.Popen(['setsid', '-f', sys.executable, '-c', "
              "%r + ' > ' + %r], env=dict(os.environ, CLAUDECODE='')); r.wait(); time.sleep(2)") % (
        "import subprocess; open(%r, 'w').write(subprocess.run([__import__('sys').executable, '-c', %r], capture_output=True, text=True).stdout)"
        % (str(tmp_path / "orphan.txt"), check), "")
    if __import__("shutil").which("setsid"):
        code = ("import os, sys; from smm_core import sendguard; os.environ['CLAUDECODE'] = '';"
                "sendguard._parent = lambda pid: (1, '') ; print('WHY=' + sendguard.why_refused())")
        p = subprocess.run([sys.executable, "-c", code], env=e, capture_output=True, text=True, timeout=60)
        assert "WHY=under a Claude Code" in p.stdout or "WHY=from" in p.stdout, p.stdout + p.stderr
    assert orphan


def test_r3_media_store_entries_of_deleted_media_are_pruned(tmp_path, monkeypatch):
    import os
    import time
    from smm_core import host, runner
    monkeypatch.setenv("SMM_HOME", str(tmp_path / "smmhome"))
    runner._MK.clear()
    f = tmp_path / "m.jpg"
    f.write_bytes(os.urandom(1000))
    kept = runner.media_keep(f, f.stat())
    assert kept and kept.is_file()
    f.unlink()
    os.utime(kept, (time.time() - 40 * 86400,) * 2)
    assert runner.media_keep_prune() == 1 and not kept.exists()
    assert host.app_home() == tmp_path / "smmhome"


def _ist(s):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.fromisoformat(s).replace(tzinfo=ZoneInfo("Asia/Kolkata"))


def test_r3b_a_day_dropped_in_a_long_sleep_stays_reported_after_the_next_days_late_run(tmp_path, monkeypatch):
    """R3-M2: protected_dropped took 'last_ok >= slot' as done, so once the next day's late run had run, the older
    dropped day vanished from the report. The runner now records the DAY each run was for (done_days)."""
    import json
    from smm_core import cue, platforms
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    st = {"started": "2027-01-01T09:00:00+05:30",
          "jobs": {"daily-update": {"status": "ok", "last_ok": "2027-01-12T04:10:00+05:30", "done_days": ["2027-01-09", "2027-01-11"]}}}
    (acc / "instagram" / "board" / "runner_state.json").write_text(json.dumps(st))
    cue._STATE.clear()
    p = platforms.get("instagram")
    assert ("daily-update", "2027-01-10") in cue.protected_dropped("a", p, _ist("2027-01-12T05:05"))


def test_r3b_a_late_catch_up_outside_the_slot_window_is_dated_for_its_slot_day():
    """R3-M3: a 09:05 catch-up of yesterday's 20:00 update wrote today's file (then overwritten by today's run)."""
    from smm_core import runner
    job = next(j for j in runner.jobs() if j["id"] == "daily-update")
    assert runner.slot_day(job, _ist("2027-01-17T09:05")).isoformat() == "2027-01-16"
    assert runner.out_patterns(job, None, _ist("2027-01-17T09:05"))[0].endswith("2027-01-16.md")
    assert runner.slot_day(job, _ist("2027-01-17T20:05")).isoformat() == "2027-01-17"


def test_r3b_a_state_reset_to_the_first_run_keeps_a_start_time(tmp_path, monkeypatch):
    """R3-M4: a double-damage reset wrote no 'started', which switched late and dropped updates off for good."""
    import json
    from smm_core import runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a").mkdir(parents=True)
    (tmp_path / "accounts" / "a" / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    a = runner.Account("a", tmp_path)
    a.board.mkdir(parents=True)
    a.state_file.write_text("{ broken")
    runner.backup_of(a.state_file).write_text("{ broken too")
    s = a.state()
    assert s.get("started") and s.get("first_run_pending")


def test_r3b_a_late_line_says_the_pc_was_off_when_it_was(tmp_path, monkeypatch):
    import json
    from smm_core import cue, platforms
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    (acc / "instagram" / "board" / "runner_state.json").write_text(json.dumps(
        {"offline": [{"from": "2027-01-11T19:05:00+05:30", "to": "2027-01-12T04:05:00+05:30"}]}))
    cue._STATE.clear()
    assert cue._slept_through("a", platforms.get("instagram"), "2027-01-11")
    assert not cue._slept_through("a", platforms.get("instagram"), "2027-01-10")


def test_r3b_runs_log_and_the_approval_queue_do_not_grow_for_ever(tmp_path, monkeypatch):
    import json
    from smm_core import approval, fileio, runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a").mkdir(parents=True)
    (tmp_path / "accounts" / "a" / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    a = runner.Account("a", tmp_path)
    (a.ig / "logs").mkdir(parents=True)
    rows = [{"time": f"2026-11-{d:02d}T10:00+05:30", "job": "x", "kind": "ai", "ok": "1"} for d in range(1, 29)] + \
           [{"time": "2027-01-20T10:00+05:30", "job": "x", "kind": "ai", "ok": "1"}]
    fileio.write_rows(a.ig / "logs" / "runs.csv", runner.RUN_FIELDS, rows)
    assert runner.rotate_runs(a, _ist("2027-01-20T12:00")) == 28
    assert len(fileio.read_rows(a.ig / "logs" / "runs.csv")) == 1 and (a.ig / "logs" / "runs_archive" / "runs_202611.csv").exists()
    (a.ig / "board").mkdir(parents=True, exist_ok=True)
    approval._save_seen(a.ig, {"f" * 64: {"first_seen": "2026-12-01T00:00:00+00:00", "id": "P-x"}})
    item = {"sha256": "f" * 64, "id": "P-x"}
    approval._first_seen(a.ig, [], fileio.parse_time("2027-01-20T00:00:00+00:00"), [item])    # decided, file still there
    assert "f" * 64 not in approval._load_seen(a.ig)


# ---------- full system round 4 (A FR4-M1/M2/L2, C C4-1..C4-8) ----------

def _signed(tmp_path, name):
    from smm_core import owner
    acc, ig = _owner_acc(tmp_path, name)
    owner.set_pin(acc, OWNER_PIN)
    return acc, ig


def _rechain(ig, row):
    """What a CUE-side process with the HMAC key does: append an old row as a NEW valid chain link."""
    from smm_core import approval, chain
    p = approval.ledger_path(ig)
    return chain.append(p, approval.FIELDS, {k: row.get(k, "") for k in approval.FIELDS if k not in ("seq", "prev", "mac")},
                        approval._key(ig), approval._acct(ig), approval._chain_name(p), None, None, approval._ident(p))


def test_r4_an_old_signed_yes_rechained_after_the_owners_no_never_counts(tmp_path):
    """FR4-M1 / C4-1: the owner's signature did not say where the row stood; CUE re-appended his old signed yes after his
    'no' with the HMAC key and it counted. Signed rows now carry the item's sequence number and the hash of its previous
    signed decision, and a yes older than the newest 'no' never counts."""
    from smm_core import approval, fileio, owner
    acc, ig = _signed(tmp_path, "r4a")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))       # signed yes (#1)
    yes = dict(approval.ledger(ig).latest("ab" * 32))
    assert yes["okey"].endswith(":1:") and approval.valid_yes(ig, "ab" * 32, t)
    approval._write(ig, dict(_row("ab" * 32, "no"), kind="reply", at="2027-01-04T11:00:00+00:00"))  # signed no (#2)
    owner.lock()
    _rechain(ig, yes)                                                                 # the replay
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)
    approval._write(ig, dict(_row("cd" * 32), kind="reply"))                           # CUE's own 'no' (unsigned) also wins
    owner.unlock("r4a", OWNER_PIN)
    approval._write(ig, dict(_row("ef" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))
    yes2 = dict(approval.ledger(ig).latest("ef" * 32))
    owner.lock()
    approval._write(ig, dict(_row("ef" * 32, "no"), kind="reply", at="2027-01-04T11:00:00+00:00"))
    _rechain(ig, yes2)
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ef" * 32, t)


def test_r4_a_rewrite_that_drops_a_signed_no_is_held_as_tampering(tmp_path):
    """The high-water mark: a ledger rewritten and re-anchored without the owner's signed 'no' still holds the item."""
    from smm_core import approval, chain, fileio
    acc, ig = _signed(tmp_path, "r4b")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))
    approval._write(ig, dict(_row("ab" * 32, "no"), kind="reply", at="2027-01-04T11:00:00+00:00"))
    approval.ledger(ig)
    p = approval.ledger_path(ig)
    rows = [r for r in fileio.read_rows(p) if r.get("decision") != "no"]             # the no removed, then re-chained
    rows = approval.resign_rows(ig, rows)
    fileio.write_rows(p, approval.FIELDS, rows)
    approval._CACHE.clear()
    assert not approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)      # held
    assert any("TAMPERING" in x for x in approval.todo_top(acc))
    assert chain                                                                     # (anchors re-written: still caught)


def test_r4_an_owner_resend_is_single_use(tmp_path):
    """C4-1 (resend): a signed owner_resend appended again after the next attempt opened one more create (a duplicate)."""
    from smm_core import approval, lost_answer, owner
    acc, _ = _signed(tmp_path, "r4c")
    d = acc / "facebook"
    (d / "board").mkdir(parents=True)
    k = lost_answer.post_key("aa" * 32)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    lost_answer.record(d, k, "owner", "owner_resend", "owner: resend")                 # signed (PIN unlocked)
    old = {f: [r for r in approval.fileio.read_rows(d / f) if r["event"] == "owner_resend"][0]
           for f in (lost_answer.LEDGER, lost_answer.LEDGER_COPY)}
    assert lost_answer.may_send(d, k)
    lost_answer.record(d, k, "postiz", "start")
    lost_answer.record(d, k, "postiz", "lost")
    owner.lock()
    for f, r in old.items():                                                         # re-chained with the HMAC key
        approval.signed_append(d, d / f, lost_answer.LEDGER_FIELDS, {x: r.get(x, "") for x in lost_answer.LEDGER_FIELDS
                                                                       if x not in ("seq", "prev", "mac")})
    assert not lost_answer.may_send(d, k)


def test_r4_an_extra_key_written_into_the_owner_key_file_is_rejected(tmp_path):
    """FR4-M2 / C4-3: any key listed in the file was accepted (the cert was never checked); a key inserted BEFORE the
    owner's left the fingerprint unchanged. Now the key list is a certified chain, confirmed by the current key."""
    import json
    from smm_core import approval, owner, schnorr
    acc, ig = _signed(tmp_path, "r4d")
    t = approval.fileio.parse_time("2027-01-04T12:00:00+00:00")
    x = schnorr.derive("attacker-pin-123456", b"s" * 16, owner.LABEL)
    y = schnorr.public(x)
    evil = {"pub": f"schnorr2$17${(b's' * 16).hex()}${y:x}", "fp": schnorr.fingerprint(y), "at": "2027-01-01T00:00:00+00:00",
            "how": "set", "by": "x", "cert": ""}
    p = owner.key_path("r4d")
    d = json.loads(p.read_text())
    good = dict(d)
    d["keys"] = [evil] + d["keys"]
    p.write_text(json.dumps(d))
    row = dict(_row("ab" * 32), kind="reply", okey=f"{evil['fp']}:1:")
    row["osig"] = schnorr.sign(x, owner.msg("r4d", ig, "approvals", approval.FIELDS, row))
    assert not owner.row_ok("r4d", ig, "approvals", approval.FIELDS, row)
    approval._CACHE.clear()
    assert "REJECTED" in approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)
    d["keys"] = good["keys"] + [dict(evil, how="changed", cert="1.2")]               # appended with a fake cert
    p.write_text(json.dumps(d))
    approval._CACHE.clear()
    assert "REJECTED" in approval.blocked(ig)
    p.write_text(json.dumps(good))
    approval._CACHE.clear()
    assert "NOT RE-SEALED" in approval.blocked(ig)        # round 7: the seal problem it caused needs his signed reseal
    owner.unlock("r4d", OWNER_PIN)
    approval.reseal(acc, "owner")
    owner.lock()
    approval._CACHE.clear()
    assert not approval.blocked(ig)


def test_r4_a_reset_is_loud_holds_sends_until_confirmed_and_retires_the_old_key(tmp_path):
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r4e")
    approval.todo_top(acc)                                                           # the first key is recorded
    old_fp = owner.combined_fp("r4e")
    assert owner.set_pin(acc, OWNER_PIN2) == "reset"
    owner.lock()
    approval._CACHE.clear()
    assert "OWNER KEY CHANGED" in approval.blocked(ig)                               # nothing counts until confirmed
    top = "\n".join(approval.todo_top(acc))
    assert "OWNER KEY CHANGED" in top and old_fp in top and owner.combined_fp("r4e") in top
    assert owner.unlock("r4e", OWNER_PIN2)
    owner.confirm("r4e")
    approval._CACHE.clear()
    assert not approval.blocked(ig)
    ks = owner.accepted("r4e")[0]
    late = dict(_row("ab" * 32), kind="reply", at="2099-01-01T00:00:00+00:00", okey=f"{ks[0]['fp']}:1:", osig="1.1")
    assert not owner.row_ok("r4e", ig, "approvals", approval.FIELDS, late)           # the old key is retired after it


def test_r4_a_swapped_key_file_is_caught_by_the_ledgers_marker(tmp_path):
    import shutil
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r4f")
    other, _ = _owner_acc(tmp_path / "o", "r4f")
    shutil.copy(owner.key_path("r4f"), tmp_path / "keep.json")
    owner.key_path("r4f").unlink()
    owner.set_pin(other, OWNER_PIN2)                                                 # a fresh, self-confirmed key file
    approval._CACHE.clear()
    assert "SWAPPED" in approval.blocked(ig)


def test_r4_without_an_owner_pin_a_reanchor_is_loud_and_the_install_check_warns(tmp_path):
    from smm_core import approval, fileio, setup_tools
    acc, ig = _owner_acc(tmp_path, "r4g")
    approval._write(ig, _row())
    approval._write(ig, _row("cd" * 32))
    rows = fileio.read_rows(approval.ledger_path(ig))
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, rows[:1])
    approval._CACHE.clear()
    approval.confirm_ledger(ig, "someone")
    assert any("RE-ANCHORED" in x for x in approval.todo_top(acc))
    assert "WARN OWNER_PIN" in setup_tools.owner_pin_warning("r4g")


def test_r4_a_pty_is_not_proof_of_a_person_script_1(tmp_path, monkeypatch):
    """FR4-L2: script(1) gives a terminal. Without an owner PIN the re-anchor goes through, but loudly; with the PIN set,
    the same pty reaches the PIN prompt and nothing more."""
    import os
    import shutil
    if not shutil.which("script"):
        pytest.skip("no script(1) here")
    from smm_core import approval, fileio, owner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc, ig = _owner_acc(tmp_path, "r4h")
    approval._write(ig, _row())
    approval._write(ig, _row("cd" * 32))
    rows = fileio.read_rows(approval.ledger_path(ig))
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, rows[:1])
    e = dict(os.environ, PYTHONPATH=str(ENGINE), SMM_ROOT=str(tmp_path))
    cmd = f"'{sys.executable}' -m smm_core.approve --account r4h ledger-confirm"
    p = subprocess.run(["script", "-qec", cmd, "/dev/null"], input="CONFIRM\n", env=e, cwd=REPO / "03_Instagram",
                       capture_output=True, text=True, timeout=120)
    approval._CACHE.clear()
    approval._KEYS.clear()
    assert any("RE-ANCHORED" in x for x in approval.todo_top(acc)), p.stdout + p.stderr
    owner.set_pin(acc, OWNER_PIN)
    rows = fileio.read_rows(approval.ledger_path(ig))
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, rows[:-1])
    p = subprocess.run(["script", "-qec", cmd, "/dev/null"], input="CONFIRM\nnot-the-pin-0000\n", env=e,
                       cwd=REPO / "03_Instagram", capture_output=True, text=True, timeout=120)
    approval._CACHE.clear()
    assert approval.blocked(ig), p.stdout                                            # still blocked: the PIN is the gate


def test_r4_the_ledger_lock_never_signals_a_process_on_windows(tmp_path, monkeypatch):
    """C4-2: os.kill(pid, 0) terminates the process on Windows. The lock now uses OS file locks, and its fallback asks
    host.pid_alive (OpenProcess on Windows). Simulated: no fcntl/msvcrt, os.name 'nt', os.kill must never be called."""
    import builtins
    import ctypes
    import os
    import types
    from smm_core import chain, host
    real_alive = host.pid_alive
    real_import = builtins.__import__

    def no_flock(name, *a, **k):
        if name in ("fcntl", "msvcrt"):
            raise ImportError(name)
        return real_import(name, *a, **k)
    monkeypatch.setattr(builtins, "__import__", no_flock)
    monkeypatch.setattr(os, "kill", lambda *a: (_ for _ in ()).throw(AssertionError("os.kill called")))
    calls = []
    k32 = types.SimpleNamespace(OpenProcess=lambda *a: calls.append("open") or 0, GetExitCodeProcess=lambda *a: 0,
                                CloseHandle=lambda *a: 0)
    monkeypatch.setattr(ctypes, "windll", types.SimpleNamespace(kernel32=k32), raising=False)
    monkeypatch.setattr(host, "pid_alive", lambda pid: False)
    p = tmp_path / "x.csv"
    Path(str(p) + ".lock").write_text("424242 1.0")                                  # a dead writer's lock
    with chain._Lock(p) as lk:
        assert lk.mode == "excl"
    assert not Path(str(p) + ".lock").exists()
    src = list((ENGINE / "smm_core").glob("*.py"))
    real_name = os.name
    os.name = "nt"                                                                   # Windows: OpenProcess, no signal
    try:
        alive = real_alive(424242)
    finally:
        os.name = real_name
    assert alive is False and calls == ["open"]
    assert not [f.name for f in src if "os.kill(pid, 0)" in f.read_text() and f.name != "host.py"]


def test_r4_a_key_file_asking_for_a_huge_kdf_is_a_bad_key_not_a_traceback(tmp_path):
    import json
    from smm_core import owner
    acc, ig = _signed(tmp_path, "r4i")
    p = owner.key_path("r4i")
    d = json.loads(p.read_text())
    parts = d["keys"][0]["pub"].split("$")
    d["keys"][0]["pub"] = "$".join([parts[0], "20", parts[2], parts[3]])
    p.write_text(json.dumps(d))
    owner.lock()
    assert not owner.unlock("r4i", OWNER_PIN) and "REJECTED" in owner.problem("r4i")


def test_r4_sign_asks_about_each_request_and_skips_what_he_did_not_say(tmp_path, monkeypatch):
    """C4-4: one PIN for an unreadable list; a planted request was easy to sign by mistake."""
    import types
    from smm_core import approval, approve, owner
    acc, ig = _signed(tmp_path, "r4j")
    owner.lock()
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at=_wall(hours=-1).isoformat(timespec="seconds"),
                             expires_at=_wall(hours=47).isoformat(timespec="seconds")))   # round 9: open NOW (T9-1a)
    monkeypatch.setattr(approve, "_own_terminal", lambda: "")
    monkeypatch.setattr("builtins.input", lambda *a: "no")
    owner.unlock("r4j", OWNER_PIN)
    rc = approve._owner_cmd(types.SimpleNamespace(cmd="sign", account="r4j"), ig, None)
    assert rc == 0 and approval.requests(acc)                                        # skipped: still a request


def _bulk_signed(tmp_path, name, n, live=None):
    """n owner-signed rows, built fast for the benchmark (one nonce for all: test data only, never in the code). live:
    how many of them are still a valid yes (the rest is history whose yes ran out), None = all."""
    from smm_core import approval, fileio, owner, schnorr
    acc, ig = _signed(tmp_path, name)
    x = owner._UNLOCKED[name][0]
    f = owner.fp(name)
    k = 12345678901234567890
    r0 = schnorr.gpow(k)
    rows = [r for r in fileio.read_rows(approval.ledger_path(ig))]
    for i in range(n):
        row = dict(_row(f"{i:064x}"), kind="reply", path=f"x#{i}", okey=f"{f}:1:")
        if live is not None and i >= live:
            row.update(at="2026-11-01T10:00:00+00:00", expires_at="2026-11-03T10:00:00+00:00")   # history
        e = schnorr._h(r0, owner.msg(name, ig, "approvals", approval.FIELDS, row))
        row["osig"] = f"{e:x}.{(k + e * x) % schnorr.Q:x}"
        rows.append(row)
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, approval.resign_rows(ig, rows))
    return acc, ig


def test_r4_a_5000_row_signed_ledger_loads_fast_warm_and_verifies_fully_cold(tmp_path):
    """Round 4 B HIGH (perf): every owner-signed row cost ~0.1 s on EVERY load (pure-Python Schnorr): FB 13 s, a CUE
    report 85 s after 12 days. Now: a faster verify (cached group check, fixed-base comb, short exponent), each
    signature checked once per process, and a verified-prefix checkpoint (MAC'd, owner-only folder) so a new process
    checks only the rows after it. Generous margins."""
    import os
    import time
    from smm_core import approval, fileio
    acc, ig = _bulk_signed(tmp_path, "r4p", 5000, live=50)       # round 5: the 50 live yeses are always re-checked
    # in full (FR5-M1: the checkpoint only skips history), so a new process pays for those few, never for the history
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._CACHE.clear()
    approval._cp_path(ig).unlink(missing_ok=True)
    t0 = time.process_time()
    led = approval.ledger(ig)
    cold = time.process_time() - t0
    assert len(led.rows) >= 5000 and approval.valid_yes(ig, f"{7:064x}", t) and cold < 180, cold
    assert not approval.valid_yes(ig, f"{4000:064x}", t)                             # history: its yes ran out
    assert approval._cp_path(ig).exists()
    code = ("import time, sys; from pathlib import Path; from smm_core import approval; t0 = time.process_time(); "
            f"led = approval.ledger(Path({str(ig)!r})); print('WARM', time.process_time() - t0, led.verified_new, len(led.rows))")
    # ^ CPU time of the load in a NEW process (wall time swings 4x while ten suites share the machine)
    p = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, PYTHONPATH=str(ENGINE)), capture_output=True,
                       text=True, timeout=300)
    warm, new, n = p.stdout.split()[1:4]
    assert int(new) == 0 and int(n) >= 5000 and float(warm) < 1.0, p.stdout + p.stderr
    print("COLD", round(cold, 1), "WARM", warm)


def test_r4_a_checkpoint_that_does_not_match_means_everything_is_checked_again(tmp_path):
    import json
    from smm_core import approval, fileio
    acc, ig = _bulk_signed(tmp_path, "r4q", 30)
    approval._CACHE.clear()
    approval.ledger(ig)
    cp = json.loads(approval._cp_path(ig).read_text())
    cp["n"] = cp["n"] - 1                                                            # someone edits it
    approval._cp_path(ig).write_text(json.dumps(cp))
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert led.verified_new >= 30
    assert "checkpoint_mismatch" in (ig / "board" / "errors.csv").read_text()
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    rows = fileio.read_rows(approval.ledger_path(ig))                                # a forged row inside the prefix,
    target = [r for r in rows if r.get("kind") == "reply"][-1]                       # checkpoint forged to cover it
    target["osig"] = "1.1"
    fileio.write_rows(approval.ledger_path(ig), approval.FIELDS, approval.resign_rows(ig, rows))
    key = approval._key(ig)
    approval._CACHE.clear()
    led = approval.Ledger(fileio.read_rows(approval.ledger_path(ig)), key, ig=ig)
    d = {"n": len(led.chained), "mac": led.chained[-1]["mac"], "cfp": __import__("smm_core.owner", fromlist=["x"]).combined_fp("r4q"), "bad": []}
    d["h"] = approval._cp_mac(key, d)
    approval._cp_path(ig).write_text(json.dumps(d))
    approval._CACHE.clear()
    sha = target["sha256"]
    assert approval.full_verify(ig) and not approval.valid_yes(ig, sha, t)          # the daily check catches it: held
    assert any("TAMPERING" in x for x in approval.todo_top(acc))


def test_r4_a_new_process_checks_only_the_rows_added_since_the_checkpoint(tmp_path):
    """Report time grows with the NEW rows only: after the checkpoint, 10 more signed decisions cost 10 verifications."""
    import os
    from smm_core import approval, owner
    acc, ig = _bulk_signed(tmp_path, "r4r", 300)
    approval._CACHE.clear()
    approval.ledger(ig)
    owner.unlock("r4r", OWNER_PIN)
    for i in range(10):
        approval._write(ig, dict(_row(f"{i + 9000:064x}"), kind="reply", path=f"n#{i}"))
    owner.lock()
    import json
    assert json.loads(approval._cp_path(ig).read_text())["n"] >= 300
    code = ("from pathlib import Path; from smm_core import approval; "
            f"led = approval.ledger(Path({str(ig)!r})); print('NEW', led.verified_new)")
    out = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, PYTHONPATH=str(ENGINE)), capture_output=True,
                         text=True, timeout=300).stdout
    assert out.startswith("NEW ") and int(out.split()[1]) <= 10, out             # only rows after the checkpoint


# ---------- full system round 5 (A FR5-M1, FR5-L3) ----------

def _forge_checkpoint(ig, bad=()):
    import json
    from smm_core import approval, fileio, owner
    key = approval._key(ig)
    led = approval.Ledger(fileio.read_rows(approval.ledger_path(ig)), key, ig=ig)
    d = {"n": len(led.chained), "mac": led.chained[-1]["mac"], "cfp": owner.combined_fp(ig.parent.name), "bad": sorted(bad)}
    d["h"] = approval._cp_mac(key, d)
    approval._cp_path(ig).write_text(json.dumps(d))


def test_r5_a_forged_speed_checkpoint_never_makes_an_unsigned_yes_count(tmp_path):
    """FR5-M1 (A's repro): CUE appends a yes with an accepted fp, seq 1 and a junk signature, and writes a speed
    checkpoint MAC'd with the ledger key that covers it. The checkpoint may only skip history: every live yes is decided
    again from all its rows with every signature checked, so it never counts, is held and reported; forging it again
    after clearing the hold changes nothing."""
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r5a")
    owner.lock()
    t = _wall()                                      # round 8: relative to the real clock (a live yes NOW), so the probe
    row = dict(_row("ab" * 32), kind="reply", okey=f"{owner.fp('r5a')}:1:", osig="1.1",    # never goes stale by date
               at=_wall(hours=-1).isoformat(timespec="seconds"), expires_at=_wall(hours=47).isoformat(timespec="seconds"))
    _rechain(ig, row)
    _forge_checkpoint(ig)
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)
    assert "checkpoint_forged" in (ig / "board" / "errors.csv").read_text()
    assert any("TAMPERING" in x for x in approval.todo_top(acc))
    h = approval.hwm_load(ig)
    h["rollback"] = []                                                               # CUE clears the hold (it has the
    approval.hwm_save(ig, h)                                                         # ledger key, so it can re-seal) ...
    _forge_checkpoint(ig)                                                            # ... and forges it again
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)


def test_r5_a_forged_checkpoint_cannot_hide_the_owners_later_signed_no(tmp_path):
    from smm_core import approval, fileio, owner
    acc, ig = _signed(tmp_path, "r5b")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))
    approval._write(ig, dict(_row("ab" * 32, "no"), kind="reply", at="2027-01-04T11:00:00+00:00"))
    owner.lock()
    no_mac = fileio.read_rows(approval.ledger_path(ig))[-1]["mac"]
    _forge_checkpoint(ig, bad=[no_mac])                                              # 'his no failed its signature'
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)


def test_r5_a_genuine_checkpoint_still_speeds_up_and_still_grants(tmp_path):
    from smm_core import approval, fileio
    acc, ig = _bulk_signed(tmp_path, "r5c", 50)
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert led.verified_new == 0 and approval.valid_yes(ig, f"{3:064x}", t) and not led.cp_forged


def test_r5_tests_write_nothing_into_the_repo():
    """FR5-L3: a test wrote '\\tmp\\pytest-of-root\\...\\x.csv.lock' into the engine folder (a Windows path built on
    Linux). Nothing a test makes may land in the public repo."""
    stray = [p for p in ENGINE.iterdir() if "\\" in p.name or p.name.endswith(".lock")]
    assert not stray, stray
    assert "*.lock" in (REPO / ".gitignore").read_text().splitlines()


# ---------- full system round 5 (C C5-1b, C5-2, C5-4, C5-5) ----------

def test_r5_a_retired_key_cannot_sign_by_backdating_at(tmp_path):
    """C5-2: retirement compared the row's own `at` (signer-chosen): an old PIN could sign rows dated before the reset,
    and a change with the old PIN never retired the old key. Now a key is retired at the CHAIN POSITION of the next
    key's marker row, whatever `at` says; the other signed ledgers accept only the current key."""
    from smm_core import approval, fileio, owner, schnorr
    acc, ig = _signed(tmp_path, "r5d")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    old = owner._UNLOCKED["r5d"]
    assert owner.set_pin(acc, OWNER_PIN2, old_pin=OWNER_PIN) == "changed"           # a change, not a reset
    owner.lock()
    owner._UNLOCKED["r5d"] = old                                                    # the leaked old PIN
    row = dict(_row("ab" * 32), kind="reply", at="2020-01-01T00:00:00+00:00")       # backdated
    x, k = old
    row["okey"] = f"{k['fp']}:1:"
    row["osig"] = schnorr.sign(x, owner.msg("r5d", ig, "approvals", approval.FIELDS, row))
    owner.lock()
    _rechain(ig, row)
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, t)
    assert not owner.row_ok("r5d", ig, "send_attempts", approval.FIELDS, row)        # other ledgers: current key only


def test_r5_the_high_water_mark_is_sealed_and_owner_only(tmp_path):
    """C5-4/C5-5: the mark and the watch file were plain JSON in board/ (an agent or a shell could clear a hold), and
    the key folders were 0755. They now live in the owner-only folder (0700), MAC'd with the ledger key."""
    import json
    import stat
    from smm_core import approval, chain, fileio
    acc, ig = _signed(tmp_path, "r5e")
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))
    approval._write(ig, dict(_row("ab" * 32, "no"), kind="reply", at="2027-01-04T11:00:00+00:00"))
    approval._CACHE.clear()
    approval.ledger(ig)
    hp = approval._hwm_path(ig)
    assert hp.exists() and not str(hp).startswith(str(acc)) and stat.S_IMODE(hp.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE(chain.keydir().stat().st_mode) == 0o700
    approval._hold(ig, ["ab" * 32])                                                   # an item on hold ...
    raw = json.loads(hp.read_text())
    raw["d"]["rollback"] = []                                                         # ... released by an edit without
    hp.write_text(json.dumps(raw))                                                    # the key (C round 6 repro)
    approval._CACHE.clear()
    assert "HIGH-WATER MARK REJECTED" in approval.blocked(ig)                         # STOP, never a reset + release
    assert not approval.valid_yes(ig, "ab" * 32, fileio.parse_time("2027-01-04T10:30:00+00:00"))
    assert any("STOP" in x for x in approval.todo_top(acc))
    assert "board/ledger_hwm.json" in __import__("smm_core.runner", fromlist=["x"]).PROTECTED
    assert fileio


def test_r5_a_deleted_speed_checkpoint_is_told(tmp_path):
    """C5-1b: deleting the checkpoint after a send left no trace."""
    from smm_core import approval
    acc, ig = _bulk_signed(tmp_path, "r5f", 5)
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._CACHE.clear()
    approval.ledger(ig)                                                              # the mark notes the checkpoint
    approval._cp_path(ig).unlink()
    approval._CACHE.clear()
    approval.ledger(ig)
    assert "checkpoint_missing" in (ig / "board" / "errors.csv").read_text()
    assert any("checkpoint was deleted" in x for x in approval.todo_top(acc))


# ---------- full system round 6 (A FR6-M1, FR6-L1) ----------

def _sealed_ledger(tmp_path, name):
    from smm_core import approval
    acc, ig = _signed(tmp_path, name)
    approval._write(ig, dict(_row("ab" * 32), kind="reply", at="2027-01-04T10:00:00+00:00"))
    approval._CACHE.clear()
    approval.ledger(ig)                                                              # first load: sealed and recorded
    approval._CACHE.clear()
    assert any(r["kind"] == "owner_seal" for r in approval.ledger(ig).chained) and approval._hwm_path(ig).exists()
    return acc, ig


def test_r6_a_deleted_seal_is_stop_until_the_owner_reseals_with_his_pin(tmp_path):
    """FR6-M1: a missing high-water mark loaded as {} with no notice (keyless: delete the .hwm and .vcp, put back the old
    ledger). The ledger records that it has a seal: a missing one is STOP, and a notice in the chain says so even after
    both files are gone (FR6-L1)."""
    from smm_core import approval, fileio, owner
    acc, ig = _sealed_ledger(tmp_path, "r6a")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    owner.lock()
    approval._hwm_path(ig).unlink()
    approval._cp_path(ig).unlink(missing_ok=True)
    approval._CACHE.clear()
    assert "HIGH-WATER MARK MISSING" in approval.blocked(ig) and not approval.valid_yes(ig, "ab" * 32, t)
    top = "\n".join(approval.todo_top(acc))
    assert "STOP" in top and "high-water mark was deleted" in top
    with pytest.raises(owner.NeedPin):
        approval.reseal(acc, "cue")                                                  # never without his PIN
    owner.unlock("r6a", OWNER_PIN)
    approval.reseal(acc, "owner")
    approval._CACHE.clear()
    assert not approval.blocked(ig) and approval.valid_yes(ig, "ab" * 32, t)
    assert any(r["kind"] == "owner_reseal" and r.get("osig") for r in approval.ledger(ig).chained)


def test_r6_a_seal_copied_from_another_platform_or_account_is_rejected(tmp_path):
    import shutil
    from smm_core import approval, owner
    acc, ig = _sealed_ledger(tmp_path, "r6b")
    li = acc / "linkedin"
    (li / "board").mkdir(parents=True)
    approval._write(li, dict(_row("cd" * 32), kind="reply"))
    approval._CACHE.clear()
    approval.ledger(li)
    owner.lock()
    shutil.copy(approval._hwm_path(li), approval._hwm_path(ig))                      # LinkedIn's genuine seal
    approval._CACHE.clear()
    assert "HIGH-WATER MARK REJECTED" in approval.blocked(ig)
    other, oig = _sealed_ledger(tmp_path / "o", "r6c")                               # another account's seal
    owner.lock()
    shutil.copy(approval._hwm_path(oig), approval._hwm_path(ig))
    approval._CACHE.clear()
    assert "HIGH-WATER MARK REJECTED" in approval.blocked(ig)


def test_r6_the_owner_sees_tip_and_seal_fingerprints_in_the_update_and_the_pack(tmp_path, monkeypatch):
    from smm_core import approval, runner, setup_tools
    acc, ig = _sealed_ledger(tmp_path, "r6d")
    f = approval.freshness(acc)
    assert "instagram row" in f and "tip" in f and "seal" in f and "seal none" not in f
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("r6d", tmp_path)
    upd = ig / "board" / "updates" / "x.md"
    upd.parent.mkdir(parents=True, exist_ok=True)
    upd.write_text("# update\n")
    runner.note_freshness(a, ["board/updates/x.md"])
    assert f.split(";")[0] in upd.read_text()
    assert "approval.freshness(ig.parent)" in (ENGINE / "smm_core" / "approve.py").read_text()   # in every pack list
    monkeypatch.delenv("SMM_RUNNER_USER", raising=False)
    assert "WARNING SHARED_OS_USER" in setup_tools.owner_pin_warning("r6d")
    monkeypatch.setenv("SMM_RUNNER_USER", "smm-runner")              # round 7 FR7-L2: naming a user proves nothing
    assert "WARNING SHARED_OS_USER" in setup_tools.owner_pin_warning("r6d")


# ---------- round 6, B round 5 (R5-M2, R5-L1) ----------

def _acc_ig(tmp_path, monkeypatch):
    import json
    from smm_core import runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a").mkdir(parents=True)
    (tmp_path / "accounts" / "a" / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata",
                                                                          "platforms": {"instagram": {"enabled": True}}}))
    a = runner.Account("a", tmp_path)
    a.board.mkdir(parents=True)
    return a


def test_r6_b_a_late_pack_run_never_uses_up_the_next_days_pack(tmp_path, monkeypatch):
    """B R5-M2 (FB, 2 Jan): packaging made 2 Jan's posts at 15:05, the LATE 1 Jan pack ran at 16:05, so at the 2 Jan
    slot the pack was settled 'input unchanged' / 'waiting for packaging' and 2 Jan's pack never ran."""
    from smm_core import runner
    a = _acc_ig(tmp_path, monkeypatch)
    job = next(j for j in runner.jobs() if j["id"] == "pack")
    dep = job["after"][0]
    s = {"started": "2026-12-28T09:00:00+05:30", "redo": {}, "jobs": {
        dep: {"status": "ok", "last_ok": "2027-01-02T15:05:00+05:30", "last_run": "2027-01-02T15:05:00+05:30"},
        "pack": {"status": "ok", "last_ok": "2027-01-02T15:35:00+05:30", "last_run": "2027-01-02T15:35:00+05:30",
                 "done_days": ["2026-12-31", "2027-01-01"]}}}
    s["jobs"]["pack"]["input_sig"] = runner.input_sig(job, a, s)       # the late run saw this very input
    t = job["time"]
    at = _ist(f"2027-01-02T{int(t[:2]):02d}:{t[3:]}") + __import__("datetime").timedelta(minutes=50)
    due, why = runner.is_due(job, a, s, at)
    assert due, why
    s["jobs"]["pack"]["done_days"].append("2027-01-02")               # once the day is done: settled as before
    s["jobs"]["pack"]["last_ok"] = s["jobs"]["pack"]["last_run"] = at.isoformat()
    assert not runner.is_due(job, a, s, at + __import__("datetime").timedelta(minutes=30))[0]


def test_r6_b_a_day_whose_pack_folder_has_posts_is_not_said_to_have_made_nothing(tmp_path, monkeypatch):
    import json
    from smm_core import cue, messages, platforms
    a = _acc_ig(tmp_path, monkeypatch)
    d = a.ig / "pack" / "2027-W01" / "2027-01-02"
    d.mkdir(parents=True)
    for i in (1, 2):
        (d / f"post_{i}.md").write_text("x")
    p = platforms.get("instagram")
    assert cue.pack_made("a", p, "2027-01-02") == 2
    line = messages.M("cue.prot_dropped_made", p0="Instagram", p1="pack", p2="2027-01-02", p3=2)
    assert "nothing was made" not in line and "2 posts" in line
    assert "prot_dropped_made" in Path(cue.__file__).read_text() and json  # the report uses it


def test_r6_b_a_double_damage_reset_rebuilds_done_days_from_the_output_files(tmp_path, monkeypatch):
    """B R5-L1: after runner_state and its .bak were damaged ('first run'), the report said 'daily-update of 2027-01-11
    never ran' (it had, updates/2027-01-11.md exists) and the 12 Jan update ran a second time on 13 Jan."""
    import json
    from smm_core import cue, platforms, runner
    a = _acc_ig(tmp_path, monkeypatch)
    up = a.ig / "board" / "updates"
    up.mkdir(parents=True)
    for d in ("2027-01-11", "2027-01-12"):
        (up / f"{d}.md").write_text("# update\n")
    (a.ig / "checks").mkdir()
    (a.ig / "checks" / "IG_pack_2027-01-12.md").write_text("# pack\nVerdict: PASS\n")
    a.state_file.write_text("{ broken")
    runner.backup_of(a.state_file).write_text("{ broken too")
    s = runner.load_state(a.state_file, a.board / "errors.csv")
    assert s["state_restored"]["from"] == "first run"
    assert {"2027-01-11", "2027-01-12"} <= set(s["jobs"]["daily-update"]["done_days"])
    assert "2027-01-12" in s["jobs"]["pack"]["done_days"]
    job = next(j for j in runner.jobs() if j["id"] == "daily-update")
    s.setdefault("redo", {})
    due, why = runner.is_due(job, a, s, _ist("2027-01-13T10:05"))
    assert not (due and "late" in why), why                             # the 12 Jan update is not run a second time
    cue._STATE.clear()
    p = platforms.get("instagram")
    assert not [x for x in cue.protected_dropped("a", p, _ist("2027-01-13T21:05")) if x == ("daily-update", "2027-01-11")]
    (a.state_file).write_text(json.dumps({"started": "2027-01-01T09:00:00+05:30", "jobs": {}}))   # even a state with
    cue._STATE.clear()                                                   # no record: the file is the proof
    assert ("daily-update", "2027-01-11") not in cue.protected_dropped("a", p, _ist("2027-01-13T21:05"))


# ---------- round 7 (A FR7-L1, FR7-L2) ----------

def _migration_no(tmp_path, name):
    from smm_core import approval
    acc, ig = _owner_acc(tmp_path, name)
    approval._write(ig, _row("cd" * 32, "no"))                          # a "no" in migration mode (no owner PIN yet)
    approval._CACHE.clear()
    assert not approval.ledger(ig).blocked
    assert approval._hwm_path(ig).exists()                             # sealed with no owner key
    return acc, ig


def test_r7_a_first_owner_pin_after_migration_is_a_signed_transition_not_a_tamper_stop(tmp_path):
    """FR7-L1: the seal's bind names the first owner key, so the migration seal no longer fitted once the PIN was set:
    the documented setup path raised 'HIGH-WATER MARK REJECTED'. set_pin now moves each verified seal to the new bind,
    unchanged, with an owner-signed owner_reseal row."""
    import json
    from smm_core import approval, owner
    acc, ig = _migration_no(tmp_path, "r7m")
    before = approval.hwm_load(ig)
    owner.set_pin(acc, OWNER_PIN)
    owner.lock()
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert not led.blocked, led.blocked
    assert not approval.blocked(ig)
    after = approval.hwm_load(ig)
    assert not after.get("tampered") and set(json.dumps(before.get("items", {}))) <= set(json.dumps(after.get("items", {})))
    rows = [r for r in led.chained if r.get("kind") == "owner_reseal"]
    assert len(rows) == 1 and rows[0].get("osig") and "owner mode on" in rows[0]["why"]


def test_r7_a_a_seal_tampered_before_the_first_pin_still_stops(tmp_path):
    import json
    from smm_core import approval, owner
    acc, ig = _migration_no(tmp_path, "r7t")
    p = approval._hwm_path(ig)
    raw = json.loads(p.read_text())
    raw["d"] = {k: ([] if isinstance(v, list) else {} if isinstance(v, dict) else v) for k, v in raw["d"].items()}
    p.write_text(json.dumps(raw))                                      # keyless edit: holds emptied, MAC left
    owner.set_pin(acc, OWNER_PIN)
    owner.lock()
    approval._CACHE.clear()
    approval.ledger(ig)
    assert "HIGH-WATER MARK REJECTED" in approval.blocked(ig)


def test_r7_a_shared_os_user_warning_clears_only_when_the_separate_user_is_proven(tmp_path, monkeypatch):
    """FR7-L2: SMM_RUNNER_USER=<any other name> silenced the warning while everything still ran as the owner. Now it
    clears only when that user exists, owns the key folder and every board and ledger, and the current user can write
    none of them; and the warning names the right DEPLOY_TODO item."""
    import getpass
    import os
    import pwd
    import types
    from smm_core import install, setup_tools
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    board = tmp_path / "accounts" / "a" / "instagram" / "board"
    board.mkdir(parents=True)
    (board / "approvals.csv").write_text("x\n")
    home = tmp_path / "runner_home"
    (home / ".config" / "smm" / "ledger").mkdir(parents=True)
    monkeypatch.delenv("SMM_RUNNER_USER", raising=False)
    assert setup_tools.same_os_user()
    monkeypatch.setenv("SMM_RUNNER_USER", "no-such-user-r7")
    assert any("no OS user" in x for x in setup_tools.runner_user_problems())
    with monkeypatch.context() as m:
        m.setattr(getpass, "getuser", lambda: "owner")
        m.setenv("SMM_RUNNER_USER", "smm-runner")
        m.setattr(pwd, "getpwnam", lambda n: types.SimpleNamespace(pw_uid=os.getuid() + 1, pw_dir=str(home)))
        assert any("not owned by smm-runner" in x for x in setup_tools.runner_user_problems())   # files are the owner's
        m.setattr(pwd, "getpwnam", lambda n: types.SimpleNamespace(pw_uid=os.getuid(), pw_dir=str(home)))
        assert any("writable by the current user" in x for x in setup_tools.runner_user_problems())
        m.setattr(os, "access", lambda p, mode: False)                     # owned by it, not writable by CUE's user
        assert setup_tools.runner_user_problems() == [] and not setup_tools.same_os_user()
        assert "SHARED_OS_USER" not in setup_tools.owner_pin_warning("a")
    assert 'item "Separate OS user for the runner"' in setup_tools.SEP_USER_REF
    todo = (REPO / "02_Common_Teams" / "DEPLOY_TODO.md").read_text()
    sec = todo.split("## 5a.", 1)[1].split("\n## ", 1)[0]
    assert "Separate OS user for the runner" in sec and "The variable alone clears nothing" in sec
    assert "SEP_USER_REF" in Path(install.__file__).read_text()


# ---------- round 7 (C) ----------

def test_r7_c_a_fitting_seal_written_without_the_pin_never_clears_the_stop(tmp_path, monkeypatch):
    """C7-3 / coordinator: the seal is an HMAC under the ledger key, so CUE or an agent process holding that key could
    write a seal that fits and clear the STOP itself. After a recorded seal problem only an owner-signed reseal row
    clears it; reseal itself refuses a Claude Code process."""
    import copy
    from smm_core import approval, fileio, owner, sendguard
    acc, ig = _sealed_ledger(tmp_path, "r7c")
    t = fileio.parse_time("2027-01-04T12:00:00+00:00")
    owner.lock()
    approval._CACHE.clear()
    approval.ledger(ig)
    good = copy.deepcopy(approval.hwm_load(ig))
    approval._hwm_path(ig).unlink()
    approval._CACHE.clear()
    assert "HIGH-WATER MARK MISSING" in approval.blocked(ig)
    approval.hwm_save(ig, good)                                         # CUE-side: the key, no PIN: a seal that fits
    approval._CACHE.clear()
    b = approval.blocked(ig)
    assert "NOT RE-SEALED" in b and not approval.valid_yes(ig, "ab" * 32, t)
    with monkeypatch.context() as m:
        m.setenv("CLAUDECODE", "1")                                     # an agent / CUE process (no runner below it)
        m.setattr(sendguard, "_chain", lambda: "")
        with pytest.raises(PermissionError):
            approval.reseal(acc, "cue")
    with pytest.raises(owner.NeedPin):
        approval.reseal(acc, "cue")                                     # the owner's terminal, still no PIN
    approval._CACHE.clear()
    assert "NOT RE-SEALED" in approval.blocked(ig)                      # the STOP stays
    owner.unlock("r7c", OWNER_PIN)
    approval.reseal(acc, "owner")
    owner.lock()
    approval._CACHE.clear()
    assert not approval.blocked(ig) and approval.valid_yes(ig, "ab" * 32, t)
    approval._hwm_path(ig).unlink()                                     # a NEW problem after the reseal: STOP again
    approval._CACHE.clear()
    assert "HIGH-WATER MARK MISSING" in approval.blocked(ig)
    approval.hwm_save(ig, good)
    approval._CACHE.clear()
    assert "NOT RE-SEALED" in approval.blocked(ig)


def test_r7_c_compact_never_waits_on_its_own_lock_and_keeps_the_notice_row(tmp_path):
    """C7-2: compact held the ledger lock and its ledger load appended a notice through chain.append, whose second
    flock on a new handle blocked the process for 60 s; the TimeoutError was swallowed and the notice lost."""
    import time
    from smm_core import approval, owner
    acc, ig = _sealed_ledger(tmp_path, "r7k")
    owner.lock()
    approval._cp_path(ig).unlink(missing_ok=True)                       # gives a 'checkpoint deleted' notice on load
    approval._CACHE.clear()
    t0 = time.time()
    approval.compact(ig, keep_days=0)
    assert time.time() - t0 < 20
    approval._CACHE.clear()
    assert any("checkpoint" in r.get("why", "") for r in approval.ledger(ig).chained if r.get("kind") == "ledger_notice")


def test_r7_c_the_ledger_lock_is_reentrant_in_one_thread_and_exclusive_across_processes(tmp_path):
    import subprocess
    import sys
    from smm_core import chain
    p = tmp_path / "x.csv"
    with chain._Lock(p):
        with chain._Lock(p):
            pass
        code = ("import sys; from pathlib import Path; from smm_core import chain; chain.time.time = (lambda t=[0]: "
                "(t.__setitem__(0, t[0] + 100) or t[0])); "
                f"\ntry:\n  chain._Lock(Path({str(p)!r})).__enter__(); print('GOT')\nexcept TimeoutError: print('HELD')")
        r = subprocess.run([sys.executable, "-c", code], env=dict(__import__("os").environ, PYTHONPATH=str(ENGINE)),
                           capture_output=True, text=True, timeout=60)
        assert "HELD" in r.stdout, r.stdout + r.stderr
    assert chain._HELD == {}


# ---------- round 8 (A FR8-M1, FR8-L1; B R7-M1, R7-M2, R7-L1) ----------

def _wall(**kw):
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone.utc) + timedelta(**kw)


def test_r8_a_an_unsigned_yes_never_counts_whatever_the_clock_or_the_checkpoint_says(tmp_path):
    """FR8-M1 (A's repro, relative to the REAL clock so no fixture date can hide it): CUE appends an unsigned yes whose
    expiry has already passed by the wall clock, forges the speed checkpoint over it and judges it at an earlier
    `now`. The eager live pass skipped it (wall clock) and valid_yes trusted the checkpoint. Now valid_yes re-decides
    any yes it is asked about from all its rows with every owner signature checked: never valid, held, reported."""
    from smm_core import approval, fileio, owner
    acc, ig = _signed(tmp_path, "r8a")
    owner.lock()
    exp = _wall(hours=-1)
    row = dict(_row("ab" * 32), kind="reply", okey=f"{owner.fp('r8a')}:1:", osig="1.1",
               at=_wall(hours=-3).isoformat(timespec="seconds"), expires_at=exp.isoformat(timespec="seconds"))
    _rechain(ig, row)
    _forge_checkpoint(ig)
    approval._CACHE.clear()
    approval._REPORTED.clear()
    led = approval.ledger(ig)
    for t in (_wall(hours=-2), _wall(hours=-2.5), _wall(), _wall(days=-30)):
        assert not approval.valid_yes(ig, "ab" * 32, t), t
    led = approval.ledger(ig)
    assert not led.valid_yes("ab" * 32, _wall(hours=-2)) and "ab" * 32 in led.cp_forged and "ab" * 32 in led.rollback
    errs = [r for r in fileio.read_rows(ig / "board" / "errors.csv") if r.get("kind") == "unsigned_yes_held"]
    assert errs                                                        # held and reported
    good = dict(_row("cd" * 32), kind="reply", at=_wall(hours=-3).isoformat(timespec="seconds"),
                expires_at=_wall(hours=5).isoformat(timespec="seconds"))
    owner.unlock("r8a", OWNER_PIN)
    approval._write(ig, good)                                          # a genuine signed yes still counts
    owner.lock()
    approval._CACHE.clear()
    assert approval.valid_yes(ig, "cd" * 32, _wall())


def test_r8_a_time_overrides_are_refused_outside_fake_or_test_mode(tmp_path, monkeypatch):
    """FR8-M1 part 2: `smm.cue tick --now <earlier>` let CUE judge decisions at a chosen time. Outside fake/test mode
    a --now far from the real clock is refused (exit 2) and logged; SMM_NOW is ignored; under an allowed override no
    request leaves the machine (only a loopback test server)."""
    import json
    from smm_core import clockgate, fileio, runner
    for k in ("SMM_TEST_CLOCK", "SMM_OFFLINE", "SMM_FAKE"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "instagram" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"instagram": {"enabled": True}}}))
    past = _wall(hours=-30).isoformat()
    assert clockgate.refused(past, "test --now", "a")
    assert clockgate.refused(_wall(minutes=-20).isoformat(), "test --now") == ""      # the runner's own tick time
    assert any(r.get("kind") == "clock_override" for r in fileio.read_rows(acc / "instagram" / "board" / "errors.csv"))
    assert runner.main(["tick", "--account", "a", "--now", past]) == 2
    monkeypatch.setenv("SMM_NOW", past)
    assert abs((fileio.utcnow() - _wall()).total_seconds()) < 60      # ignored: the real clock
    assert "CLOCK_OVERRIDE" in fileio.net_refused("https://graph.facebook.com/x")    # an override never reaches it
    monkeypatch.setenv("SMM_TEST_CLOCK", "1")
    assert abs((fileio.utcnow() - fileio.parse_time(past)).total_seconds()) < 60     # test mode: the override is used
    assert "CLOCK_OVERRIDE" in fileio.net_refused("https://graph.facebook.com/x")    # ...and never reaches the network
    assert fileio.net_refused("http://127.0.0.1:5000/public/v1/posts") == ""         # a test's fake server
    for mod in ("cue", "questions", "approve", "postiz_publish"):
        assert "clockgate.refused" in (ENGINE / "smm_core" / f"{mod}.py").read_text(), mod


def test_r8_a_an_old_signed_reseal_row_replayed_after_a_new_problem_answers_nothing(tmp_path):
    """FR8-L1: reseal rows were not bound to the problem they answered, so the owner's OLD signed reseal row,
    re-chained after a new seal problem, cleared the STOP. A reseal row now names the exact problem record (chain
    position and mac), signed with it: single use."""
    import copy
    from smm_core import approval, owner
    acc, ig = _sealed_ledger(tmp_path, "r8l")
    owner.lock()
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._hwm_path(ig).unlink()
    approval._CACHE.clear()
    assert "MISSING" in approval.blocked(ig)
    owner.unlock("r8l", OWNER_PIN)
    approval.reseal(acc, "owner")                                      # the genuine reseal of problem 1
    owner.lock()
    approval._CACHE.clear()
    assert not approval.blocked(ig)
    old = copy.deepcopy([r for r in approval.ledger(ig).chained if r.get("kind") == "owner_reseal"][-1])
    assert old["path"].startswith("notice:") and old.get("media_sha256")
    good = copy.deepcopy(approval.hwm_load(ig))
    approval._hwm_path(ig).unlink()                                    # problem 2
    approval._CACHE.clear()
    assert "MISSING" in approval.blocked(ig)
    _rechain(ig, old)                                                  # CUE replays the old signed reseal row...
    approval.hwm_save(ig, good)                                        # ...and writes a seal that fits
    approval._CACHE.clear()
    assert "NOT RE-SEALED" in approval.blocked(ig)


def test_r8_b_setting_the_owner_pin_never_says_the_checkpoint_was_deleted(tmp_path):
    """B R7-M1: a ledger sealed in migration mode had no checkpoint yet (only owner mode writes one), so the first load
    after `owner-pin` said 'the speed checkpoint was deleted ... stop CUE' for 7 days. Only a checkpoint recorded in the
    chain as written can be 'deleted'."""
    from smm_core import approval, fileio, owner
    acc, ig = _migration_no(tmp_path, "r8m")
    owner.set_pin(acc, OWNER_PIN)
    owner.lock()
    for _ in range(3):
        approval._CACHE.clear()
        led = approval.ledger(ig)
    assert not [r for r in fileio.read_rows(ig / "board" / "errors.csv") if r.get("kind") == "checkpoint_missing"]
    assert not [r for r in led.chained if r.get("kind") == "ledger_notice" and "checkpoint" in r.get("why", "")]
    assert any(r.get("kind") == "owner_cp" for r in led.chained) and approval._cp_path(ig).exists()
    approval._cp_path(ig).unlink()                                     # a real deletion is still told
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert any(r.get("kind") == "ledger_notice" and "checkpoint was deleted" in r.get("why", "") for r in led.chained)


def test_r8_b_what_todays_pack_waits_for_gets_the_hour_before_lower_priority_work(tmp_path, monkeypatch):
    """B R7-M2 (12 Jan, after the 32 h sleep): FB packaging waited for a missed weekly plan, neither counted as
    protected, so YT thumbnails (priority 4) took the hour and FB made no posts that day. The runner records what a
    protected job waits for; it runs in the protected lane and CUE gives it a fixed run like the pack itself."""
    import json
    from smm_core import cue, platforms, queue
    jobs = [{"id": "thumbnails", "agent": "a1", "priority": 2, "status": "queued", "rank": 1},
            {"id": "weekly-plan", "agent": "a2", "priority": 3, "status": "queued", "rank": 1, "protected": True,
             "feeder": True, "blocker": True}]
    assert [j["id"] for j in queue.next_jobs(jobs, 1)] == ["weekly-plan"]
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    acc = tmp_path / "accounts" / "a"
    (acc / "facebook" / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {"facebook": {"enabled": True}}}))
    local = _ist("2027-01-12T15:05")
    st = {"started": "2027-01-01T09:00:00+05:30", "jobs": {"weekly-plan": {"last_ok": "2027-01-03T10:05:00+05:30"}},
          "prot_blockers": [{"id": "weekly-plan", "for": "packaging", "at": "2027-01-12T15:05+05:30"}]}
    (acc / "facebook" / "board" / "runner_state.json").write_text(json.dumps(st))
    cue._STATE.clear()
    p = platforms.get("facebook")
    assert cue.blockers_due(st, local) == ["weekly-plan"]
    base = cue.protected_open("a", p, local)[1]
    st["prot_blockers"] = []
    (acc / "facebook" / "board" / "runner_state.json").write_text(json.dumps(st))
    cue._STATE.clear()
    assert cue.protected_open("a", p, local)[1] == base - 1           # the blocker is a protected due run
    assert "prot_blockers" in (ENGINE / "smm_core" / "runner.py").read_text()


def test_r8_b_the_decision_load_and_notice_paths_use_the_tick_clock(monkeypatch):
    """B R7-L1: _strict_live and the notice windows used datetime.now() instead of the tick's time (in real mode the
    two are the same; in a run with --now in fake/test mode the wall clock made every future yes 'live')."""
    from smm_core import approval, fileio
    t = _wall(days=30)
    monkeypatch.setattr(fileio, "utcnow", lambda: t)
    assert approval._now(None) == t
    src = (ENGINE / "smm_core" / "approval.py").read_text()
    assert "datetime.now(timezone.utc)" not in src


# ---------- round 9 (A FR9-L1) ----------

NOW_ENTRY_ARGS = {                       # every CLI that takes --now, with a command that parses (round 9)
    "02_Common_Teams/engine/smm_core/runner.py": ["-m", "smm_core.runner", "tick", "--account", "a"],
    "02_Common_Teams/engine/smm_core/cue.py": ["-m", "smm_core.cue", "report", "--account", "a"],
    "02_Common_Teams/engine/smm_core/approve.py": ["-m", "smm_core.approve", "--account", "a", "list"],
    "02_Common_Teams/engine/smm_core/questions.py": ["-m", "smm_core.questions", "--account", "a", "list"],
    "02_Common_Teams/engine/smm_core/postiz_publish.py": ["-m", "smm_core.postiz_publish", "--account", "a", "health"],
    "04_YouTube/tools/yt_collect.py": ["04_YouTube/tools/yt_collect.py", "--account", "a"],
    "04_YouTube/tools/yt_upload.py": ["04_YouTube/tools/yt_upload.py", "--account", "a", "quota"],
    "05_Facebook/tools/fb_publish_api.py": ["05_Facebook/tools/fb_publish_api.py", "--account", "a", "send-due"],
    "06_LinkedIn/tools/li_publish_api.py": ["06_LinkedIn/tools/li_publish_api.py", "--account", "a", "send-due"],
    "06_LinkedIn/tools/li_hand.py": ["06_LinkedIn/tools/li_hand.py", "--account", "a", "due"],
}


def _now_entry_points() -> set[str]:
    import re
    out = set()
    for f in REPO.rglob("*.py"):
        rel = f.relative_to(REPO).as_posix()
        if "/tests/" in rel or rel.startswith((".", "tmp")) or "/." in rel:
            continue
        try:
            if re.search(r"""add_argument\(\s*["']--now["']""", f.read_text(encoding="utf-8", errors="ignore")):
                out.add(rel)
        except OSError:
            pass
    return out


def test_r9_every_now_entry_point_is_listed_and_refuses_a_time_override_in_real_mode(tmp_path):
    """FR9-L1: fb_publish_api.py, li_publish_api.py and li_hand.py took --now without the clock gate. Every CLI that
    takes --now is found by a scan of the repo (a new script cannot be missed: it fails here until it is listed) and
    each one, run in real mode (no SMM_OFFLINE / SMM_FAKE / SMM_TEST_CLOCK), refuses a --now 30 h away: exit 2,
    CLOCK_OVERRIDE. No code reads SMM_NOW directly (only fileio.utcnow, which ignores it in real mode)."""
    import json
    import os
    from datetime import datetime, timedelta, timezone
    found = _now_entry_points()
    assert found == set(NOW_ENTRY_ARGS), f"new or removed --now entry point: {sorted(found ^ set(NOW_ENTRY_ARGS))}"
    acc = tmp_path / "accounts" / "a"
    for plat in ("instagram", "youtube", "facebook", "linkedin"):
        (acc / plat / "board").mkdir(parents=True)
    (acc / "config.json").write_text(json.dumps({"timezone": "Asia/Kolkata", "platforms": {
        p: {"enabled": True} for p in ("instagram", "youtube", "facebook", "linkedin")}}))
    env = {k: v for k, v in os.environ.items() if k not in ("SMM_OFFLINE", "SMM_FAKE", "SMM_TEST_CLOCK", "SMM_NOW")}
    env.update(PYTHONPATH=str(ENGINE), SMM_ROOT=str(tmp_path))
    past = (datetime.now(timezone.utc) - timedelta(hours=30)).isoformat()
    for rel, args in sorted(NOW_ENTRY_ARGS.items()):
        args = list(args)
        i = args.index("--account") + 2                                     # before any subcommand (argparse)
        args[i:i] = ["--now", past]
        argv = [sys.executable, *[str(REPO / a) if a.endswith(".py") else a for a in args]]
        team = REPO / ("06_LinkedIn" if "06_" in rel else "05_Facebook" if "05_" in rel else "04_YouTube" if "04_" in rel
                       else "03_Instagram")
        p = subprocess.run(argv, cwd=team, env=env, capture_output=True, text=True, timeout=120)
        assert p.returncode == 2 and "CLOCK_OVERRIDE" in p.stdout, (rel, p.returncode, p.stdout[-300:], p.stderr[-500:])
    direct = [f.relative_to(REPO).as_posix() for f in (REPO / "02_Common_Teams" / "engine" / "smm_core").glob("*.py")
              if 'os.environ.get("SMM_NOW")' in f.read_text() and f.name not in ("fileio.py", "runner.py", "cue.py")]
    for t in ("03_Instagram", "04_YouTube", "05_Facebook", "06_LinkedIn"):
        direct += [f.relative_to(REPO).as_posix() for f in (REPO / t).rglob("*.py")
                   if "/tests/" not in f.as_posix() and 'environ.get("SMM_NOW")' in f.read_text(errors="ignore")]
    assert not direct, direct


# ---------- round 9 (C C9-1, C9-3) ----------

def test_r9_c_a_compaction_after_a_reseal_never_brings_the_stop_back(tmp_path):
    """C9-1: the reseal row named its problem by chain position and mac; compaction renumbers and re-MACs the kept rows,
    so the next compact after a reseal gave 'HIGH-WATER MARK NOT RE-SEALED' again and blocked every send. The reseal
    now names the notice by its own sha256 and time, which compaction keeps."""
    from smm_core import approval, owner
    acc, ig = _sealed_ledger(tmp_path, "r9c")
    approval._write(ig, dict(_row("ef" * 32), kind="reply", at="2026-01-01T10:00:00+00:00",
                             expires_at="2026-01-03T10:00:00+00:00"))           # old history: compaction moves it
    owner.lock()
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._hwm_path(ig).unlink()
    approval._CACHE.clear()
    assert "MISSING" in approval.blocked(ig)
    owner.unlock("r9c", OWNER_PIN)
    approval.reseal(acc, "owner")
    owner.lock()
    approval._CACHE.clear()
    assert not approval.blocked(ig)
    assert approval.compact(ig, now=_wall(), keep_days=30) >= 1
    for _ in range(2):
        approval._CACHE.clear()
        assert not approval.blocked(ig), approval.blocked(ig)


def test_r9_c_a_future_dated_or_over_long_yes_is_never_signed_and_never_valid(tmp_path):
    """C9-3: under an allowed override a request could be recorded far in the future (and so expire years later); `sign`
    signed it and it stayed valid until then. A decision dated beyond AT_SKEW of the run's clock, or a yes that lasts
    longer than MAX_YES_LIFE, is skipped by sign and never valid."""
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r9f")
    owner.lock()
    far = dict(_row("ab" * 32), kind="reply", at=_wall(days=400).isoformat(timespec="seconds"),
               expires_at=_wall(days=402).isoformat(timespec="seconds"))
    long_ = dict(_row("cd" * 32), kind="reply", at=_wall(hours=-1).isoformat(timespec="seconds"),
                 expires_at=_wall(days=300).isoformat(timespec="seconds"))
    for r in (far, long_):
        approval._write(ig, r)
    owner.unlock("r9f", OWNER_PIN)
    out = approval.sign_requests(acc, approval.requests(acc, _wall()), _wall())
    assert out and all(x.startswith("SKIPPED") for x in out), out
    approval._write(ig, far)                                           # even signed directly: never valid
    approval._write(ig, long_)
    owner.lock()
    approval._CACHE.clear()
    assert not approval.valid_yes(ig, "ab" * 32, _wall())               # dated 400 days ahead: not now
    for t in (_wall(), _wall(days=10)):
        assert not approval.valid_yes(ig, "cd" * 32, t), t              # a 300-day yes: never
    assert approval.time_problem(dict(_row(), at=_wall().isoformat(), expires_at=_wall(days=2).isoformat())) == ""


# ---------- round 9 (B R9-L1, R9-L2) ----------

def test_r9_b_an_owner_signed_pin_set_or_change_never_logs_a_checkpoint_mismatch(tmp_path):
    """R9-L1: turning the PIN on (or changing it with the old PIN) changed the key-set fingerprint the speed checkpoint
    is bound to, so the next load logged 'checkpoint did not match' (severity 2) in every team. A genuine checkpoint
    that differs only by the key set is rebuilt quietly; a forged or edited one is still logged."""
    import json
    from smm_core import approval, fileio, owner
    acc, ig = _migration_no(tmp_path, "r9k")
    owner.set_pin(acc, OWNER_PIN)                                       # the first PIN mid-run
    for _ in range(3):
        approval._CACHE.clear()
        approval.ledger(ig)
    assert approval._cp_path(ig).exists()
    owner.set_pin(acc, OWNER_PIN2, old_pin=OWNER_PIN)                   # a certified change
    owner.lock()
    for _ in range(3):
        approval._CACHE.clear()
        approval.ledger(ig)
    kinds = [r.get("kind") for r in fileio.read_rows(ig / "board" / "errors.csv")]
    assert "checkpoint_mismatch" not in kinds and "checkpoint_missing" not in kinds, kinds
    d = json.loads(approval._cp_path(ig).read_text())
    d["n"] = int(d["n"]) + 5                                            # an edited checkpoint: still told
    approval._cp_path(ig).write_text(json.dumps(d))
    approval._CACHE.clear()
    approval.ledger(ig)
    assert "checkpoint_mismatch" in [r.get("kind") for r in fileio.read_rows(ig / "board" / "errors.csv")]


def test_r9_b_the_same_owner_fingerprint_line_at_set_up_in_to_do_updates_and_packs(tmp_path):
    """R9-L2: set-up printed the key fingerprint, reports headlined the key-SET fingerprint he was never shown. One line,
    owner.key_line, is printed at set-up, in To do (daily updates and the report), with the freshness lines of every
    daily update and in every pack list."""
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r9p")
    line = owner.key_line("r9p")
    assert owner.fp("r9p") in line and owner.combined_fp("r9p") in line and line.startswith("Owner key fingerprint ")
    assert any(line in x for x in approval.todo_top(acc))
    src = (ENGINE / "smm_core" / "approve.py").read_text()
    assert src.count("owner.key_line(") >= 2                            # set-up and the pack list
    assert "key_line(acc.dir.name)" in (ENGINE / "smm_core" / "runner.py").read_text()   # every daily update


# ---------- round 10 (verifier A FR10-M1 / FR10-L1): tombstones and bounded carries ----------

def _r10_yes_then_no(tmp_path, name, sha="ab" * 32, no=True):
    """His owner-signed yes 3 h ago (and his signed 'no' 2 h ago); times relative to the real clock."""
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, name)
    owner.unlock(name, OWNER_PIN)
    approval._write(ig, dict(_row(sha), at=_wall(hours=-3).isoformat(timespec="seconds"),
                             expires_at=_wall(hours=30).isoformat(timespec="seconds")))
    if no:
        approval._write(ig, dict(_row(sha, "no"), at=_wall(hours=-2).isoformat(timespec="seconds"), expires_at=""))
    owner.lock()
    approval._CACHE.clear()
    yes = next(r for r in approval.ledger(ig).chained if r["sha256"] == sha and r["decision"] == "yes")
    return acc, ig, yes


def _r10_carry(ig, base, at, exp, oat=None):
    """CUE with the ledger key forges a system-move carry row (A's probe)."""
    from smm_core import approval
    oat = oat or base["at"]
    row = {k: base.get(k, "") for k in ("id", "kind", "path", "sha256", "media_sha256")}
    row.update(at=at.isoformat(timespec="seconds"), decision="yes", by=approval.SYSTEM_BY,
               expires_at=exp.isoformat(timespec="seconds"), okey="", osig="",
               why=f"the system moved its slot (owner yes {base.get('id')} at {oat}); slot {exp.isoformat()}")
    return _rechain(ig, row)


def _r10_errs(ig, kind="tombstone_or_carry_forged"):
    from smm_core import fileio
    return [r for r in fileio.read_rows(ig / "board" / "errors.csv") if r.get("kind") == kind]


def test_r10_a_archived_no_then_replayed_yes_and_carry_never_count(tmp_path):
    """FR10-M1 (A's repro): compaction archived his yes AND his later 'no'; nothing remembered the item, so CUE appended
    the archived signed yes again (seq 1 again, a genuine signature) plus a forged carry, and the post was ready. Now
    compaction leaves a tombstone row in the chain (item, last owner seq, newest 'no', final state) and the sealed mark
    keeps the item; any later row that is not a fresh owner decision is rejected, reported and held."""
    from smm_core import approval
    acc, ig, yes = _r10_yes_then_no(tmp_path, "r10a")
    sha = yes["sha256"]
    assert approval.compact(ig, _wall(), keep_days=0) == 2
    approval._CACHE.clear()
    led = approval.ledger(ig)
    tomb = [r for r in led.chained if r.get("kind") == approval.TOMB_KIND and r.get("path") == sha]
    assert len(tomb) == 1 and "final=no" in tomb[0]["why"] and tomb[0]["media_sha256"].startswith("2|")
    assert sha not in led.last and led.tombs[sha]["seq"] == 2
    _rechain(ig, yes)                                                   # the archived signed yes, appended again
    _r10_carry(ig, yes, _wall(), _wall(days=10))                        # and a carry on top of it
    approval._CACHE.clear()
    approval._TOMB_REPORTED.clear()
    led = approval.ledger(ig)
    for t in (_wall(), _wall(hours=-1), _wall(days=3)):
        assert not approval.valid_yes(ig, sha, t), t
    assert sha in led.rollback and len(led.tomb_rejected) == 2         # held (STOP: TAMPERING)
    assert _r10_errs(ig) and any("archived" in r.get("why", "") for r in approval.notices(ig))
    approval.compact(ig, _wall(), keep_days=0)                          # archived again: the tombstone keeps the max
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert led.tombs[sha]["seq"] == 2 and not led.valid_yes(sha, _wall())


def test_r10_a_a_replay_alone_or_a_carry_alone_after_the_tombstone_never_counts(tmp_path):
    from smm_core import approval
    for i, what in enumerate(("replay", "carry", "unsigned")):
        acc, ig, yes = _r10_yes_then_no(tmp_path / what, f"r10b{i}", no=(what != "carry"))
        sha = yes["sha256"]
        if what == "carry":                                             # his yes ran out, then was archived
            approval._CACHE.clear()
        assert approval.compact(ig, _wall(days=3), keep_days=0) >= 1
        if what == "replay":
            _rechain(ig, yes)
        elif what == "carry":
            _r10_carry(ig, yes, _wall(days=3), _wall(days=5))
        else:                                                           # an old unsigned request put back
            _rechain(ig, dict(yes, okey="", osig=""))
        approval._CACHE.clear()
        approval._TOMB_REPORTED.clear()
        led = approval.ledger(ig)
        assert not led.valid_yes(sha, _wall(days=3)) and sha in led.rollback, what
        assert _r10_errs(ig), what


def test_r10_a_a_fresh_owner_decision_after_the_tombstone_still_counts(tmp_path):
    """The tombstone never blocks the owner: the same version asked again after archiving gets a new owner-signed yes
    that continues the item's signed sequence from the tombstone; it counts, nothing is held or reported."""
    from smm_core import approval, owner
    acc, ig, yes = _r10_yes_then_no(tmp_path, "r10c")
    sha = yes["sha256"]
    assert approval.compact(ig, _wall(), keep_days=0) == 2
    owner.unlock("r10c", OWNER_PIN)
    approval._write(ig, dict(_row(sha), at=_wall(minutes=1).isoformat(timespec="seconds"),
                             expires_at=_wall(hours=40).isoformat(timespec="seconds")))
    owner.lock()
    approval._CACHE.clear()
    approval._TOMB_REPORTED.clear()
    led = approval.ledger(ig)
    assert led.valid_yes(sha, _wall(minutes=2)) and sha not in led.rollback and not led.tomb_rejected
    assert not _r10_errs(ig) and owner.parse_okey(led.last[sha]["okey"])[1] == 3


def test_r10_a_a_deleted_tombstone_row_holds_the_item(tmp_path):
    """The sealed mark keeps every tombstoned item: a ledger re-chained without the tombstone row (ledger key) and then
    the archived yes appended again is held, not a new item."""
    from smm_core import approval, fileio
    acc, ig, yes = _r10_yes_then_no(tmp_path, "r10d")
    sha = yes["sha256"]
    approval.compact(ig, _wall(), keep_days=0)
    approval._CACHE.clear()
    approval.ledger(ig)
    assert sha in (approval.hwm_load(ig).get("tombs") or [])
    p = approval.ledger_path(ig)
    keep = [r for r in approval.ledger(ig).chained if r.get("kind") != approval.TOMB_KIND]
    rows = approval.resign_rows(ig, keep)                                # CUE re-chains without the tombstone
    fileio.write_rows(p, approval.FIELDS, rows)
    _rechain(ig, yes)
    approval._CACHE.clear()
    led = approval.ledger(ig)
    assert not led.valid_yes(sha, _wall()) and sha in led.rollback


def test_r10_a_a_forged_carry_never_revives_or_stretches_a_signed_yes(tmp_path):
    """FR10-L1 (A's repro): an owner yes 10 days old (expired 8 days ago) was valid again after one forged carry, and
    still valid 64 days after his yes with a second. A carry is checked when READ: written while the yes under it was
    still live, naming his own signed yes in this chain, and never beyond CARRY_MAX + HANDOFF of it (at most
    MAX_YES_LIFE). Rejected carries are reported and the item held."""
    from smm_core import approval, owner
    acc, ig = _signed(tmp_path, "r10e")
    sha = "cd" * 32
    owner.unlock("r10e", OWNER_PIN)
    approval._write(ig, dict(_row(sha), at=_wall(days=-10).isoformat(timespec="seconds"),
                             expires_at=_wall(days=-8).isoformat(timespec="seconds")))
    owner.lock()
    approval._CACHE.clear()
    base = approval.ledger(ig).last[sha]
    _r10_carry(ig, base, _wall(), _wall(days=35))                       # revive: written after it ran out
    _r10_carry(ig, base, _wall(days=34), _wall(days=69))                # and stretch
    approval._CACHE.clear()
    approval._TOMB_REPORTED.clear()
    led = approval.ledger(ig)
    for t in (_wall(), _wall(days=1), _wall(days=40), _wall(days=54)):
        assert not led.valid_yes(sha, t), t
    assert len(led.carry_rejected) == 2 and sha in led.rollback and _r10_errs(ig)


def test_r10_a_a_backdated_carry_never_goes_past_carry_max_of_his_yes(tmp_path):
    """A carry dated while his yes was live but reaching further than CARRY_MAX (+ HANDOFF) of his signed yes: rejected.
    The bound is counted from his signed row's `at`, which no carry or checkpoint can move."""
    from smm_core import approval, owner, publisher
    acc, ig = _signed(tmp_path, "r10f")
    sha = "ef" * 32
    gave = _wall(days=-3)
    owner.unlock("r10f", OWNER_PIN)
    approval._write(ig, dict(_row(sha), at=gave.isoformat(timespec="seconds"),
                             expires_at=(gave + timedelta_(hours=48)).isoformat(timespec="seconds")))
    owner.lock()
    approval._CACHE.clear()
    base = approval.ledger(ig).last[sha]
    _r10_carry(ig, base, gave + timedelta_(hours=1), gave + approval.CARRY_MAX + publisher.HANDOFF + timedelta_(hours=2))
    approval._CACHE.clear()
    approval._TOMB_REPORTED.clear()
    led = approval.ledger(ig)
    assert not led.valid_yes(sha, _wall()) and led.carry_rejected and sha in led.rollback
    assert approval.yes_until(base, base) <= gave + approval.MAX_YES_LIFE


def test_r10_a_the_systems_own_carries_still_work_within_carry_max(tmp_path):
    """carry_yes (the system moved the slot) still keeps his yes, chained twice, up to CARRY_MAX of his yes; then it
    runs out by his signed yes's limit. Nothing is held or reported."""
    from smm_core import approval, owner, publisher
    acc, ig = _signed(tmp_path, "r10g")
    sha = "aa" * 32
    gave = _wall(days=-1)
    owner.unlock("r10g", OWNER_PIN)
    approval._write(ig, dict(_row(sha), at=gave.isoformat(timespec="seconds"),
                             expires_at=(gave + timedelta_(hours=48)).isoformat(timespec="seconds")))
    owner.lock()
    approval._CACHE.clear()
    y = approval.ledger(ig).last[sha]
    r1 = approval.carry_yes(ig, y, gave + timedelta_(days=5), _wall())
    assert r1 and r1["by"] == approval.SYSTEM_BY
    r2 = approval.carry_yes(ig, r1, gave + timedelta_(days=13), gave + timedelta_(days=4))
    assert r2 and r2["by"] == approval.SYSTEM_BY
    assert approval.carry_yes(ig, r2, gave + timedelta_(days=20), gave + timedelta_(days=6)) is None   # past CARRY_MAX
    approval._CACHE.clear()
    approval._TOMB_REPORTED.clear()
    led = approval.ledger(ig)
    assert led.valid_yes(sha, gave + timedelta_(days=12)) and not led.carry_rejected and sha not in led.rollback
    assert not led.valid_yes(sha, gave + approval.CARRY_MAX + publisher.HANDOFF + timedelta_(minutes=1))
    assert not _r10_errs(ig)


def timedelta_(**kw):
    from datetime import timedelta
    return timedelta(**kw)


# ---------- round 10 (verifier C C10-1 / C10-2) ----------

def test_r10_c_the_time_shift_reaches_a_child_started_with_a_cleaned_environment(tmp_path):
    """C10-1: the shift went only through SMM_SHIFT_DAYS, so a child a test starts with a cleaned environment ran on
    the real clock while its parent was shifted. run_shifted.py now also writes the shift into its private venv (and
    puts the venv's bin first on PATH); the hook reads it there. Nothing outside that temporary venv is touched."""
    import importlib.util
    import subprocess
    spec = importlib.util.spec_from_file_location("r10_run_shifted", ENGINE / "tests" / "timeshift" / "run_shifted.py")
    rs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rs)
    py = rs.venv(tmp_path)
    src = (ENGINE / "tests" / "timeshift" / "run_shifted.py").read_text()
    assert '"smm_shift_days"' in src and "py.parent" in src           # written per shift, venv bin first on PATH

    def child_time():
        out = subprocess.run([str(py), "-c", "import time; print(time.time())"], env={"PATH": "/usr/bin:/bin"},
                             capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        return float(out.stdout.strip())

    plain = child_time()
    (py.parent.parent / "smm_shift_days").write_text("3", encoding="utf-8")
    shifted = child_time()
    assert abs((shifted - plain) - 3 * 86400) < 120, shifted - plain


def test_r10_c_a_reseal_row_from_before_round_9_still_answers_its_problem(tmp_path, monkeypatch):
    """C10-2: reseal rows written before round 9 name their problem as notice:<chain index>:<mac>. After the upgrade they
    answered nothing (a false 'NOT RE-SEALED'). The old form is accepted when it matches exactly, and compaction keeps
    every row up to such a reseal where it is, so the match stays exact; a new problem still needs its own reseal."""
    from smm_core import approval, owner
    acc, ig = _sealed_ledger(tmp_path, "r10o")
    approval._write(ig, dict(_row("ef" * 32), kind="reply", at="2026-01-01T10:00:00+00:00",
                             expires_at="2026-01-03T10:00:00+00:00"))           # old history
    owner.lock()
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._hwm_path(ig).unlink()
    approval._CACHE.clear()
    assert "MISSING" in approval.blocked(ig)
    with monkeypatch.context() as m:                                   # the round-8 reseal: old reference form
        m.setattr(approval, "_problem_ref", lambda r, i: f"notice:{i}:{r.get('mac', '')}")
        owner.unlock("r10o", OWNER_PIN)
        approval.reseal(acc, "owner")
        owner.lock()
    approval._CACHE.clear()
    led = approval.ledger(ig)
    old = [r for r in led.chained if r.get("kind") == "owner_reseal" and approval._OLD_REF.match(r.get("path", ""))]
    assert old and not approval.blocked(ig), approval.blocked(ig)
    approval._write(ig, dict(_row("cd" * 32), kind="reply", at="2026-01-02T10:00:00+00:00",
                             expires_at="2026-01-04T10:00:00+00:00"))           # history after the old reseal
    approval.compact(ig, now=_wall(), keep_days=30)
    for _ in range(2):
        approval._CACHE.clear()
        assert not approval.blocked(ig), approval.blocked(ig)
    approval._CACHE.clear()
    assert "cd" * 32 not in approval.ledger(ig).last                    # rows after the pin are still compacted
    approval._hwm_path(ig).unlink()                                    # a NEW problem: the old reseal answers nothing
    approval._CACHE.clear()
    approval.ledger(ig)
    approval._CACHE.clear()
    assert approval.blocked(ig)
