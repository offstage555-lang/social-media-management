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
    assert r == {"agents": 7, "skills": 33}
    assert (tmp_path / ".claude" / "skills" / "ig-22-script-writing" / "SKILL.md").exists()
    assert (tmp_path / ".claude" / "agents" / "ig-manager.md").exists()
