"""D-27: profile-driven values, niche packs, onboarding, the platform interface and CUE's combined report."""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

import pytest

from conftest import ENGINE, REPO, write_profile

from smm_core import checker, niche, onboard, platforms, profile

USER_WORDS = re.compile(r"harsh|offstage|igaming|kolkata|calcutta|metablock|\bIST\b|india|latam", re.I)


def _post(caption="Why most teams lose users in week one. What does yours do?", tags="#growth"):
    return (REPO / "03_Instagram" / "tests" / "fixtures" / "good_post.md").read_text(encoding="utf-8") \
        .replace("## Hashtags\n#igaming", f"## Hashtags\n{tags}") \
        .split("## Caption\n")[0] + f"## Caption\n{caption}\n\n" + "## Hashtags" + \
        (REPO / "03_Instagram" / "tests" / "fixtures" / "good_post.md").read_text(encoding="utf-8").split("## Hashtags", 1)[1] \
        .replace("#igaming", tags, 1)


# ---------- no user-specific facts in code ----------

def test_engine_and_platform_code_name_no_user_niche_or_zone():
    files = list((ENGINE / "smm_core").glob("*.py")) + list((REPO / "03_Instagram" / "tools").glob("*.py")) + \
        list((REPO / "03_Instagram" / "src" / "smm").glob("*.py")) + list((REPO / "01_Main_Manager").rglob("*.py")) + [REPO / "install.py"]
    allowed = ("LEGACY", "Read(~/.offstage", "offstage-smm/**", "was a fixed IST", "old ~/.config/offstage-smm", "~/.offstage when it",
               "existing ~/.offstage", "the old ~/.offstage", "(IST, CET", "\"IST\"", "e.g. +330", "(was C7 iGaming)", "C7 iGaming")
    bad = []
    for f in files:
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if USER_WORDS.search(line) and not any(a in line for a in allowed):
                bad.append(f"{f.relative_to(REPO)}:{i}: {line.strip()[:90]}")
    assert not bad, "\n".join(bad)


def test_defaults_carry_no_user_facts():
    blob = json.dumps(profile.DEFAULTS)
    assert not USER_WORDS.search(blob)
    assert profile.hosts(profile.DEFAULTS) == [] and profile.DEFAULTS["niche_pack"] == "default"


# ---------- profile: timezone and hosts ----------

def test_timezone_follows_the_active_account(tmp_path):
    a = write_profile(tmp_path / "accounts" / "a", timezone="Europe/Madrid")
    b = write_profile(tmp_path / "accounts" / "b", timezone="America/Sao_Paulo")
    t = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
    profile.activate(a)
    assert t.astimezone(profile.TZ).hour == 14 and profile.tz_label(t) == "CEST"
    profile.activate(b)
    assert t.astimezone(profile.TZ).hour == 9 and profile.tz_label(t) == "-03"


def test_timezone_falls_back_to_env_then_machine(tmp_path, monkeypatch):
    d = write_profile(tmp_path / "accounts" / "a")
    monkeypatch.setenv("SMM_TZ", "Asia/Dubai")
    assert profile.tz_name(profile.load(d)) == "Asia/Dubai"
    monkeypatch.delenv("SMM_TZ")
    assert profile.tz_name(profile.load(d)) == (profile.machine_tz_name() or "UTC")


def test_host_names_and_tags_come_from_the_profile(tmp_path):
    profile.activate(write_profile(tmp_path / "accounts" / "g", hosts=[{"name": "Lucia Moreno", "keywords": ["Lucia Moreno", "Chef Lucia"],
                                                                        "hashtags": ["#LuciaMoreno"]}]))
    post = _post()
    w = checker.name_warnings(post)
    assert any("Lucia Moreno" in x for x in w) and any("#LuciaMoreno" in x for x in w)
    ok = _post("Lucia Moreno shows the fix. What does yours do?", "#growth #LuciaMoreno")
    assert checker.name_warnings(ok) == []
    assert "#luciamoreno" in checker.name_tag_set()


def test_no_hosts_no_name_rule(tmp_path):
    profile.activate(write_profile(tmp_path / "accounts" / "n", brand_name="Plain"))
    assert checker.name_warnings(_post()) == [] and not checker.host_appears(_post())


# ---------- niche packs ----------

