"""Regressions from the full 5-layer test of v0.18 (30 Dec 2026)."""
import io
import json
import urllib.error

import pytest

from yt import api

ENV = {"YT_CLIENT_ID": "FAKE_cid", "YT_CLIENT_SECRET": "FAKE_cs", "YT_REFRESH_TOKEN": "FAKE_rt"}


def test_offline_means_no_network_at_all(tmp_path, monkeypatch):
    """L3: YouTube was the only client without SMM_OFFLINE: collect-facts and token-check reached the network in dry
    runs and tests (HTTP 403 through a proxy -> py_error)."""
    monkeypatch.setenv("SMM_OFFLINE", "1")
    monkeypatch.setattr(api.urllib.request, "urlopen", lambda *a, **k: pytest.fail("network used while offline"))
    with pytest.raises(api.ApiError) as e:
        api.Client(ENV, tmp_path).channel()
    assert e.value.reason == "network" and "offline" in str(e.value)


@pytest.mark.parametrize("err", ["invalid_grant", "unauthorized_client"])
def test_a_refused_refresh_token_is_token_expired_not_a_retry_loop(tmp_path, monkeypatch, err):
    """L3: Google's token endpoint answers HTTP 400 {"error": "invalid_grant"} (a string): the reason was read only from
    an object, so a revoked/expired refresh token (7 days for an app in Testing) was a plain py_error that retried and
    froze as a loop instead of asking the owner to sign in again."""
    def refuse(req, timeout=60):
        raise urllib.error.HTTPError(req.full_url, 400, "Bad Request", {}, io.BytesIO(json.dumps(
            {"error": err, "error_description": "Token has been expired or revoked."}).encode()))
    monkeypatch.setattr(api, "_urlopen", refuse)
    with pytest.raises(api.ApiError) as e:
        api.Client(ENV, tmp_path).channel()
    assert e.value.reason == "token_expired" and "token_expired" in str(e.value)
    from smm_core import runner
    assert runner.classify(str(e.value)) == "token_expired"


def test_a_guest_card_is_signed_by_the_owner_journal(tmp_path, monkeypatch):
    """L5: unsigned new files in inputs/ are now quarantined after an agent run; the owner's guest card (guest_intake.py,
    possibly while an agent runs) is signed in the owner journal, so it is never moved."""
    import time

    from smm_core import journal
    from yt import guest
    acc = tmp_path / "accounts" / "a"
    ig = acc / "youtube"
    ig.mkdir(parents=True)
    k = journal.key(acc)
    t0 = time.time() - 1
    card = guest.intake(ig, "Dana Example", "https://www.linkedin.com/in/dana-example")
    assert (str(card.resolve()), journal._sha(card)) in journal.allowed(acc, t0, k) or \
           (str(card), journal._sha(card)) in journal.allowed(acc, t0, k)
