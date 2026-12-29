"""Regressions for the fix-all pass of 29 Dec 2026 (/tmp/FIX_ALL.md), Instagram side: the sleep guard (D-31) against a
fake Postiz; English owner text (no Hinglish left in English agent prompts and owner boxes)."""
import json
import re
from pathlib import Path

import pytest

from smm import approval, publisher, runner
from smm_core import sleep_guard
from test_postiz import NOW, approve, latest, tool
from test_postiz import acc, pz  # noqa: F401  (the fixtures)
import test_runner as T

TEAM = Path(__file__).resolve().parents[1]


def test_before_sleep_queued_posts_leave_postiz_and_come_back_at_the_next_tick(acc, pz, monkeypatch):  # noqa: F811
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    monkeypatch.setenv("SMM_SLEEP_GUARD_FAKE", "1")
    spawned = []
    monkeypatch.setattr(sleep_guard, "_spawn", lambda argv: spawned.append(argv) or 4242)
    p = T._post(acc, n=1)
    approve(acc)
    runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert pz.creates() == 1
    # the hourly tick keeps the PC awake through the window and through the queued slot
    st = runner.keep_awake(acc, runner.now_ist(NOW))
    assert st.get("supported") and spawned and (spawned[-1][0] in ("caffeinate", "systemd-inhibit") or spawned[-1][1] == "-c")
    slot = max(runner.queued_slots(acc, runner.now_ist(NOW)))
    assert sleep_guard.fileio.parse_time(st["until"]) >= slot
    # the OS pre-sleep hook: every future post leaves Postiz (mode held), none twice
    r = tool(acc, "hold", now="2026-12-21T10:31:00+05:30")
    assert r.returncode == 0 and "held" in r.stdout and not pz.posts
    assert publisher.send_state(acc.ig, approval.file_hash(p)) == "cancelled"
    # awake again: the next tick hands it over once more, while the yes is valid
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T11:00:00+05:30"))
    assert pz.creates() == 2 and len(pz.posts) == 1
    assert [r["mode"] for r in latest(acc).values()] == ["queue"]


def test_no_keep_awake_here_means_nothing_waits_in_postiz_beyond_the_next_tick(acc, pz, monkeypatch):  # noqa: F811
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    T._post(acc, n=1)
    approve(acc)
    (acc.dir / "postiz.json").write_text(json.dumps({"channels": {"instagram": "ig-ch-1"}, "slots": {"instagram": ["19:00"]}}))
    st = sleep_guard.ensure_awake(acc.dir, runner.now_ist(NOW), [], acc.profile, os_name="macos", which=lambda n: None)
    assert st["supported"] is False and "caffeinate" in st["why"]
    ok, kind, note = runner.publish_due(acc, fake=False, now=runner.now_ist(NOW))
    assert pz.creates() == 0                                   # its slot is hours away: held (D-31)
    rep = runner.report(acc, runner.now_ist(NOW))
    assert "D-31" in rep
    # one tick before the slot it goes (75 min at most ahead)
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T17:00:00+05:30"))
    assert pz.creates() == 0                                   # 2 h before the 19:00 slot: still held
    runner.publish_due(acc, fake=False, now=runner.now_ist("2026-12-21T17:50:00+05:30"))
    assert pz.creates() == 1                                   # 70 min before it: the last tick that reaches it in time


def test_the_profile_flag_turns_the_guard_off_and_the_cloud_never_runs_it(monkeypatch):
    monkeypatch.delenv("SMM_SLEEP_GUARD", raising=False)
    assert sleep_guard.settings({}) == {"keep_awake": True, "hold_handoff": True, "pre_sleep_hold": True}
    assert sleep_guard.settings({"sleep_guard": {"keep_awake": False}})["keep_awake"] is False
    monkeypatch.setenv("SMM_DEPLOY", "cloud")
    assert not any(sleep_guard.settings({}).values())


HINGLISH = re.compile(r"\b(nahi|nahin|karo|karna|chahiye|kyunki|aapko|aapki|aapke|kijiye|hoga|jayega|mein|wahi|sirf|abhi|phir|"
                      r"dikkat|Karna hai|Ho gaya|Kaise hoga|Agli video)\b", re.I)


