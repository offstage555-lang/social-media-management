"""General (D-27): every account fact comes from the profile. The example account's own host names drive the rule."""
import json
from pathlib import Path

from helpers import example
from smm_core import profile
from yt import post_check

REPO = Path(__file__).resolve().parents[2]


def test_example_account_host_names_come_from_its_profile(tmp_path):
    ex = json.loads((REPO / "examples" / "accounts").glob("*/config.json").__next__().read_text())
    d = tmp_path / "accounts" / "ex"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps(ex))
    profile.activate(d)
    text = example("YT-26-upload-pack/good_long.md")
    assert post_check.check(text, None) == []                         # filled from THIS profile's hosts
    kws = profile.host_keywords(profile.current())
    if kws:
        bad = text.replace(kws[0] + ",", "").replace(", " + kws[0], "")
        assert any("host name keywords missing" in p for p in post_check.check(bad, None))


def test_fixtures_take_the_brand_and_hosts_from_the_active_profile(tmp_path):
    from conftest import make_account
    from yt import yt_jobs
    make_account(tmp_path)
    t = yt_jobs.fake_pack_post(1, "2027-W01", "ep1_long.mp4", short=False)
    assert "Alex Rivera" in t and "#AlexRivera" in t and post_check.check(t, None) == []
