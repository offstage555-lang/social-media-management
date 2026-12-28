"""Guest intake and the pipeline state (YC-04: the LinkedIn URL is an identifier only; no network)."""
import os
import time
import urllib.request

import pytest

from yt import guest


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("guest intake must never open a URL")
    monkeypatch.setattr(urllib.request, "urlopen", boom)


def test_intake_writes_card_and_never_opens_linkedin(tmp_path):
    inbox = tmp_path / "INPUT" / "04_GUESTS" / "jane-doe"
    inbox.mkdir(parents=True)
    (inbox / "profile.pdf").write_bytes(b"%PDF-1.4 owner saved")
    (inbox / "notes.txt").write_text("met at a conference")
    (inbox / "run.sh").write_text("echo no")                     # not an owner document type: not copied
    card = guest.intake(tmp_path / "yt", "Jane  Doe", "https://www.linkedin.com/in/jane-doe-123/?trk=x", company="Acme", role="COO",
                        record_date="2027-01-02", confirmed_by="haan, Jane confirmed", inbox=tmp_path / "INPUT" / "04_GUESTS")
    t = card.read_text()
    assert card.name == "jane-doe.md" and "Name: Jane Doe" in t
    assert "https://www.linkedin.com/in/jane-doe-123 (identifier only: never opened or scraped, YC-04)" in t and "trk" not in t
    copied = sorted(p.name for p in (tmp_path / "yt" / "inputs" / "guests" / "jane-doe").iterdir())
    assert copied == ["notes.txt", "profile.pdf"]


@pytest.mark.parametrize("url", ["https://example.com/in/jane", "linkedin.com/in/jane", "https://www.linkedin.com/company/acme",
                                 "https://www.linkedin.com/in/", "javascript:alert(1)"])
def test_only_linkedin_profile_urls(tmp_path, url):
    with pytest.raises(ValueError):
        guest.intake(tmp_path, "Jane Doe", url)


def test_pipeline_states_and_one_rewrite(tmp_path):
    ig = tmp_path / "yt"
    guest.intake(ig, "Jane Doe", "https://www.linkedin.com/in/jane-doe")
    assert guest.new_guests(ig) == ["jane-doe"] and guest.interviews_todo(ig) == []
    (ig / "research").mkdir()
    time.sleep(0.01)
    (ig / "research" / "YT_guest_2026-12-29_jane-doe.md").write_text("r")
    assert guest.new_guests(ig) == [] and guest.interviews_todo(ig) == ["jane-doe"]
    (ig / "scripts").mkdir()
    s1 = ig / "scripts" / "YT_interview_2026-12-29_jane-doe.md"
    s1.write_text("s")
    assert guest.interviews_todo(ig) == [] and guest.reviews_todo(ig) == ["jane-doe"]
    (ig / "checks").mkdir()
    r1 = ig / "checks" / "YT_interview_review_2026-12-29_jane-doe.md"
    r1.write_text("Verdict: FAIL\n- Fix: x (YP-10)\n")
    os.utime(r1, (time.time() + 5, time.time() + 5))
    assert guest.interviews_todo(ig) == ["jane-doe"] and guest.reviews_todo(ig) == []
    s2 = ig / "scripts" / "YT_interview_2026-12-30_jane-doe.md"
    s2.write_text("s2")
    os.utime(s2, (time.time() + 10, time.time() + 10))
    assert guest.reviews_todo(ig) == ["jane-doe"]
    r2 = ig / "checks" / "YT_interview_review_2026-12-30_jane-doe.md"
    r2.write_text("Verdict: FAIL\n- Fix: y (YP-12)\n")
    os.utime(r2, (time.time() + 20, time.time() + 20))
    assert guest.interviews_todo(ig) == []                         # no third version: the manager escalates
    assert guest.escalations(ig) == ["jane-doe"]


def test_new_owner_file_restarts_research(tmp_path):
    ig = tmp_path / "yt"
    guest.intake(ig, "Jane Doe", "https://www.linkedin.com/in/jane-doe")
    (ig / "research").mkdir()
    r = ig / "research" / "YT_guest_2026-12-29_jane-doe.md"
    r.write_text("r")
    os.utime(r, (time.time() - 100, time.time() - 100))
    d = ig / "inputs" / "guests" / "jane-doe"
    d.mkdir(parents=True)
    (d / "bio.txt").write_text("owner added later")
    assert guest.new_guests(ig) == ["jane-doe"]


def test_cli_intake_and_list(tmp_path, monkeypatch, capsys):
    import guest_intake
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "a1" / "youtube").mkdir(parents=True)
    assert guest_intake.main(["--account", "a1", "--name", "Jane Doe", "--linkedin", "https://www.linkedin.com/in/jane"]) == 0
    assert guest_intake.main(["--account", "a1", "--name", "Jane Doe", "--linkedin", "https://evil.example/in/jane"]) == 2
    assert guest_intake.main(["--account", "a1", "--list"]) == 0
    assert "jane-doe" in capsys.readouterr().out
