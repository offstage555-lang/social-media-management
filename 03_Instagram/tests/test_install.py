import re
from pathlib import Path

from smm.install import install

ROOT = Path(__file__).resolve().parents[1]


def test_33_skills_with_frontmatter():
    skills = sorted((ROOT / "skills").glob("ig-*.md"))
    assert len(skills) == 33
    ids = sorted(int(p.stem[3:5]) for p in skills)
    assert ids == list(range(33))
    for p in skills:
        t = p.read_text()
        m = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n---\n", t, re.S)
        assert m and m.group(1) == p.stem, p
        assert len(m.group(2)) <= 1024


def test_every_agent_lists_skills():
    for p in (ROOT / "agents").glob("*.md"):
        assert "**Skills:**" in p.read_text(), p


def test_install_copies(tmp_path):
    import shutil
    shutil.copytree(ROOT / "agents", tmp_path / "agents")
    shutil.copytree(ROOT / "skills", tmp_path / "skills")
    r = install(tmp_path)
    assert {k: r[k] for k in ("agents", "skills", "cue_skills", "conflicts")} == {"agents": 7, "skills": 33, "cue_skills": 0, "conflicts": []}
    assert (tmp_path / ".claude" / "skills" / "ig-22-script-writing" / "SKILL.md").exists()
    assert (tmp_path / ".claude" / "agents" / "ig-manager.md").exists()


def test_install_targets_master_repo_root(tmp_path):
    import shutil
    team = tmp_path / "03_Instagram"
    (tmp_path / "01_Main_Manager").mkdir()
    shutil.copytree(ROOT / "agents", team / "agents")
    shutil.copytree(ROOT / "skills", team / "skills")
    install(team)
    assert (tmp_path / ".claude" / "agents" / "writer.md").exists()
    assert not (team / ".claude").exists()


def test_install_keeps_other_teams_items_and_installs_cue_skills(tmp_path):
    import shutil
    team = tmp_path / "03_Instagram"
    shutil.copytree(ROOT.parent / "01_Main_Manager" / "skills", tmp_path / "01_Main_Manager" / "skills")
    shutil.copytree(ROOT / "agents", team / "agents")
    shutil.copytree(ROOT / "skills", team / "skills")
    other_agent = tmp_path / ".claude" / "agents" / "yt-manager.md"
    other_skill = tmp_path / ".claude" / "skills" / "yt-01-thumbnails" / "SKILL.md"
    other_skill.parent.mkdir(parents=True)
    other_agent.parent.mkdir(parents=True)
    other_agent.write_text("other team"); other_skill.write_text("other team")
    r = install(team)
    assert r["cue_skills"] == 13 and (tmp_path / ".claude" / "skills" / "mm-plan" / "SKILL.md").exists()
    assert other_agent.exists() and other_skill.exists()
    (team / "skills" / "ig-31-dm-response.md").unlink()
    install(team)                                       # a removed skill is removed from .claude too
    assert not (tmp_path / ".claude" / "skills" / "ig-31-dm-response").exists() and other_skill.exists()
