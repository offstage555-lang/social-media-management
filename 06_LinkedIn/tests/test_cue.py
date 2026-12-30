"""CUE with the LinkedIn team: owner questions routed by id, the to-do lines, one combined pack id over IG, YT, FB and LI."""
from conftest import make_account
from litest import approve_all, pack_post
from li import li_jobs
from smm_core import approval, runner


def test_daily_pack_items_say_host_or_page(tmp_path):
    a = make_account(tmp_path)
    pack_post(a, "text", n=1)
    pack_post(a, "page", n=2)
    pid, its = approval.pack_items(a.ig, "2026-12-29", None, runner.now_ist("2026-12-29T17:00:00+00:00"))
    assert len(its) == 2 and pid.startswith("PK-2026-12-29-")
    assert sorted("Author: HOST" in i["text"] or "Author: PAGE" in i["text"] for i in its) == [True, True]
    assert {("HOST" if "Author: HOST" in i["text"] else "PAGE") for i in its} == {"HOST", "PAGE"}


def test_unknown_question_ids_raise_keyerror(tmp_path):
    import pytest
    a = make_account(tmp_path)
    for q in ("FQ-send-1", "LQ-send-deadbeef", "LQ-hand-deadbeef", "LQ-host-deadbeef", "LQ-guest-deadbeef"):
        with pytest.raises(KeyError):
            li_jobs.answer_question(a, q, "yes")


def test_owner_todo_names_the_cma_step_without_a_page_token(tmp_path):
    a = make_account(tmp_path)
    (a.dir / ".env").write_text("POSTIZ_API_URL=http://localhost:4007/api/public/v1\nPOSTIZ_API_KEY=FAKE_pz\n")
    a.cache.clear()
    assert any("Community Management API" in x for x in li_jobs.owner_todo(a))
    pack_post(a, "text")
    approve_all(a)
    assert "cadence" in li_jobs.prompt_extra({"id": "packaging"}, a)
