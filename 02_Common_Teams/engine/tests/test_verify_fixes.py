"""Fixes from the independent check (VERIFY_GEN): profile wins over install-time defaults, nothing asked twice,
one message catalogue in the owner's language, no fixed app-home paths in skills, zone labels."""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

from conftest import ENGINE, REPO, write_profile

from smm_core import fileio, messages, profile, publisher


def _env(root):
    import os
    return {**os.environ, "SMM_ROOT": str(root)}


def _run(root, mod, *args):
    return subprocess.run([sys.executable, "-m", mod, *args], cwd=str(ENGINE), env=_env(root), capture_output=True, text=True)


def test_install_then_onboard_the_profile_window_wins(tmp_path):
    """start (install step 4) before onboarding writes no postiz.json; the profile's later answers are what is used."""
    acc = tmp_path / "accounts" / "jp"
    r = _run(tmp_path, "smm_core.runner", "start", "--account", "jp")
    assert r.returncode == 0, r.stderr
    assert not (acc / "postiz.json").exists()
    r = _run(tmp_path, "smm_core.onboard", "--account", "jp", "--no-sheet", "--answer", "posting_window=07:00-20:00",
             "--answer", "posts_per_day=3", "--answer", "timezone=Asia/Tokyo")
    assert "saved posting_window" in r.stdout
    profile.activate(acc)
    assert publisher.window(acc / "instagram") == (420, 1200) and publisher.per_day(acc / "instagram") == 3
    slots = publisher.slot_table(acc / "instagram") if hasattr(publisher, "slot_table") else None
    if slots is not None:
        assert slots[0] == "07:00" and len(slots) == 3
    (acc / "postiz.json").write_text(json.dumps({"window": {"instagram": "09:00-18:00"}}))   # an owner's own override wins
    assert publisher.window(acc / "instagram") == (540, 1080)


def test_report_does_not_re_ask_what_onboarding_stored(tmp_path):
    acc = tmp_path / "accounts" / "g"
    _run(tmp_path, "smm_core.runner", "start", "--account", "g")
    _run(tmp_path, "smm_core.onboard", "--account", "g", "--no-sheet", "--answer", "ig_handle=@green_example", "--answer", "ig_account_type=Creator",
         "--answer", "ig_competitors=@a, @b, @c", "--answer", "niche=cooking for families", "--answer", "audience_regions=Spain, Mexico")
    from smm_core import runner
    a = runner.Account("g", tmp_path)
    miss = runner.profile_missing(a)
    assert not [m for m in miss if m.startswith(("Instagram handle", "Account type", "Competitors", "What the company", "Who they are"))], miss
    assert "Competitors: instagram: @a, @b, @c" in (acc / "PROFILE.md").read_text()


def test_owner_language_picks_the_catalogue_column(tmp_path):
    cat = messages.catalogue()
    assert all(v.get("en") and v.get("hinglish") for v in cat.values())
    profile.activate(write_profile(tmp_path / "accounts" / "e"))
    assert profile.current()["owner_language"] == "en" and messages.M("report.todo") == "To do"
    profile.activate(write_profile(tmp_path / "accounts" / "h", owner_language="hinglish"))
    assert messages.M("report.todo") == "Karna hai"
    lazy = messages.L("report.issues")
    assert f"{lazy}" == "Dikkat"
    profile.activate(write_profile(tmp_path / "accounts" / "e2"))
    assert str(lazy) == "Problems"                                   # module-level tables follow the active account


def test_english_owner_gets_an_english_report(tmp_path):
    write_profile(tmp_path / "accounts" / "en1", brand_name="Sakura Yoga", timezone="Asia/Tokyo", platforms={"instagram": {"enabled": True}})
    _run(tmp_path, "smm_core.runner", "start", "--account", "en1")
    out = _run(tmp_path, "smm_core.cue", "report", "--account", "en1", "--now", "2027-01-12T09:00:00+09:00").stdout
    for k in ("## Done", "## To do", "## How it happens", "## Problems", "Shall I give you the next video's script?"):
        assert k in out
    hi = re.compile(r"\b(hai|karo|nahi|chahiye|daalo|abhi|aapki|haan|kaise|dikkat)\b", re.I)
    assert not hi.findall(out), hi.findall(out)
    assert " JST" in out


