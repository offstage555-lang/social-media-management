"""Every agent and skill frontmatter is valid YAML (review: docs #1). Claude Code drops a skill whose frontmatter does not
parse. Uses PyYAML when installed, else a strict check that accepts only what YAML reads the same way."""
import json
import re
from pathlib import Path

import pytest

TEAM = Path(__file__).resolve().parents[1]
ROOT = TEAM.parent
FILES = sorted(TEAM.glob("skills/ig-*.md")) + sorted(TEAM.glob("agents/*.md")) + sorted(ROOT.glob("01_Main_Manager/skills/*/SKILL.md"))


def frontmatter(text):
    assert text.startswith("---\n"), "no frontmatter"
    return text[4:].split("\n---", 1)[0]


def strict(head):
    out = {}
    for line in head.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([a-z_-]+):\s*(.*)$", line)
        assert m, f"not a 'key: value' line: {line[:60]}"
        k, v = m.groups()
        if v.startswith('"'):
            out[k] = json.loads(v)                      # a JSON string is a valid YAML double-quoted string
        else:
            assert ": " not in v and " #" not in v and not v.startswith(("'", "[", "{", "&", "*", "!", "|", ">", "%", "@", "`")), \
                f"{k}: unquoted value YAML would misread: {v[:60]}"
            out[k] = v
    return out


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_frontmatter_parses(path):
    head = frontmatter(path.read_text(encoding="utf-8"))
    data = strict(head)
    try:
        import yaml
        data = yaml.safe_load(head)
    except ImportError:
        pass
    assert isinstance(data, dict) and data.get("name") and isinstance(data.get("description"), str) and len(data["description"]) > 20


def test_every_skill_and_agent_is_covered():
    assert len([f for f in FILES if "/skills/ig-" in f.as_posix()]) == 33 and len([f for f in FILES if "/agents/" in f.as_posix()]) == 7