@pytest.mark.parametrize("folder", ["03_Instagram/skills", "04_YouTube/skills", "01_Main_Manager/skills", "01_Main_Manager/agents",
                                    "03_Instagram/agents", "04_YouTube/agents", "02_Common_Teams/core_rules"])
def test_english_agent_prompts_have_no_hinglish(folder):
    root = TEAM.parent
    bad = [f"{f.relative_to(root)}:{n}" for f in (root / folder).rglob("*.md") for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
           if HINGLISH.search(line)]
    assert not bad, bad[:10]


def test_owner_facing_python_lines_use_the_catalogue():
    root = TEAM.parent
    for f in [*(root / "02_Common_Teams" / "engine" / "smm_core").glob("*.py"), root / "03_Instagram" / "src" / "smm" / "ig_jobs.py",
              *(root / "04_YouTube" / "src" / "yt").glob("*.py"), root / "01_Main_Manager" / "scripts" / "mm.py"]:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            strings = re.findall(r'"([^"\n]{6,})"', code) + re.findall(r"'([^'\n]{6,})'", code)
            hits = [s for s in strings if HINGLISH.search(s) and "haan" not in s]
            assert not hits, f"{f.name}:{n}: {hits}"


def test_tools_json_login_steps_are_english():
    root = TEAM.parent
    for t in ("03_Instagram/team/tools.json", "04_YouTube/team/tools.json"):
        for tool_ in json.loads((root / t).read_text(encoding="utf-8"))["tools"]:
            for s in (tool_.get("login") or {}).get("steps", []):
                assert not HINGLISH.search(s), (t, tool_.get("id"), s)


# ---------- the dry-run manager review can fail: a bad script / caption is rejected and redone ----------

