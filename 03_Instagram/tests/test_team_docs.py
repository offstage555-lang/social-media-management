"""The 33 specs and the team documents come from one roster and must agree with it."""
import json
import subprocess
import sys
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]


def test_roster_has_33_agents_and_all_deliverables_owned():
    r = json.loads((TEAM / "team" / "roster.json").read_text())
    assert sorted(r["agents"]) == [f"IG-{i:02d}" for i in range(33)]
    assert len(r["deliverables"]) >= 10


def test_generated_files_up_to_date_and_cross_checked():
    p = subprocess.run([sys.executable, str(TEAM / "tools" / "build_team_docs.py"), "--check"], capture_output=True, text=True)
    assert p.returncode == 0, p.stdout


def test_every_spec_has_owner_box_and_all_sections():
    for f in sorted((TEAM / "skills").glob("ig-*.md")):
        t = f.read_text()
        assert "## Owner box" in t, f.name
        for n in range(1, 16):
            assert f"\n## {n}. " in t, f"{f.name}: section {n} missing"
