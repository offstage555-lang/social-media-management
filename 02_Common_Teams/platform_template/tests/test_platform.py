"""The team plugs into the engine: platform.json is valid and the jobs hook has every name the engine looks up."""
import json
from pathlib import Path

TEAM = Path(__file__).resolve().parents[1]


def test_platform_json_is_valid():
    from smm_core import platforms
    assert platforms.validate(json.loads((TEAM / "platform.json").read_text())) == []


def test_jobs_hook_has_every_name_the_engine_uses():
    import importlib
    import sys
    sys.path.insert(0, str(TEAM / "src"))
    pkg = next(p.name for p in (TEAM / "src").iterdir() if p.is_dir() and (p / "__init__.py").exists())
    mod = importlib.import_module(f"{pkg}.{pkg}_jobs")
    for name in ("NEEDS", "SECRET_KEYS", "ENV_PREFIXES", "TOKEN_MESSAGE", "PROFILE_FROM_CONFIG", "COMPETITORS_KEY", "owner_todo",
                 "owner_questions", "answer_question", "prompt_extra", "fake_pack_post", "fake_output", "fake_py"):
        assert hasattr(mod, name), name
