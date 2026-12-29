"""The one source of team/roster.json (as 04_YouTube/team/src/roster_src.py): agents, skills, deliverables.
Edit here, run this file, then tools/build_team_docs.py (copy it from 04_YouTube) writes skills/ and team/*.md."""
import json
from pathlib import Path

R: dict = {}           # "PX-01": {"skill": "px-01-...", "name": ..., "agent": ..., "steps": [...], "box": {...}, ...}
DELIV: list = []       # ["GD-PX01", "name", "what", "when", "owner skill", [helpers], "approval", "where"]

out = {"version": "0.0.0", "note": "Single source for skills/px-*.md and team/*.md. Edit team/src/roster_src.py, then run it.",
       "deliverables": DELIV, "agents": R}
if __name__ == "__main__":
    Path(__file__).resolve().parents[1].joinpath("roster.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(R), "skills")
