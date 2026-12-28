"""D-27: several platform teams installed side by side in one .claude/ (Instagram + the template as a fake second team),
and the engine runner carries no Instagram-specific code."""
import json
import re
import shutil

from conftest import ENGINE, REPO

from smm_core import install as I


def _repo(tmp_path):
    (tmp_path / "01_Main_Manager").mkdir()
    shutil.copytree(REPO / "01_Main_Manager" / "skills", tmp_path / "01_Main_Manager" / "skills")
    shutil.copytree(REPO / "01_Main_Manager" / "agents", tmp_path / "01_Main_Manager" / "agents")
    ig = tmp_path / "03_Instagram"
    for d in ("agents", "skills"):
        shutil.copytree(REPO / "03_Instagram" / d, ig / d)
    shutil.copy(REPO / "03_Instagram" / "platform.json", ig / "platform.json")
    yt = tmp_path / "09_Fake"
    shutil.copytree(REPO / "02_Common_Teams" / "platform_template", yt)
    pj = yt / "platform.json"
    pj.write_text(pj.read_text().replace("PLATFORM_ID", "fake").replace("PLATFORM_NAME", "Fake").replace('"PX"', '"FK"'))
    (yt / "agents" / "PLATFORM_ID-manager.md").rename(yt / "agents" / "fake-manager.md")
    (yt / "skills" / "fk-01-hooks.md").write_text("---\nname: fk-01-hooks\n---\nfake\n")
    return tmp_path, ig, yt


def test_two_teams_install_and_remove_without_touching_each_other_or_the_owner(tmp_path):
    root, ig, fk = _repo(tmp_path)
    claude = root / ".claude"
    (claude / "skills" / "ig-99-owner-own").mkdir(parents=True)            # the owner's own files, never ours
    (claude / "skills" / "ig-99-owner-own" / "SKILL.md").write_text("mine")
    (claude / "agents").mkdir(parents=True, exist_ok=True)
    (claude / "agents" / "writer.md").write_text("owner's own writer")          # same name as an Instagram agent
    a = I.install(ig)
    b = I.install(fk)
    assert a["team"] == "instagram" and b["team"] == "fake"
    assert any("agents/writer.md" in c for c in a["conflicts"])                 # kept, reported, not overwritten
    assert (claude / "agents" / "writer.md").read_text() == "owner's own writer"
    man = json.loads((claude / ".smm_install.json").read_text())
    assert man["version"] == 2 and set(man["teams"]) == {"instagram", "fake"}
    assert "fake-manager.md" in man["teams"]["fake"]["agents"] and "fk-01-hooks" in man["teams"]["fake"]["skills"]
    assert "ig-manager.md" in man["teams"]["instagram"]["agents"] and "cue.md" in man["cue"]["agents"]
    # reinstalling Instagram (a skill removed) keeps the other team's and the owner's files
    (ig / "skills" / "ig-31-dm-response.md").unlink()
    I.install(ig)
    assert not (claude / "skills" / "ig-31-dm-response").exists()
    assert (claude / "skills" / "fk-01-hooks" / "SKILL.md").exists() and (claude / "agents" / "fake-manager.md").exists()
    assert (claude / "skills" / "ig-99-owner-own" / "SKILL.md").read_text() == "mine"
    # removing the fake team removes only its files
    r = I.remove(fk)
    assert r["removed_agents"] == 1 and not (claude / "agents" / "fake-manager.md").exists()
    assert (claude / "agents" / "ig-manager.md").exists() and (claude / "skills" / "mm-report" / "SKILL.md").exists()
    assert (claude / "skills" / "ig-99-owner-own").exists() and "fake" not in json.loads((claude / ".smm_install.json").read_text())["teams"]


def test_a_v1_manifest_is_read_as_instagram(tmp_path):
    root, ig, fk = _repo(tmp_path)
    claude = root / ".claude"
    claude.mkdir()
    (claude / ".smm_install.json").write_text(json.dumps({"agents": ["writer.md"], "skills": ["ig-01-trend-scout", "mm-plan"], "cue_agents": []}))
    m = I.load_manifest(claude)
    assert m["teams"]["instagram"]["agents"] == ["writer.md"] and m["cue"]["skills"] == ["mm-plan"]


def test_engine_runner_has_no_instagram_specific_code():
    """The runner core and the cross-platform modules name no platform: platform facts come from platform.json and hooks."""
    rx = re.compile(r"instagram|\bIG[_-]|03_Instagram|\bgraph\b|\bmeta\b|\breels?\b|carousel|ig-manager", re.I)
    bad = []
    for name in ("runner.py", "queue.py", "registry.py", "niche.py", "null_hooks.py"):
        bad += [f"{name}:{i}: {l.strip()[:80]}" for i, l in enumerate((ENGINE / "smm_core" / name).read_text().splitlines(), 1) if rx.search(l)]
    assert not bad, "\n".join(bad)


def test_instagram_job_handlers_live_in_the_plug_in():
    pj = json.loads((REPO / "03_Instagram" / "platform.json").read_text())
    assert pj["hooks"]["jobs"] == "smm.ig_jobs"
    from smm import ig_jobs
    assert "IG_TOKEN" in ig_jobs.NEEDS and "IG_ACCESS_TOKEN" in ig_jobs.SECRET_KEYS and callable(ig_jobs.fake_output)