def test_packs_exist_and_default_adds_nothing():
    assert {"default", "igaming"} <= set(niche.available())
    d = niche.pack("default")
    assert not d["regulated"] and d["blocked_phrases"] == [] and niche.blocked_tags("default") is None
    assert niche.pack("no-such-pack").get("missing") == "no-such-pack"


def test_checker_reads_the_active_pack(tmp_path):
    bad = _post("Use bonus code X now. What do you think?", "#casino")
    profile.activate(write_profile(tmp_path / "accounts" / "c", niche_pack="default"))
    assert not [p for p in checker.check(bad) if "C7" in p]
    profile.activate(write_profile(tmp_path / "accounts" / "i", niche_pack="igaming"))
    probs = checker.check(bad)
    assert any("bonus code" in p for p in probs) and any("#casino" in p for p in probs)


def test_a_new_pack_needs_no_code(tmp_path, monkeypatch):
    packs = tmp_path / "packs"
    (packs / "default").mkdir(parents=True)
    (packs / "default" / "pack.json").write_text((REPO / "02_Common_Teams" / "niche_packs" / "default" / "pack.json").read_text())
    (packs / "finance").mkdir()
    (packs / "finance" / "pack.json").write_text(json.dumps({"id": "finance", "regulated": True, "blocked_phrases": ["guaranteed returns"]}))
    monkeypatch.setenv("SMM_NICHE_PACKS", str(packs))
    niche._load.cache_clear()
    profile.activate(write_profile(tmp_path / "accounts" / "f", niche_pack="finance"))
    assert any("guaranteed returns" in p for p in checker.check(_post("We promise guaranteed returns. Agree?")))
    niche._load.cache_clear()


# ---------- onboarding ----------

def _ob(root, *args, monkeypatch=None):
    return subprocess.run([sys.executable, "-m", "smm_core.onboard", *args], cwd=str(ENGINE), capture_output=True, text=True,
                          env={**__import__("os").environ, "SMM_ROOT": str(root)})


def test_question_bank_covers_the_profile_and_open_questions():
    qs = {q["id"]: q for q in onboard.bank()}
    for need in ("yt_channel_name", "li_lead_profile", "episode_link_destination", "guest_permission_by", "timezone", "hosts", "niche_pack"):
        assert need in qs
    for q in qs.values():
        assert q["platform"] in ("all", "instagram", "youtube", "facebook", "linkedin", "x", "others")
        assert q["question"] and q["hint_hinglish"] and q["store"].startswith("config:") and q["sheet"]["tab"] == "Account Brief"
        assert not re.search(r"password|token|api key", q["question"], re.I)
    gs = (REPO / "01_Main_Manager" / "input_master" / "InputMaster.gs").read_text()
    assert all(f"'{q['sheet']['field']}'" in gs for q in qs.values()), "InputMaster.gs PROFILE_FIELDS must match questions.json"


def test_onboard_reads_the_sheet_first_then_asks_only_missing(tmp_path):
    d = tmp_path / "accounts" / "g"
    (d / "cache").mkdir(parents=True)
    (d / "cache" / "input_master.json").write_text(json.dumps({"Account Brief": [
        {"Section": "0. Account profile", "Field": "Brand name", "Your answer": "GreenLeaf Kitchen"},
        {"Section": "0. Account profile", "Field": "Timezone", "Your answer": "Europe/Madrid"},
        {"Section": "0. Account profile", "Field": "Platforms we run", "Your answer": "instagram, youtube"}]}))
    r = _ob(tmp_path, "--account", "g", "--next")
    assert "from the Input Master sheet" in r.stdout and "brand_name" not in r.stdout.split("\n")[-2]
    cfg = json.loads((d / "config.json").read_text())
    assert cfg["brand_name"] == "GreenLeaf Kitchen" and cfg["timezone"] == "Europe/Madrid" and cfg["platforms"]["youtube"]["enabled"]
    r = _ob(tmp_path, "--account", "g", "--answer", "yt_channel_name=GreenLeaf Kitchen", "--answer", "x_handle=EAA" + "A" * 30)
    assert "saved yt_channel_name" in r.stdout and "REFUSED x_handle" in r.stdout and r.returncode == 2
    assert "EAA" not in (d / "config.json").read_text()
    r = _ob(tmp_path, "--account", "g", "--status", "--platform", "youtube")
    assert "yt_channel_name" not in r.stdout.split("missing required:")[1]
    assert "<!-- onboarding:begin" in (d / "PROFILE.md").read_text()