def test_owner_facing_python_has_no_hinglish_literals():
    """Owner-facing lines live in the catalogue; engine and installer code hold keys, not Hinglish text."""
    import ast
    hi = re.compile(r"\b(hai|karo|nahi|chahiye|daalo|aapki|aapka|kijiye|dobara|baaki|chalega|ruka|bheje)\b", re.I)
    bad = []
    files = list((ENGINE / "smm_core").glob("*.py")) + [REPO / "install.py"]
    for f in files:
        tree = ast.parse(f.read_text())
        docs = {id(b.body[0].value) for b in ast.walk(tree) if isinstance(b, (ast.Module, ast.FunctionDef, ast.ClassDef))
                and b.body and isinstance(b.body[0], ast.Expr) and isinstance(b.body[0].value, ast.Constant)}
        for n in ast.walk(tree):
            if id(n) in docs:
                continue
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and hi.search(n.value) and "--words" not in n.value \
                    and n.value.strip() not in ("haan", "nahi"):
                bad.append(f"{f.name}:{n.lineno}: {n.value[:60]}")
    assert not bad, "\n".join(bad)


def test_skills_use_the_engine_data_dir_not_a_fixed_home():
    hits = [str(p.relative_to(REPO)) for base in ("01_Main_Manager", "02_Common_Teams/skills", "03_Instagram/skills", "03_Instagram/agents")
            for p in (REPO / base).rglob("*.md") if "~/.offstage" in p.read_text()]
    assert not hits, hits
    r = subprocess.run([sys.executable, "-m", "smm_core.skillfinder", "bin"], cwd=str(ENGINE), capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip().endswith("node_modules/.bin")


def test_zone_labels_are_read_not_dropped(tmp_path):
    profile.activate(write_profile(tmp_path / "accounts" / "m", timezone="Europe/Madrid"))
    assert fileio.parse_time("2026-07-01 19:00 UTC") == datetime(2026, 7, 1, 19, 0, tzinfo=timezone.utc)
    assert fileio.parse_time("2026-07-01 19:00 CEST").utcoffset().total_seconds() == 7200
    assert fileio.parse_time("2026-07-01 19:00 XYZ") is None


def test_optional_show_questions_and_owner_language_question():
    from smm_core import onboard
    qs = {q["id"]: q for q in onboard.bank()}
    assert not qs["episode_link_destination"]["required"] and not qs["guest_permission_by"]["required"]
    assert qs["owner_language"]["choices"] == ["en", "hinglish"] and qs["owner_language"]["default"] == "en"


def test_e2e_onboarding_asks_hosts_and_niche_pack(tmp_path):
    """E2E 28 Dec 2026: both were optional, so a host-led iGaming show finished onboarding with no host name tags
    (D-25) and the 'default' rules pack (no 18+/bonus rules). Now asked once; 'none' / empty (= default) are answers."""
    from smm_core import onboard
    acc = tmp_path / "accounts" / "n"
    acc.mkdir(parents=True)
    ids = [q["id"] for q in onboard.missing(acc)]
    assert "hosts" in ids and "niche_pack" in ids
    r = _run(tmp_path, "smm_core.onboard", "--account", "n", "--no-sheet", "--answer", "hosts=none", "--answer", "niche_pack=")
    assert "saved hosts" in r.stdout and "saved niche_pack" in r.stdout, r.stdout + r.stderr
    left = [q["id"] for q in onboard.missing(acc)]
    assert "hosts" not in left and "niche_pack" not in left
    assert json.loads((acc / "config.json").read_text())["niche_pack"] == "default"
