"""What the engine uses when a platform has no hook of that kind (platform.json "hooks"): nothing to do, nothing
found. A platform without comments/DMs, a platform API hook or a media spec still ticks, reports and publishes."""
import re
from types import SimpleNamespace


def _none(*_a, **_k):
    return []


def _set(*_a, **_k):
    return set()


community = SimpleNamespace(
    CRISIS=re.compile(r"(?!x)x"), new_items=lambda *_a, **_k: 0, sent_shas=_set, handled_ids=_set, sources=_none,
    parse_drafts=_none, refused_replies=_none, stuck_sends=_none, item_sha=lambda d: "", check_item=_none, check_source=_none,
    recipient=lambda *_a, **_k: "", window_closed_src=lambda *_a, **_k: False, replace_draft=lambda *_a, **_k: False,
    send=lambda *_a, **_k: SimpleNamespace(sent=0, refused=0, errors=[]))
media_spec = SimpleNamespace(check=lambda *_a, **_k: ([], []))
api = SimpleNamespace(get=lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("this platform has no API hook")))

jobs = SimpleNamespace(
    PLATFORM_LABEL="", SECRET_KEYS=[], ENV_PREFIXES=[], TOKEN_MESSAGE="platform token expired / refresh failed", NEEDS={},
    FAKE_PLAN="# Weekly Plan — {week}\n(dry run, {date})\n", fake_pack_post=lambda n, week="": f"# Post {n} {week}\n",
    fake_output=lambda job, acc, out, now: (out.parent.mkdir(parents=True, exist_ok=True), out.write_text("# dry run\n", encoding="utf-8"), "dry run")[-1],
    fake_py=lambda job, acc, now: "dry run (no API call)")
