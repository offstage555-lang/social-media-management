from datetime import datetime, timedelta, timezone

from smm import registry

T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def test_retry_blocked_loop(tmp_path):
    p = tmp_path / "errors.csv"
    assert registry.log(p, "writer", "checker_fail", at=T0) == "retry"
    assert registry.log(p, "writer", "checker_fail", at=T0 + timedelta(hours=1)) == "blocked"
    assert registry.log(p, "writer", "checker_fail", at=T0 + timedelta(days=2)) == "loop"


def test_old_errors_do_not_make_a_loop(tmp_path):
    p = tmp_path / "errors.csv"
    registry.log(p, "writer", "x", at=T0)
    registry.log(p, "writer", "x", at=T0 + timedelta(days=1))
    assert registry.log(p, "writer", "x", at=T0 + timedelta(days=20)) == "retry"


def test_owner_and_safety_escalate(tmp_path):
    p = tmp_path / "errors.csv"
    assert registry.log(p, "collector", "token_expired", at=T0) == "escalate"
    assert registry.log(p, "community", "crisis_comment", priority=1, at=T0) == "escalate"
