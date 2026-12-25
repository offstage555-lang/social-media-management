"""pack_check, plan_check, verdict_check, community_check (the gates added for captions, pack, plan and drafts)."""
import subprocess, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "tools"
TEAM = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TEAM / "src"))
import pack_check, plan_check, verdict_check  # noqa: E402
from smm import runner  # noqa: E402

GOOD = (TEAM / "tests" / "fixtures" / "good_post.md").read_text()


def test_pack_check_good_and_bad():
    assert pack_check.check(GOOD, niche="igaming") == []
    assert any("Media" in f for f in pack_check.check(GOOD.replace("Media: week-one.mp4\n", ""), niche="igaming"))
    assert any("AI label" in f for f in pack_check.check(GOOD.replace("AI media: no", "AI media: yes"), niche="igaming"))


def test_plan_check():
    good = runner.FAKE_PLAN.format(week="2026-W52", date="2026-12-21")
    assert plan_check.check(good, "igaming") == []
    assert any("Experiment" in f for f in plan_check.check(good.replace("Experiment:", "Test:")))
    assert any("GOOD and a BAD" in f for f in plan_check.check(good.replace("BAD EX-008", "")))
    two = "\n".join(ln for ln in good.splitlines() if not ln.startswith(("| 4 | carousel", "| 3 | reel")))
    assert any("slots" in f for f in plan_check.check(two))


def test_verdict_check(tmp_path):
    assert verdict_check.check("Verdict: PASS\n", "IG_plan_review_x.md") == []
    assert verdict_check.check("looks fine\n", "IG_draft_review_x.md")
    assert verdict_check.check("Verdict: FAIL, weak hook\n", "IG_draft_review_x.md")          # FAIL needs a rule ID
    assert verdict_check.check("Verdict: FAIL, weak hook (HK-06)\n", "IG_draft_review_x.md") == []
    ig = tmp_path / "ig"
    (ig / "pack" / "2026-W52").mkdir(parents=True)
    (ig / "pack" / "2026-W52" / "post_1.md").write_text(GOOD)
    (ig / "pack" / "2026-W52" / "post_2.md").write_text(GOOD)
    txt = "2026-W52/post_1.md: PASS 8\n2026-W52/post_2.md: REJECT caption keyword (RR-75)\n"
    assert verdict_check.check(txt, "IG_pack_x.md", ig) == []
    assert verdict_check.check("2026-W52/post_1.md: PASS\n", "IG_pack_x.md", ig)


def test_community_check_cli(tmp_path):
    f = tmp_path / "d.md"
    f.write_text("## item c1\nkind: comment_reply\ntarget: c1\nreceived: 2026-12-21T00:00:00+00:00\nlabel: question\ntemplate: T-1\ndraft: link in bio!\n")
    p = subprocess.run([sys.executable, str(TOOLS / "community_check.py"), "--file", str(f)], capture_output=True, text=True)
    assert p.returncode == 1 and "link" in p.stdout
