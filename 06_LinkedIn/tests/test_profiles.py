"""D-27: the same checks with every example account in examples/accounts/ (host names, niche pack from each profile;
nothing about one user in the team folder)."""
import json
from pathlib import Path

import pytest

from helpers import activate_test_profile, example
from li import post_check

EXAMPLES = sorted(p for p in (Path(__file__).resolve().parents[2] / "examples" / "accounts").iterdir() if (p / "config.json").exists())


@pytest.mark.parametrize("acc", EXAMPLES, ids=[p.name for p in EXAMPLES])
def test_good_examples_pass_with_every_example_profile(tmp_path, acc):
    prof = json.loads((acc / "config.json").read_text())
    li = prof.setdefault("platforms", {}).setdefault("linkedin", {})
    li["company_page"] = li.get("company_page") or prof.get("brand_name") or "Brand"
    li.setdefault("lead_profile", "host")
    activate_test_profile(tmp_path, prof)
    from smm_core import niche, profile
    pid = niche.active_id()
    for rel, m in (("LI-14-host-text-posts/good_text.md", "none"), ("LI-15-document-carousels/good_doc.md", "deck.pdf"),
                   ("LI-17-page-posts/good_page.md", "none")):
        t = example(rel, MEDIA=m)
        if not profile.hosts(prof):
            continue
        assert post_check.check(t, pid) == [], (acc.name, rel, post_check.check(t, pid))
        assert profile.host_tags(profile.current())[0] in t