def test_onboard_validates_answers():
    qs = {q["id"]: q for q in onboard.bank()}
    with pytest.raises(onboard.Invalid):
        onboard.parse(qs["posting_window"], "23:00-10:00")
    with pytest.raises(onboard.Invalid):
        onboard.parse(qs["timezone"], "Mars/Base")
    assert onboard.parse(qs["posting_window"], "8:00-21:30") == "08:00-21:30"
    hosts = onboard.parse(qs["hosts"], "Ana Ruiz | Ana Ruiz, Ana | #AnaRuiz")
    assert hosts == [{"name": "Ana Ruiz", "keywords": ["Ana Ruiz", "Ana"], "hashtags": ["#AnaRuiz"]}]
    assert onboard.parse(qs["platforms"], "Instagram twitter") == ["instagram", "x"]


# ---------- platform interface ----------

def test_platform_interface_finds_instagram_and_validates_the_template():
    p = platforms.get("instagram")
    assert p.built and p.prefix == "IG" and p.path("jobs").is_file() and p.path("tools").is_file() and p.hooks["community"] == "smm.community"
    tpl = json.loads((REPO / "02_Common_Teams" / "platform_template" / "platform.json").read_text())
    assert platforms.validate(tpl) == [] and tpl["built"] is False


def test_a_new_platform_folder_is_discovered_without_engine_changes(tmp_path, monkeypatch):
    import shutil
    shutil.copytree(REPO / "02_Common_Teams" / "platform_template", tmp_path / "09_Mastodon")
    pj = tmp_path / "09_Mastodon" / "platform.json"
    pj.write_text(pj.read_text().replace("PLATFORM_ID", "mastodon").replace("PLATFORM_NAME", "Mastodon").replace('"built": false', '"built": true'))
    found = platforms.discover(tmp_path)
    assert "mastodon" in found and found["mastodon"].built and found["mastodon"].data_dir == "mastodon"
    monkeypatch.setenv("SMM_CODE_ROOT", str(tmp_path))
    monkeypatch.setenv("SMM_PLATFORM", "mastodon")
    from smm_core.platforms import hook
    assert hook("community").sent_shas() == set()            # no hook: the null community


def test_shims_give_the_engine_modules():
    import smm.runner
    import smm_core.runner
    assert smm.runner is smm_core.runner
    r = subprocess.run([sys.executable, "-m", "smm.onboard", "--help"], cwd=str(REPO / "03_Instagram"), capture_output=True, text=True)
    assert r.returncode == 0 and "Onboarding" in r.stdout


# ---------- CUE ----------

def test_cue_report_merges_platforms_and_ends_with_the_script_question(tmp_path, monkeypatch):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "g", brand_name="GreenLeaf Kitchen", timezone="Europe/Madrid",
                  platforms={"instagram": {"enabled": True}})
    env = {**__import__("os").environ, "SMM_ROOT": str(tmp_path)}
    subprocess.run([sys.executable, "-m", "smm_core.runner", "start", "--account", "g"], cwd=str(ENGINE), env=env, capture_output=True, check=True)
    r = subprocess.run([sys.executable, "-m", "smm_core.cue", "report", "--account", "g", "--now", "2026-07-01T10:00:00+02:00"],
                       cwd=str(ENGINE), env=env, capture_output=True, text=True)
    out = r.stdout
    assert r.returncode == 0, r.stderr
    assert out.startswith("# CUE report — GreenLeaf Kitchen — 2026-07-01 10:00 CEST")
    for k in ("## Done", "## To do", "## How it happens", "## Problems"):
        assert k in out
    assert "### Instagram" in out and out.rstrip().endswith("**Shall I give you the next video's script?**") and "AI runs today" in out
    assert " IST" not in out
    assert not (tmp_path / "accounts" / "g" / "postiz.json").exists()      # the window comes from the profile (D-27)


def test_shared_budget_caps_the_tick(monkeypatch):
    from smm_core import runner
    monkeypatch.setenv("SMM_AI_BUDGET_LEFT", "1")
    assert runner.shared_budget_left() == 1
    monkeypatch.delenv("SMM_AI_BUDGET_LEFT")
    assert runner.shared_budget_left() == runner.PER_DAY
