"""D-27: the same checks with every example account in examples/accounts/ (host names, niche pack, regions from each
profile; nothing about one user in the team folder)."""
import json
from pathlib import Path

import pytest

from helpers import activate_test_profile, example
from fb import post_check

EXAMPLES = sorted(p for p in (Path(__file__).resolve().parents[2] / "examples" / "accounts").iterdir() if (p / "config.json").exists())


@pytest.mark.parametrize("acc", EXAMPLES, ids=[p.name for p in EXAMPLES])
def test_good_examples_pass_with_every_example_profile(tmp_path, acc):
    prof = json.loads((acc / "config.json").read_text())
    activate_test_profile(tmp_path, prof)
    from smm_core import niche, profile
    pid = niche.active_id()
    for rel in ("FB-14-reel-captions/good_reel.md", "FB-16-long-video/good_video.md", "FB-15-text-posts/good_text.md"):
        t = example(rel, MEDIA="clip.mp4" if "text" not in rel else "none")
        assert post_check.check(t, pid) == [], (acc.name, rel, post_check.check(t, pid))
        if profile.hosts(prof):
            assert profile.host_tags(profile.current())[0] in t