def test_a_bad_reel_script_and_bad_captions_are_rejected_by_the_review_and_redone(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    monkeypatch.setenv("SMM_FAKE_BAD", "scripts,captions")
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-21T09:30:00+05:30"))
    T.run_days(a, 21, 24)
    js = a.state()["jobs"]
    assert js["scripts"]["reason"] == "redo: draft-review asked for a rewrite"   # the review caught the greeting hook (RR-20)
    assert js["captions"]["reason"] == "redo: pack asked for a rewrite"          # the pack review rejected the captions
    reviews = sorted((a.ig / "checks").glob("IG_draft_review_*.md"), key=lambda f: f.stat().st_mtime)
    assert "Verdict: PASS" in reviews[-1].read_text()                             # and passed the one rewrite
    reel = sorted((a.ig / "scripts").glob("IG_reel_*.md"))[-1].read_text()
    assert "So, hi everyone" not in reel and "Licensed, yet the bank closed your account." in reel
    packs = sorted((a.ig / "checks").glob("IG_pack_*.md"), key=lambda f: f.stat().st_mtime)
    ptexts = [f.read_text() for f in packs]
    assert any("REJECT RR-20" in x for x in ptexts), ptexts                        # the pack review rejected the captions
    from smm_core import fake_review
    posts = sorted((a.ig / "pack").glob("*/*/post_*.md"))
    assert posts and not any(fake_review.BAD_OPENER.strip()[:20] in p.read_text() for p in posts)   # rewritten
    assert any("PASS" in x and "REJECT" not in x for x in ptexts)
    assert [i for i in approval.pending(a.ig, runner.niche_of(a), runner.now_ist("2026-12-23T20:30:00+05:30")) if i["kind"] == "post"]


def test_the_dry_run_review_fails_a_bad_script_and_passes_the_good_one(tmp_path):
    from smm_core import fake_review
    import script_check
    good = (TEAM / "examples" / "IG-22-script-writer" / "good_reel.md").read_text()
    bad = good.replace('| HOOK | "Licensed, yet the bank closed your account."', '| HOOK | "So, hi everyone, quick one about bank accounts."')
    assert script_check.check(bad)[0] == []                                       # the code checker lets it through
    f1, f2 = tmp_path / "IG_reel_good.md", tmp_path / "IG_reel_bad.md"
    f1.write_text(good)
    f2.write_text(bad)
    assert "Verdict: PASS" in fake_review.draft_review("draft-review", "d", [f1])
    r = fake_review.draft_review("draft-review", "d", [f1, f2])
    assert "Verdict: FAIL (RR-20)" in r and "IG_reel_bad.md" in r
    import verdict_check
    assert verdict_check.check(r, "IG_draft_review_d_1.md") == []                 # a valid FAIL the runner acts on


# ---------- LOW items (E2E_FULL / VERIFY_YT) ----------

def test_a_review_job_no_longer_lists_every_writer_skill(tmp_path, monkeypatch):
    """E2E_FULL: the pack review prompt named ~25 third-party skill paths (tokens). Now only its own skills' ones."""
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    a = runner.Account("demo", tmp_path)
    runner.start(a, runner.now_ist("2026-12-28T09:05:00+05:30"))
    from smm_core import skillfinder, toolbox
    names = set()
    for t in toolbox.load().get("tools", []):
        g = skillfinder.load_lock().get("groups", {}).get(t["id"])
        if t.get("kind") == "claude-skill" and g:
            names |= {s["name"] for s in g.get("skills", [])}
    for n in names:                                                  # every pinned skill installed
        (tmp_path / ".claude" / "skills" / n).mkdir(parents=True, exist_ok=True)
        (tmp_path / ".claude" / "skills" / n / "SKILL.md").write_text("x")
    job = next(j for j in runner.jobs() if j["id"] == "pack")
    writer = next(j for j in runner.jobs() if j["id"] == "captions")
    review = runner.third_party_skills(job, a)
    assert len(review) < len(runner.third_party_skills(dict(job, skills=job["skills"] + job.get("review_skills", []), review_skills=[]), a))
    assert len(review) <= 12, review
    assert runner.third_party_skills(writer, a)                      # the writer still gets its own


def test_a_rewrite_identical_to_a_version_the_owner_refused_is_reported(acc, pz):  # noqa: F811
    p = T._post(acc, n=1)
    now = runner.now_ist(NOW)
    i = next(i for i in approval.pending(acc.ig, "igaming", now) if "post_1.md" in i["path"])
    approval.decide(acc.ig, i["id"], "no", "owner", why="hook too slow", now=now)
    same = p.parent / "post_2.md"
    same.write_text(p.read_text())                                   # a "rewrite" that changed nothing
    (acc.ig / "checks" / "IG_pack_2.md").write_text("2026-W52/post_2.md: PASS score 8\n")
    reps = approval.repeated_nos(acc.ig, "igaming")
    assert reps and reps[0]["path"].endswith("post_2.md") and reps[0]["same_as"].endswith("post_1.md")
    assert "hook too slow" in runner.report(acc, now)


def test_owner_text_from_cue_tools_follows_the_owner_language(tmp_path, monkeypatch, capsys):
    import sys as _sys
    _sys.path.insert(0, str(TEAM.parent / "01_Main_Manager" / "scripts"))
    import mm
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    d = tmp_path / "accounts" / "e"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"owner_language": "en", "platforms": {"instagram": {"enabled": True}}}))
    mm.main(["priorities", "--account", "e"])
    out = capsys.readouterr().out
    assert out.strip() and not HINGLISH.search(out), out


def test_the_good_reel_example_hook_is_inside_the_5_to_8_word_rule():
    import script_check
    fails, warns = script_check.check((TEAM / "examples" / "IG-22-script-writer" / "good_reel.md").read_text())
    assert fails == [] and not [w for w in warns if "spoken words" in w], warns


def test_need_lines_name_the_team_to_set_up(monkeypatch):
    import subprocess
    import sys as _sys
    code = "from smm_core import toolbox; print(toolbox.need_line('ffmpeg', 'demo'))"
    env = dict(__import__("os").environ, SMM_PLATFORM="youtube")
    out = subprocess.run([_sys.executable, "-c", code], capture_output=True, text=True, env=env,
                         cwd=str(TEAM.parent / "02_Common_Teams" / "engine")).stdout
    assert "--platform youtube" in out and "03_Instagram" not in out
